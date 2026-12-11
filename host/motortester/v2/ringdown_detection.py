"""Detect a short damped shape after a recorded event on CH1."""
from bisect import bisect_left
from dataclasses import dataclass
from math import ceil

import numpy as np

from ..stream_view import EventEntry
from .ringdown import MIN_SAMPLES_PER_CYCLE, _noise, _read_raw, _validate


MAX_HISTORY_S = .002
MAX_CONTEXT_S = .008
MIN_CONTEXT_S = .002
MIN_REPEATS = 3
MIN_REPEAT_FRACTION = .20


@dataclass(frozen=True, slots=True)
class DampedTail:
    event: EventEntry
    peaks: tuple[tuple[int, int], ...]  # Original sample index and ADC12 code.
    period_samples: float
    swings: tuple[float, ...]  # Changes between smoothed extrema, ADC12 codes.
    noise_codes: float

    @property
    def delay_samples(self):
        return self.peaks[0][0] - self.event.trigger_index


@dataclass(frozen=True, slots=True)
class FrameCheck:
    event: EventEntry
    tail: DampedTail | None = None
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class TailReport:
    total: int
    checked: int
    skipped: int
    candidates: int
    matches: tuple[DampedTail, ...]
    fs_hz: int
    single_frame: bool
    frames: tuple[FrameCheck, ...]

    @property
    def detected(self):
        minimum = 1 if self.single_frame else max(MIN_REPEATS, ceil(MIN_REPEAT_FRACTION * self.checked))
        return len(self.matches) >= minimum

    @property
    def example(self):
        return max(self.matches, key=lambda tail: tail.swings[-1] / tail.noise_codes, default=None)

    def frame_at(self, trigger_index):
        key = lambda frame: frame.event.trigger_index
        index = bisect_left(self.frames, trigger_index, key=key)
        if index < len(self.frames) and key(self.frames[index]) == trigger_index:
            return self.frames[index]
        return None


def _turns(signal, start, stop, reversal):
    """Alternate extrema after a confirmed move away from the previous peak."""
    low = high = extreme = start
    direction = 0
    for index in range(start + 1, stop):
        value = signal[index]
        if not direction:
            if value < signal[low]:
                low = index
            if value > signal[high]:
                high = index
            if signal[high] - signal[low] >= reversal:
                direction = 1 if high > low else -1
                extreme = index
        elif direction * (value - signal[extreme]) >= 0:
            extreme = index
        elif direction * (signal[extreme] - value) >= reversal:
            yield extreme
            direction = -direction
            extreme = index


def _spread(codes):
    return float(np.ptp(np.quantile(codes, [.10, .90])))


def _steady_before(raw, fs, step, trigger, at, value, swing, noise, has_history, *, prominence=0.):
    # The late oscillation follows a relatively steady section. When the
    # trigger itself is on the late excursion, require a separate earlier
    # transient and level change in the recorded prehistory.
    near_trigger = at - trigger < round(.00035 * fs)
    if near_trigger and (not has_history or at > trigger + round(.00003 * fs)):
        return False
    before = raw[max(0 if near_trigger else trigger + round(.00015 * fs), at - round(.00042 * fs)):
                 max(0, at - round(.00010 * fs))]
    if len(before) < round(.00014 * fs) or _spread(before) > max(8 * noise, .40 * swing):
        return False
    level = np.median(before)
    if abs(value - level) < max(2 * step, 1.5 * noise, prominence * swing):
        return False
    if not near_trigger:
        return True
    head = raw[:at - round(.00045 * fs)]
    return (at >= round(.00080 * fs) and len(head) >= 2 and
            np.max(np.abs(np.diff(head))) >= max(6 * step, 8 * noise, .23 * swing) and
            abs(np.median(head[:round(.00016 * fs)]) - level) >= max(4 * step, 4 * noise, .18 * swing))


def _supported(raw, smooth, at, step, swing):
    return np.count_nonzero(abs(raw[max(0, at-2):at+3] - smooth[at]) <= max(2 * step, .40 * swing)) >= 3


def _short_tail(raw, smooth, peaks, fs, trigger, step, background, has_history):
    """One resolved period with two decreasing swings and a settled endpoint."""
    result = None
    for index, (a, b, c) in enumerate(zip(peaks, peaks[1:], peaks[2:])):
        period = c - a
        if period < MIN_SAMPLES_PER_CYCLE or min(b - a, c - b) < .36 * period or b < trigger:
            continue
        first, second = abs(smooth[a] - smooth[b]), abs(smooth[b] - smooth[c])
        if (first < max(4 * step, 8 * background) or second > .72 * first or
                second < max(3 * step, 3.5 * background) or result is not None and first <= result[2][0]):
            continue
        settled = raw[c + 2 * period:c + 2 * period + max(round(.00035 * fs), 3 * period)]
        if len(settled) < round(.00025 * fs):
            continue
        noise = max(background, _spread(settled) / 2.563)
        level = np.median(settled)
        sign = np.sign(smooth[a] - smooth[b])
        x, y, z = sign * (smooth[a] - level), sign * (level - smooth[b]), sign * (smooth[c] - level)
        if (first < 8 * noise or second < 3.5 * noise or x < max(3 * step, 4 * noise) or
                y < max(1.5 * step, 2 * noise) or z < max(step, 1.3 * noise) or z > .65 * x):
            continue
        if not _steady_before(raw, fs, step, trigger, a, smooth[a], first, noise, has_history):
            continue
        first_raw, second_raw = sign * (raw[a] - raw[b]), sign * (raw[c] - raw[b])
        if not first_raw > second_raw > 0:
            continue
        positions, swings = (a, b, c), (first, second)
        if not all(_supported(raw, smooth, at, step, swing)
                   for at, swing in zip(positions, (first, second, second))):
            continue
        # If there is one more resolved turn, show it. A return to the
        # baseline below the noise threshold does not manufacture a peak.
        if index + 3 < len(peaks):
            d = peaks[index + 3]
            third = abs(smooth[d] - smooth[c])
            if (.30 * period <= d - c <= .72 * period and abs(d - b - period) <= .24 * period + 1 and
                    max(step, 2 * noise) <= third <= .83 * second and
                    0 < sign * (raw[c] - raw[d]) < second_raw and _supported(raw, smooth, d, step, third)):
                positions += (d,)
                swings += (third,)
        result = positions, float(period), swings, noise
    return result


def _longer_tail(raw, smooth, peaks, fs, trigger, step, noise, has_history):
    """Confirm two periods when there is no settled level near the first one."""
    result = None
    for a, b, c, d, e in zip(peaks, peaks[1:], peaks[2:], peaks[3:], peaks[4:]):
        periods = (c - a, d - b, e - c)
        period = sum(periods) / 3
        gaps = (b - a, c - b, d - c, e - d)
        if (b < trigger or min(periods) < MIN_SAMPLES_PER_CYCLE or
                max(periods) - min(periods) > .25 * period + 1 or
                min(gaps) < .28 * period or max(gaps) > .72 * period):
            continue
        swings = tuple(abs(float(smooth[right] - smooth[left]))
                       for left, right in ((a, b), (b, c), (c, d), (d, e)))
        if (swings[0] < max(4 * step, 8 * noise) or swings[-1] > .75 * swings[0] or
                any(before - after < step for before, after in zip(swings, swings[1:]))):
            continue
        if not _steady_before(raw, fs, step, trigger, a, smooth[a], swings[0], noise, has_history, prominence=.20):
            continue
        reference = raw[e:e + round(2 * period)]
        level = np.median(reference)
        sign = np.sign(smooth[a] - smooth[b])
        if min(sign * (level - smooth[b]), sign * (smooth[c] - level),
               sign * (level - smooth[d]), sign * (smooth[e] - level)) < max(step, 1.5 * noise):
            continue
        positions = (a, b, c, d, e)
        raw_changes = np.diff(raw[list(positions)])
        if np.any(raw_changes * np.diff(smooth[list(positions)]) <= 0):
            continue
        support = (*swings, swings[-1])
        if not all(_supported(raw, smooth, at, step, swing) for at, swing in zip(positions, support)):
            continue
        # Prefer the largest excursion within a frame; nearby overlapping
        # sequences from the same train of oscillations count once.
        if result is None or swings[0] > result[2][0]:
            result = positions, period, swings, noise
    return result


def _evidence(codes, fs, step, trigger):
    _, raw = _validate(codes, fs, step, reject_rails=False)
    # The central 80% of a Gaussian spans 2.563 standard deviations.
    # Account for slow/correlated background as well as the third difference.
    quiet = max(1, round(.001 * fs))
    noise = max(_noise(raw, step), _spread(raw[-quiet:]) / 2.563)
    smooth = raw.copy()
    smooth[1:-1] = (raw[:-2] + 2 * raw[1:-1] + raw[2:]) / 4
    has_history = not np.any((raw[:trigger] == 0) | (raw[:trigger] == (4092 if step == 4 else 4095)))
    start = max(1, trigger - round(.00022 * fs))
    stop = len(raw) - quiet
    peaks = tuple(_turns(smooth, start, stop, step))
    result = _short_tail(raw, smooth, peaks, fs, trigger, step, noise, has_history)
    if result is not None:
        return result
    peaks = tuple(_turns(smooth, start, stop, max(2 * step, 4 * noise)))
    return _longer_tail(raw, smooth, peaks, fs, trigger, step, noise, has_history)


def _repeated_tails(candidates, fs):
    """Choose the largest cluster with close period and delay after trigger."""
    periods = np.asarray([tail.period_samples for tail in candidates])
    delays = np.asarray([tail.delay_samples for tail in candidates])
    best, size = np.zeros(len(candidates), dtype=bool), 0
    for period, delay in zip(periods, delays):
        nearby = ((np.abs(periods - period) <= .15 * period + 1) &
                  (np.abs(delays - delay) <= max(.00025 * fs, .20 * abs(delay))))
        count = np.count_nonzero(nearby)
        if count > size:
            best, size = nearby, count
    return tuple(tail for tail, nearby in zip(candidates, best) if nearby)


def detect_damped_tails(reader, events, *, single_frame=False, stop_requested=None):
    """Inspect every indexed event in original raw samples.

    The sample budget per frame is fixed by time. A short prehistory supports
    an early tail; the noise reference and samples stop before the next event.
    A cancelled scan has no report.
    """
    fs = reader.identity.nominal_fs_hz
    min_samples = max(3 * MIN_SAMPLES_PER_CYCLE + 1, round(fs * MIN_CONTEXT_S))
    frames = []
    candidates = []
    skipped = 0
    for index, event in enumerate(events):
        if stop_requested is not None and stop_requested():
            return None
        trigger = event.trigger_index
        start = max(reader.first_sample_index, getattr(event, 'start_index', trigger), trigger - round(fs * MAX_HISTORY_S))
        if index:
            start = max(start, events[index - 1].trigger_index)
        end = min(reader.end_sample_index, trigger + round(fs * MAX_CONTEXT_S))
        if index + 1 < len(events):
            end = min(end, events[index + 1].trigger_index)
        if trigger < reader.first_sample_index or end - trigger < min_samples:
            frames.append(FrameCheck(event, reason='слишком короткое окно'))
            skipped += 1
            continue
        codes, _, step = _read_raw(reader, start, end)
        post = codes[trigger-start:]
        if min(post) == 0 or max(post) == (4092 if step == 4 else 4095):
            frames.append(FrameCheck(event, reason='крайние коды АЦП'))
            skipped += 1
            continue
        evidence = _evidence(codes, fs, step, trigger - start)
        if evidence is None:
            frames.append(FrameCheck(event))
            continue
        positions, period, swings, noise = evidence
        peaks = tuple((start + at, codes[at]) for at in positions)
        tail = DampedTail(event, peaks, period, tuple(map(float, swings)), noise)
        candidates.append(tail)
        frames.append(FrameCheck(event, tail))
    if stop_requested is not None and stop_requested():
        return None
    group = tuple(candidates) if single_frame else _repeated_tails(candidates, fs)
    return TailReport(len(frames), len(frames)-skipped, skipped, len(candidates), group, fs, single_frame, tuple(frames))
