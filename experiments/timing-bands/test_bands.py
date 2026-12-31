"""Checks using synthetic times only."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bands as b


class TestBands(unittest.TestCase):
    def test_search_matches_exhaustive_boundaries(self):
        # Count directly at every feasible interval start, without sorting.
        boat = np.array([0., 20., 61., 80.])
        tag = np.array([1.2, 21.194, 62.18, 81.223, 110.])
        scores = b.search(boat, tag)
        for ms in b.RADII:
            r = ms / 1000 + b.EPS
            best = 0
            for k in b.K:
                d = b.offsets(boat, tag, k).ravel()
                for x in np.clip(d - r, 0, 600):
                    best = max(best, np.count_nonzero((d - r <= x) & (x <= d + r)))
            self.assertEqual(scores[ms][0].hits, best)

    def test_clipping_and_closed_endpoints(self):
        d = np.array([-1.1, -1., 1., 599., 601., 601.1])
        self.assertEqual(b.slabs(d, 1., 1), [(2, 0., 0.), (2, 600., 600.)])
        self.assertEqual(b.slabs(d, 1., 3), [])

    def test_scale_then_earliest_interval(self):
        f = b.search(np.array([0., 1.]), np.array([2., 3., 5., 6.]), (3,), ties=True)[3]
        self.assertEqual([(v.k, v.shift) for v in f[:2]], [(0, 2.), (0, 5.)])
        self.assertEqual([v.k for v in f[2:6]], [-1, -1, 1, 1])

    def test_earliest_interval_across_windows(self):
        first = b.Fit(13, -2, 1., 1.004)
        later = b.Fit(13, -2, 1.001, 1.002)
        scores = {"a": [{3: [later]}], "b": [{3: [first]}], b.TARGET: [{3: [first]}]}
        self.assertEqual(b.strongest(scores, 0, 3), "b")

    def test_side_boundary_inside_optimal_interval(self):
        fit = b.Fit(1, 0, .998, 1.002)
        d = np.array([[1., .979, 1.030]])
        points = b.breakpoints(d, fit)
        self.assertEqual(len(points), 5)
        self.assertEqual([b.counts(b.labels(d, x))[1] for x in points], [0, 0, 1, 1, 1])

    def test_bands_and_unassigned(self):
        d = np.array([[-.038, -.021, -.003, .003, .021, .038, .004]])
        self.assertEqual(b.counts(b.labels(d, 0.)), (2, 2, 2, 1))
        with self.assertRaises(ValueError):
            b.labels(np.array([[.001], [.030]]), 0.)

    def test_directions_skips_and_minimum(self):
        y = np.array([1] * 12 + [0, 3] + [2] * 10)
        self.assertEqual(b.step(y), (1, 0, 10, "compatible"))
        self.assertEqual(b.step(y[::-1]), b.step(y))
        self.assertEqual(b.step(y[:-1])[-1], "abstain")
        self.assertEqual(b.step(np.array([1, 3] * 10)), (19, 9, 10, "fails"))

    def test_allowance_and_early_tie(self):
        y = np.array([2] + [1] * 12 + [2] * 9 + [3] * 10)
        self.assertEqual(b.step(y), (2, 1, 10, "compatible"))
        y[1] = 2
        self.assertEqual(b.step(y), (2, 2, 11, "fails"))

    def test_elapsed_quarters(self):
        self.assertEqual(b.quarters(np.array([0., 1., 2., 3., 4.])).tolist(), [0, 1, 2, 3, 3])


if __name__ == "__main__":
    unittest.main()
