"""Synthetic positions and controls, without the recordings or any navigation files."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import top_arrivals as g


class Geometry(unittest.TestCase):
    def test_known_source(self):
        points = np.array([(0, 0, -10), (100, 0, -10), (0, 100, -10), (0, 0, -20)])
        times = np.linalg.norm(points - (20, 30, -80), axis=1) / g.SPEEDS[0]
        count, found = g.witness(points.tolist(), times.tolist())
        self.assertTrue(found and count >= 1)
        self.assertLess(g.violations(points, times)[1], 0)
        times[-1] += 1
        self.assertGreater(g.violations(points, times)[0], 0)
        self.assertFalse(g.witness(points.tolist(), times.tolist())[1])

    def test_pairwise_insufficient(self):
        # Receiver 0 is at the midpoint of 1 and 2 but is 30 ms later than both.
        points = np.array([(0, 0, -10), (-100, 0, -10), (100, 0, -10), (0, 100, -9)])
        times = np.array([.030, 0, 0, 0])
        pair, full = g.violations(points, times)
        self.assertLess(pair, 0)
        self.assertGreater(full, 36)
        self.assertFalse(g.witness(points.tolist(), times.tolist())[1])

    def test_two_roots(self):
        points = [(3, 0, -100), (3.75, 3, -100), (3.75, 0, -97), (5, -16/3, -100)]
        times = np.linalg.norm(np.array(points) - (5, 0, -100), axis=1) / g.SPEEDS[0]
        self.assertEqual(g.witness(points, times.tolist()), (2, True))

    def test_own_times_and_channel_order(self):
        tracks = np.zeros((1400, 4, 3))
        tracks[:, :, 0] = np.arange(1400)[:, None] + 100 * np.arange(4)
        ticks = [0, 100000, 200000, 300000]
        np.testing.assert_allclose(g.sample(tracks, ticks)[:, 0],
                                   [1425.14030, 1526.14030, 1627.14030, 1328.14030])
        # The two half-second ties round to different sides.
        nearest = g.sample(tracks, [35970, 135970, 0, 0], True)
        self.assertEqual(list(nearest[:, 0]), [1426, 1526, 1625, 1325])

    def test_controls_weight_each_reference_once(self):
        success = g.Case(1, True, False, False)
        excluded = g.Case(0, False, True, True)
        unknown = g.Case(0, False, False, False)
        cases = {(i, j): success if i == j else (excluded if i < 2 else unknown)
                 for group in ([0, 1], [2, 3, 4]) for i in group for j in group}
        self.assertEqual(g.bounds(cases, range(5)), (1, 1, 0, Fraction(3, 5), Fraction(2, 5), 1))
        with self.assertRaises(ValueError):
            g.bounds(cases, [0, 2, 3])

    def test_boundaries(self):
        self.assertEqual(g.decision((-1, 0), []), "failed")
        self.assertEqual(g.decision((0, 1), []), "unresolved")
        self.assertEqual(g.decision((1, 1), [(0, 1)]), "unresolved")
        self.assertEqual(g.decision((1, 1), [(1, 1)]), "supported here")


if __name__ == "__main__":
    unittest.main()
