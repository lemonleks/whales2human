"""Boundary, control and decision checks. No archive files required."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import F, K, bounds, hits, rotations, select, shortlists, verdict


class TestSearch(unittest.TestCase):
    def test_clock_direction_and_rounding(self):
        row = {"start": "-0.001", "seconds_b": "0.1"}
        self.assertEqual(bounds(row), (82, 8274))
        self.assertEqual(bounds(row, 10), (902, 7455))

    def test_half_open_and_unlabelled(self):
        windows = np.array([[2, 4], [4, 6], [8, 11]])
        self.assertEqual(hits(np.array([0, 4, 11]), windows).tolist(), [False, True, False])

    def test_earliest_tie_wrap_and_exact_gap(self):
        scores = np.array([9., 5, 1, 1, 5, 1, 1, 7])
        self.assertEqual(select(scores, 2, 4, 0).tolist(), [0, 4])
        self.assertEqual(select(scores, 2, 3, 1).tolist(), [1, 4])
        with self.assertRaises(ValueError):
            select(scores, 3, 4, 0)

    def test_rotations_match_direct_search(self):
        rng = np.random.default_rng(5475)
        for n in (29, 37, 51):
            windows = np.array([[0, 3], [5, 6], [10, 14], [n - 4, n]])
            for _ in range(8):
                peaks = select(rng.random(n), 4, 4, 0)
                direct = [hits((peaks - s) % n, windows).sum() for s in range(n)]
                np.testing.assert_array_equal(rotations(peaks, windows, n), direct)

    def test_equal_budgets_on_two_tones(self):
        x = np.zeros(F * 6)
        t = np.arange(2000) / F
        # Each budget can take the isolated high tone. Only the louder low
        # tone competes with the second high tone inside a single gap.
        for pos, hz, amplitude in [(F, 9000, 1), (2 * F, 9000, 1), (2 * F + 8000, 500, 3)]:
            x[pos:pos + len(t)] = amplitude * np.hanning(len(t)) * np.sin(2 * np.pi * hz * t)
        windows = np.array([[F, F + len(t)], [2 * F, 2 * F + len(t)]])
        band, broadband = shortlists(x)
        self.assertEqual((len(band), len(broadband)), (K, K))
        self.assertEqual(hits(band, windows).tolist(), [True, True])
        self.assertEqual(hits(broadband, windows).tolist(), [True, False])

    def test_gate(self):
        self.assertEqual(verdict(0, [1], [1], 1, 1, 100), "failed")
        self.assertEqual(verdict(1, [1], [1], 5, 5, 100), "supported here")
        for omit, check, band, diff in [(0, 1, 1, 1), (1, 0, 1, 1), (1, 1, 6, 1), (1, 1, 1, 6)]:
            self.assertEqual(verdict(1, [omit], [check], band, diff, 100), "unresolved")


if __name__ == "__main__":
    unittest.main()
