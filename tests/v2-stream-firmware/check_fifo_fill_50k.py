"""Compare the built SN and SO writers under the captured 307/77-byte FIFO condition."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_usb_gate import function
from motortester.stream_wire import Kind, WireError, decode_frame, decode_payload


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_trace(raw, case, split):
    segments = raw.split(b"\0")
    check(segments.pop() == b"", "Truncated final frame")
    if case == "loss":
        check(len(segments) == 3, "Expected previous DATA, delimiter and fresh HELLO")
        fragment = segments.pop(1)
        check(len(fragment) == (77 if split else 0), "Wrong retired byte count")
        if fragment:
            try:
                decode_frame(fragment + b"\0", "device")
            except WireError:
                pass
            else:
                raise ValueError("Partial old DATA was accepted")
    frames = [decode_frame(piece + b"\0", "device") for piece in segments]
    blocks = {"stop": 6, "overflow": 9, "loss": 1, "hello": 2 if split else 1}[case]
    trailing = {"stop": [Kind.END, Kind.STOP_ACK], "overflow": [Kind.END],
                "loss": [Kind.HELLO_ACK], "hello": [Kind.HELLO_ACK]}[case]
    check([f.kind for f in frames] == [Kind.DATA] * blocks + trailing, "Wrong frame order")
    crc = 0
    for i, frame in enumerate(frames[:blocks]):
        data = decode_payload(frame)
        check((frame.nonce, frame.sequence, data.generation, data.config_id, data.first_index) ==
              (41, 4 + i, 3, 1, 128 * i), "Incorrect DATA identity, order or index")
        expected = tuple(0x0850 + j % 13 for j in range(128 * i, 128 * (i + 1)))
        check(data.samples == expected, "Raw samples changed")
        crc = zlib.crc32(data.raw_samples, crc)
    for frame in frames[blocks:]:
        value = decode_payload(frame)
        if frame.kind == Kind.END:
            reason, request = (0, 4) if case == "stop" else (1, 0)
            check((frame.sequence, value.prefix_end, value.prefix_crc32, value.reason,
                   value.stop_request_id, value.last_data_sequence) ==
                  (4 + blocks, blocks * 128, crc, reason, request, blocks + 3),
                  "END does not describe the exact transmitted prefix")
        elif frame.kind == Kind.STOP_ACK:
            check((frame.request_id, value.prefix_end, value.terminal_sequence) ==
                  (4, blocks * 128, blocks + 4), "Wrong STOP_ACK")
        else:
            check(frame.nonce == 42 and frame.sequence == 1, "Wrong new session")


def run_one(image, zig, directory, revision):
    receipt = json.loads((image / "receipt.json").read_text(encoding="utf-8"))
    build = int.from_bytes(("V2" + revision).encode("ascii"), "big")
    check(receipt["status"] == "BUILT_STATIC_CHECKED_TRANSPORT_CANDIDATE" and
          receipt["config"]["firmware_build"] == build, "Unexpected image identity or status")
    tree = image / "patched" / "v2"
    writer_source = tree / "app/mt_live_runtime.c"
    writer = function(writer_source.read_text(encoding="utf-8"), "live_write")
    (directory / "writer.inc").write_text(writer, encoding="utf-8")
    sources = [tree / f for f in ("protocol/mt_wire.c", "protocol/mt_batch1024.c",
                                  "protocol/mt_live_device.c", "acquisition/mt_sample_queue.c",
                                  "acquisition/mt_acquisition_profile.c")]
    config = tree / "boot/tusb_config.h"
    dcd_source = image / "patched/dcd_stm32_fsdev.c"
    for source in [writer_source, config, dcd_source, *sources]:
        check(receipt["inputs_before"][str(source)] == hashlib.sha256(source.read_bytes()).hexdigest(),
              f"Source differs from build receipt: {source}")
    if revision == "SO":
        dcd = dcd_source.read_text(encoding="utf-8")
        transfer = re.search(r"typedef struct \{[^{}]+\} xfer_ctl_t;", dcd)
        status = re.search(r"^static xfer_ctl_t xfer_status[^;]+;", dcd, re.MULTILINE)
        check(transfer and status, "Missing production endpoint state")
        gate = function(dcd, "mt_usb_fsdev_cdc_in_fully_staged")
        (directory / "staged.inc").write_text(
            "\n".join((transfer[0], status[0], gate)), encoding="utf-8")
    executable = directory / "model.exe"
    subprocess.run([zig, "cc", "-std=c11", "-O1", "-Wall", "-Wextra", "-Werror",
                    f"-DTEST_STAGED_GUARD={int(revision == 'SO')}", "-include", config,
                    "-I", tree, "-I", directory, Path(__file__).with_name("fifo_fill_50k_model.c"),
                    *sources, "-o", executable], check=True, timeout=180)
    subprocess.run([executable, revision], cwd=directory, check=True, timeout=20)
    result = {}
    for case in ("stop", "overflow", "hello", "loss"):
        result[case] = (directory / (case + ".bin")).read_bytes()
        check_trace(result[case], case, revision == "SO")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=ROOT / "build/v6u-fw-01")
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--zig", type=Path,
                        default=ROOT / "build/v5-native-toolchain/zig-x86_64-windows-0.15.2/zig.exe")
    args = parser.parse_args()
    # A transient Windows lock on a native test binary must not mask its exit status.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        traces = {}
        for revision, source in (("SN", args.baseline), ("SO", args.image)):
            directory = Path(temp) / revision
            directory.mkdir()
            traces[revision] = run_one(source.resolve(), args.zig.resolve(), directory, revision)
        for case in ("stop", "overflow"):
            check(traces["SO"][case] == traces["SN"][case], case + ": changed wire bytes")
    print("PASS SN/SO 307/77 FIFO, queue depths 4/5, all 0..384 admission boundaries and shared-FIFO staging guard; "
          "production DATA/END/STOP_ACK bytes identical, HELLO and loss resynchronization verified.")


if __name__ == "__main__":
    main()
