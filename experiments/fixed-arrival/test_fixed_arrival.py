"""Synthetic controls for the joint fit. No recording required."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixed_arrival import decision, slack
import geometry as g


def arrivals(points, sources):
    travel = np.linalg.norm(points - sources[:, None, :], axis=-1) / 1475
    received = travel + np.arange(4)[:, None]
    return received - received[:, :1]


class Fixed(unittest.TestCase):
    def setUp(self):
        self.p = np.tile([[0., 0., 0.], [1200., 0., 0.], [0., 900., 0.],
                          [200., 200., 0.]], (4, 1, 1))
        self.x = np.tile([14., 24., -90.], (4, 1))
        self.t = arrivals(self.p, self.x)

    def test_interior_speed_and_moving_buoys(self):
        self.p[:, 0, 0] += np.arange(4)
        t = arrivals(self.p, self.x)
        result = g.solve(self.p, t)
        self.assertEqual(result.status, "F")
        self.assertTrue(g.verify(result.point, result.speed, self.p, t))
        self.assertGreaterEqual(slack(result, self.p, t), g.EPS)
        for c in (1450, 1500):
            self.assertFalse(g.verify(self.x[0], c, self.p, t))

    def test_separately_possible(self):
        self.x[-1, 0] += 40
        t = arrivals(self.p, self.x)
        for k in range(4):
            self.assertTrue(g.verify(self.x[k], 1475, self.p[k:k+1], t[k:k+1]))
        self.assertEqual(g.solve(self.p, t).method, "cycle2")

    def test_spatial_contradiction_without_drift(self):
        self.p[:, 1] = self.p[:, 0]
        self.assertEqual(g.drift_cycle(self.p, self.t), 0)
        result = g.solve(self.p, self.t)
        self.assertEqual(result.status, "X")
        self.assertTrue(result.method.startswith("cover"))

    def test_limits_are_not_exclusions(self):
        self.assertEqual(g.solve(self.p, self.t, max_depth=0).status, "U")
        self.assertEqual(g.solve(self.p, self.t, max_boxes=0).status, "U")

    def test_guard(self):
        p = np.zeros_like(self.p)
        x = [0., 0., -50.]
        t = np.zeros_like(self.t)
        t[:, 2] = 2 * (2 / 1450 + g.DELTA)
        self.assertFalse(g.verify(x, 1450, p, t))
        self.assertEqual(g.drift_cycle(p, t), 0)
        t[:, 2] -= 3 * g.EPS / 1450
        self.assertTrue(g.verify(x, 1450, p, t))

    def test_emission_cannot_follow_first_arrival(self):
        p = np.zeros_like(self.p)
        t = np.zeros_like(self.t)
        t[:, 1:] = 6 / 1450
        case = g.Result("F", "synthetic", (0., 0., -1.), 1450.)
        self.assertFalse(g.verify(case.point, case.speed, p, t))
        self.assertAlmostEqual(slack(case, p, t), 2 + 1450 * g.DELTA - 5)

    def test_box_bounds_include_corners(self):
        v = self.p[None, ...]
        h = np.array([12., 4., 2.])
        r = np.linalg.norm(v, axis=-1)
        bound = g.difference(r) + g.padding(v, r, h)
        for signs in np.ndindex(2, 2, 2):
            corner = v + (2 * np.array(signs) - 1) * h
            self.assertTrue(np.all(g.difference(np.linalg.norm(corner, axis=-1))
                                   <= bound + g.EPS))

    def test_decision(self):
        self.assertEqual(decision("FF", []), "failed")
        self.assertEqual(decision("FU", []), "unresolved")
        self.assertEqual(decision("FX", ["F"]), "sensitive")
        self.assertEqual(decision("FX", ["X"]), "robust here")


if __name__ == "__main__":
    unittest.main()
