"""Replay captured mode-1 DATA through a simplified SN/SO USB transport.

This is an independent policy model, not the firmware, Windows or bus timing.
The separate native test runs the real writer and protocol state machine.
"""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))
from motortester.stream_wire import Kind, decode_frame, decode_payload

CAPTURE = ROOT / "docs/verification/usb-queue-20261123/50k-run02/traffic.bin"
CAPTURE_SHA = "cd132857ecfac8e9fef6ffef2cd3a4749ca6edd597a8f4aa37461589f914d678"
RECORD = struct.Struct("<BdI")
TRANSFER_BYTES = 384
PACKET_BYTES = 64
QUEUE_SLOTS = 8
BLOCK_US = 2560  # 128 samples at nominal 50 kS/s
POLICIES = ("SN", "split_without_queue_threshold", "SO")


def captured_data():
    raw = CAPTURE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CAPTURE_SHA:
        raise ValueError("Input capture differs")
    device_bytes = bytearray()
    pos = 0
    while pos < len(raw):
        direction, _, size = RECORD.unpack_from(raw, pos)
        pos += RECORD.size
        if direction not in (0, 1) or pos + size > len(raw):
            raise ValueError("Invalid capture record")
        if direction == 1:
            device_bytes.extend(raw[pos:pos + size])
        pos += size

    frames = []
    crc = 0
    for encoded in device_bytes.split(b"\0"):
        if not encoded:
            continue
        frame = decode_frame(bytes(encoded) + b"\0", "device")
        if frame.kind != Kind.DATA:
            continue
        data = decode_payload(frame)
        if (frame.revision != "0.3" or data.config_id != 1 or data.generation != 3
                or data.first_index != 128 * len(frames) or len(data.samples) != 128):
            raise ValueError("Unexpected mode or block sequence")
        frames.append(frame.encoded)
        crc = zlib.crc32(data.raw_samples, crc)
    if len(frames) != 123 or crc != 0x442437FB:
        raise ValueError("Unexpected captured prefix")
    return frames


class F103Endpoint:
    """Dedicated HWFIFO path: one FIFO shared with the writer and one PMA packet."""

    def __init__(self):
        self.fifo = bytearray()
        self.pma = None
        self.transfer_length = None
        self.loaded = 0
        self.wire = bytearray()
        self.histogram = Counter()

    def load_packet(self):
        size = min(PACKET_BYTES, self.transfer_length - self.loaded)
        if not 0 <= size <= len(self.fifo):
            raise AssertionError("Committed endpoint bytes disappeared from FIFO")
        self.pma = bytes(self.fifo[:size])
        del self.fifo[:size]
        self.loaded += size

    def submit(self):
        # tu_edpt_stream_write_xfer snapshots the count; later writes cannot extend it.
        self.transfer_length = len(self.fifo)
        self.loaded = 0
        self.load_packet()

    def poll_in(self):
        if self.pma is None:
            return
        self.wire.extend(self.pma)
        self.pma = None
        if self.loaded < self.transfer_length:
            self.load_packet()

    def completion_callback(self):
        if self.transfer_length is None or self.pma is not None:
            return
        finished_length = self.transfer_length
        self.histogram[finished_length] += 1
        self.transfer_length = None
        if self.fifo or (finished_length > 0 and finished_length % PACKET_BYTES == 0):
            self.submit()

    def append(self, fragment):
        self.fifo.extend(fragment)
        if self.transfer_length is None:
            self.submit()  # foreground flushes after successful write


def replay(frames, policy, group, packet_us, callback_us, pause, callback_phase_us=0):
    """Fixed event priority: IN, final completion callback, ADC group, one TX offer."""
    pending = deque()
    ep = F103Endpoint()
    arrived = offset = high_water = splits = 0
    overflow_us = None
    next_arrival = 0
    next_in, next_callback, next_write = packet_us, callback_phase_us or callback_us, 0
    while next_arrival is not None or pending or ep.transfer_length is not None:
        now = min(next_in, next_callback, next_write)
        if next_arrival is not None:
            now = min(now, next_arrival)
        if now == next_in:
            next_in += packet_us
            if not (pause[0] <= now < pause[1]):
                ep.poll_in()
        if now == next_callback:
            next_callback += callback_us
            ep.completion_callback()
        if now == next_arrival:
            for frame in frames[arrived:arrived + group]:
                if len(pending) == QUEUE_SLOTS:
                    overflow_us = now
                    break
                pending.append(frame)
                arrived += 1
            high_water = max(high_water, len(pending))
            next_arrival = (now + group * BLOCK_US
                            if arrived < len(frames) and overflow_us is None else None)
        if now == next_write:
            next_write += 100
            if not pending:
                continue
            frame = pending[0]
            remaining = len(frame) - offset
            space = TRANSFER_BYTES - len(ep.fifo)
            if remaining <= space:
                accepted = remaining
            elif (policy != "SN" and (policy == "split_without_queue_threshold" or len(pending) > 4)
                    and overflow_us is None and offset == 0
                    and ep.transfer_length and ep.loaded == ep.transfer_length
                    and PACKET_BYTES <= space <= remaining - PACKET_BYTES):
                accepted = space
                splits += 1
            else:
                continue
            ep.append(frame[offset:offset + accepted])
            offset += accepted
            if offset == len(frame):
                pending.popleft()
                offset = 0

    expected = b"".join(frames[:arrived])
    if ep.wire != expected:
        raise AssertionError("Replayed DATA is not the exact input prefix")
    histogram = ep.histogram
    return {
        "delivered_frames": arrived, "delivered_bytes": len(ep.wire),
        "wire_sha256": hashlib.sha256(ep.wire).hexdigest(), "matches_input_prefix": True,
        "queue_high_water_blocks": high_water, "queue_overflow_us": overflow_us,
        "split_frames": splits, "data_endpoint_transfers": sum(histogram.values()) - histogram[0],
        "nonzero_in_packets": sum(n * ((size + PACKET_BYTES - 1) // PACKET_BYTES) for size, n in histogram.items()),
        "transfers_ending_in_short_nonzero_packet": sum(n for size, n in histogram.items() if size % PACKET_BYTES),
        "zlp_transfers": histogram[0], "transfer_length_histogram": dict(sorted(histogram.items())),
    }


def sweep_callback_phase(frames):
    packet_periods = list(range(350, 501, 25))
    callback_periods = list(range(1000, 2001, 50))
    phases = list(range(0, 351, 50))
    comparisons = {policy: {"more_frames": 0, "same_frames": 0, "fewer_frames": 0,
                            "SN_prefix_candidate_all": 0, "SN_all_candidate_prefix": 0,
                            "largest_improvement": None, "largest_regression": None}
                   for policy in POLICIES[1:]}
    for packet in packet_periods:
        for callback in callback_periods:
            for phase in phases:
                counts = {policy: replay(frames, policy, 4, packet, callback, (0, 0), phase)["delivered_frames"]
                          for policy in POLICIES}
                for policy, stats in comparisons.items():
                    delta = counts[policy] - counts["SN"]
                    if counts[policy] == len(frames) and counts["SN"] < len(frames):
                        stats["SN_prefix_candidate_all"] += 1
                    if counts["SN"] == len(frames) and counts[policy] < len(frames):
                        stats["SN_all_candidate_prefix"] += 1
                    if not delta:
                        stats["same_frames"] += 1
                        continue
                    positive = delta > 0
                    stats["more_frames" if positive else "fewer_frames"] += 1
                    key = "largest_improvement" if positive else "largest_regression"
                    if stats[key] is None or abs(delta) > abs(stats[key]["delta_frames"]):
                        stats[key] = {"delta_frames": delta, "packet_us": packet,
                                      "callback_us": callback, "callback_phase_us": phase, "delivered_frames": counts}
    return {"metric": "Number of exact input DATA frames delivered, compared with SN. Same count need not mean same USB pattern.",
            "cases": len(packet_periods) * len(callback_periods) * len(phases),
            "blocks_per_arrival": 4, "in_opportunity_periods_us": packet_periods,
            "callback_periods_us": callback_periods, "callback_phases_us": phases,
            "comparisons_to_SN": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    frames = captured_data()
    cases = {}
    for name, group, packet_us, callback_us, pause in (
            ("uncongested", 1, 200, 100, (0, 0)),
            ("dma_bursts", 4, 400, 100, (0, 0)),
            ("delayed_callback_1500", 4, 400, 1500, (0, 0)),
            ("delayed_callback_2000", 4, 400, 2000, (0, 0)),
            ("long_in_pause", 4, 400, 100, (50_000, 95_000))):
        case = {"blocks_per_arrival": group, "in_opportunity_us": packet_us,
                "callback_service_period_us": callback_us, "in_pause_us": list(pause)}
        for policy in POLICIES:
            case[policy] = replay(frames, policy, group, packet_us, callback_us, pause)
        cases[name] = case
    quiet, burst, helps, hurts, pause = cases.values()
    if (quiet["SN"] != quiet["SO"] or quiet["SN"]["delivered_frames"] != len(frames)
            or burst["SN"]["delivered_frames"] != len(frames) or burst["SO"]["delivered_frames"] != len(frames)
            or burst["SO"] != burst["SN"]
            or helps["SN"]["queue_overflow_us"] is None or helps["SO"]["delivered_frames"] != len(frames)
            or hurts["split_without_queue_threshold"]["queue_overflow_us"] is None or hurts["SO"] != hurts["SN"]
            or any(pause[policy]["queue_overflow_us"] is None for policy in ("SN", "SO"))):
        raise AssertionError("Unexpected comparative behaviour")
    result = {
        "status": "PASS", "kind": "offline_policy_model", "input": CAPTURE.relative_to(ROOT).as_posix(),
        "capture_sha256": CAPTURE_SHA, "input_frames": len(frames), "input_raw_sample_crc32": "442437fb",
        "shared_fifo_capacity_bytes": TRANSFER_BYTES, "pma_packet_bytes": PACKET_BYTES, "foreground_offer_period_us": 100,
        "policies": {"SN": "whole frame only", "split_without_queue_threshold": "experimental split after full PMA staging",
                     "SO": "same split only when the sample queue owns more than four blocks"},
        "limits": [
            "Only encoded mode-1 DATA bytes are taken from the physical SN capture. All arrival/completion times are prescribed.",
            "The F103 dedicated HWFIFO path fixes the transfer length on submit. Its first and later packets pull at most 64 bytes each from the same FIFO into PMA. Appends never extend an active transfer.",
            "Fixed common IN and callback schedules, immediate next-packet rearm after nonfinal ACK. This abstracts DCD fairness, deferred IRQ grants, CPU/ADC work, host/line timing and bus retries.",
            "Periodic slots can align differently with changed transfer boundaries. Sweep frequencies are chosen for comparison; the counts are not measured probabilities.",
            "At the first full-queue rejection, new source DATA stops. Drain the accepted prefix without new splits. Excludes control frames, bus errors and stop timeouts.",
            "A nonzero short packet means transfer length modulo 64 is nonzero. ZLP counted separately. Endpoint transfer count is not USB packet count.",
        ], "scenarios": cases, "phase_sweep": sweep_callback_phase(frames),
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
