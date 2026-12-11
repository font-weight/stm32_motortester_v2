"""Synthetic ADC data; independently compare rendered samples to a scalar median."""
from dataclasses import replace
from struct import pack
from threading import Event
import unittest
from unittest.mock import patch

from motortester.gui_stream import (_detail, _HeldReader, _Scan, DETAIL_SAMPLES,
                                   LiveSnapshot, POINT_BUDGET, Selection)
from motortester.stream_model import StreamBlock, StreamIdentity
from motortester.stream_view import Discontinuity, Viewport, minmax_envelope


class Reader:
    identity = StreamIdentity("display-filter", 1, 1, 50000, "synthetic")
    first_sample_index = 2**54 + 7

    def __init__(self, codes):
        self.raw = pack(f"<{len(codes)}H", *codes)
        self.end_sample_index = self.first_sample_index + len(codes)

    def iter_raw(self, start, stop, chunk_samples=8192):
        for first in range(start, stop, chunk_samples):
            begin = 2 * (first - self.first_sample_index)
            count = min(chunk_samples, stop - first)
            yield StreamBlock(self.identity, first, self.raw[begin:begin + 2*count])


class DisplayFilterTests(unittest.TestCase):
    def test_held_snapshot_retains_observed_gap_but_allows_pan_past_soft_clip(self):
        reader = Reader([10, 10, 10, 10, 100, 0, 0, 0, 0, 0])
        first, end = reader.first_sample_index, reader.end_sample_index
        window = Selection(first, end)
        prefix = minmax_envelope(reader, Viewport(first, first+5))
        loss = replace(prefix, viewport=Viewport(first, end), outcome="loss",
                       discontinuities=(Discontinuity(first+5, first+7, "loss"),))
        snapshot = LiveSnapshot(reader.identity, 1, first, end, loss,
                                raw_available_start=first, raw_u16le=reader.raw)
        held = _HeldReader(snapshot)
        self.assertEqual(held.end_sample_index, first+5)
        with self.assertRaises(ValueError):
            tuple(held.iter_raw(first+4, first+6))
        for smoothing in (False, True):
            frame = _detail(held, window, Event(), smoothing=smoothing)
            self.assertEqual(frame.covered_until, first+5)
            self.assertIn("loss", frame.outcome)
            self.assertEqual(frame.segments[0][1][-1], 100)
            self.assertEqual(frame.segments[0][0][-1], 4 / 50000)
            after = _detail(held, Selection(first+7, end), Event(), smoothing=smoothing)
            self.assertEqual(after.segments, ())
            self.assertIn("loss", after.outcome)
        soft = minmax_envelope(reader, Viewport(first-2, first+5))
        held = _HeldReader(replace(snapshot, envelope=soft))
        self.assertEqual(held.end_sample_index, end)
        frame = _detail(held, window, Event(), smoothing=True)
        self.assertEqual(frame.segments[0][1], (10, 10, 10, 10, 10, 0, 0, 0, 0, 0))

    def test_three_original_neighbours_across_bins_and_viewport_edges(self):
        reader = Reader([4000, 4, 4092, 8, 0, 4088, 4000])
        first, end = reader.first_sample_index, reader.end_sample_index
        # Includes one original neighbour outside each side of the view. Using
        # the raw extrema or filtering the on-screen values would differ.
        part = _detail(reader, Selection(first+1, end-1), Event(), smoothing=True)
        x, y = part.segments[0]
        self.assertEqual(y, (4000, 8, 8, 8, 4000))
        self.assertEqual(x, tuple(i / 50000 for i in range(5)))
        whole = _detail(reader, Selection(first, end), Event(), smoothing=True)
        self.assertEqual(whole.segments[0][1], (4000, *y, 4000))

    def test_detail_rejects_disputed_block(self):
        reader = Reader([1000, 2, 2, 2])
        first, end = reader.first_sample_index, reader.end_sample_index
        for offset in (-1, 1):
            with self.subTest(offset=offset):
                disputed = StreamBlock(reader.identity, first+2+offset, reader.raw[4:])
                blocks = [StreamBlock(reader.identity, first, reader.raw[:4]), disputed]
                with patch.object(reader, "iter_raw", return_value=iter(blocks)), self.assertRaises(ValueError):
                    _detail(reader, Selection(first, end), Event(), smoothing=True)

    def test_large_overview_and_detail_match_reference_at_job_and_block_edges(self):
        codes = [4 * (i % 17) for i in range(DETAIL_SAMPLES + 257)]
        for at in (0, 8191, 8192, DETAIL_SAMPLES-1, DETAIL_SAMPLES, len(codes)-1):
            codes[at] = 4092
        expected = list(codes)
        for i in range(1, len(codes)-1):
            expected[i] = sorted(codes[i-1:i+2])[1]
        reader = Reader(codes)
        first, end = reader.first_sample_index, reader.end_sample_index
        scan = _Scan(reader, None, 1)
        while not scan.finished:
            summary = scan.step(Event()).summary
        for points, reference in ((summary.points, codes), (summary.filtered_points, expected)):
            self.assertEqual(points[0].sample_index, first)
            self.assertEqual(points[-1].sample_index, end-1)
            for p in points:
                self.assertEqual(p.code, reference[p.sample_index-first])
            wanted = []
            for start in range(0, len(reference), summary.bin_samples):
                # Four possible extrema/endpoints for this bin; derive the exact
                # expected indices (including ties) independently of the renderer.
                chunk = reference[start:start+summary.bin_samples]
                indices = {0, chunk.index(min(chunk)), chunk.index(max(chunk)), len(chunk)-1}
                wanted.extend(start+i for i in sorted(indices))
            self.assertEqual([p.sample_index-first for p in points], wanted)
        part = _detail(reader, Selection(first, first+DETAIL_SAMPLES), Event(), smoothing=True)
        xs, ys = part.segments[0]
        self.assertLessEqual(len(xs), POINT_BUDGET)
        self.assertEqual(tuple(expected[round(t * 50000)] for t in xs), ys)
