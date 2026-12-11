"""Display-only median and extrema from contiguous original ADC codes."""
import numpy as np

from .stream_view import DisplayPoint


def median3(raw):
    """Centred three-sample median. Keep the endpoints of this contiguous run."""
    codes = np.frombuffer(raw, dtype='<u2')
    result = codes.copy()
    if len(codes) >= 3:
        # Clamp the middle value between its neighbours. This also avoids
        # arithmetic overflow and fractional ADC codes in the 10-bit mode.
        left, centre, right = codes[:-2], codes[1:-1], codes[2:]
        np.clip(centre, np.minimum(left, right), np.maximum(left, right), out=result[1:-1])
    return result


def detail_points(codes, first_index, bin_width):
    """Reduce *after* filtering. Preserve global endpoints and ordered bin extrema."""
    if not len(codes):
        return ()
    full = len(codes) // bin_width * bin_width
    bins = codes[:full].reshape(-1, bin_width)
    starts = np.arange(0, full, bin_width)
    offsets = [starts + bins.argmin(axis=1), starts + bins.argmax(axis=1),
               [0, len(codes) - 1]]
    tail = codes[full:]
    if len(tail):
        offsets.append([full + tail.argmin(), full + tail.argmax()])
    selected = np.unique(np.concatenate(offsets))
    return tuple(DisplayPoint(first_index + int(i), int(codes[i])) for i in selected)


class OverviewBins:
    """Accumulate first/min/max/last per recording bin, including partial bins."""

    def __init__(self, first_index, bin_width):
        self.origin = first_index
        self.width = bin_width
        self.points = []
        self.current = None

    def add(self, first_index, codes):
        offset = 0
        while offset < len(codes):
            first = first_index + offset
            until_boundary = self.width - (first - self.origin) % self.width
            part = codes[offset:offset + until_boundary]
            low, high = int(part.argmin()), int(part.argmax())
            minimum = DisplayPoint(first + low, int(part[low]))
            maximum = DisplayPoint(first + high, int(part[high]))
            last = DisplayPoint(first + len(part) - 1, int(part[-1]))
            if self.current is None:
                head = DisplayPoint(first, int(part[0]))
            else:
                head, old_min, old_max, _ = self.current
                if old_min.code <= minimum.code:
                    minimum = old_min
                if old_max.code >= maximum.code:
                    maximum = old_max
            self.current = head, minimum, maximum, last
            if len(part) == until_boundary:
                self.points.extend(self._current_points())
                self.current = None
            offset += len(part)

    def _current_points(self):
        if self.current is None:
            return ()
        return sorted(set(self.current), key=lambda p: p.sample_index)

    def snapshot(self):
        return tuple(self.points) + tuple(self._current_points())
