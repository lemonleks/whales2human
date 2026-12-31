"""Fixture tests only. No reserved simulations used here."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borrow as b


class TestBorrow(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(27)
        self.x = rng.normal(size=(4, 125, 3))
        self.y = rng.normal(size=(4, 50, 3))

    def test_boundary(self):
        for h in (0., .7):
            restart = b.ar1(self.y, h)
            linked = b.ar1(self.y, h, self.x[:, -1])
            np.testing.assert_array_equal(restart[:, 0], self.y[:, 0])
            np.testing.assert_allclose(linked[:, 0],
                                       h*self.x[:, -1] + np.sqrt(1-h*h)*self.y[:, 0])
            np.testing.assert_allclose(linked[:, 1:] - h*linked[:, :-1],
                                       np.sqrt(1-h*h)*self.y[:, 1:], atol=1e-15)
            if h == 0:
                np.testing.assert_array_equal(linked, restart)

    def test_previous_mean_only(self):
        old, c, z, borrowed, fixed = b.estimates(self.x, self.y)
        np.testing.assert_array_equal(old, b.estimates(self.x, self.y + 30)[0])
        for i, (x, y) in enumerate(zip(self.x, self.y)):
            for j, s in enumerate(b.STEPS):
                shifted = y + s
                for u, expected in ((shifted - x.mean(0), borrowed[i, j]),
                                    (shifted, fixed[i, j]),
                                    (shifted - shifted.mean(0), c[i]),
                                    (shifted - s, z[i])):
                    p, q = u[:-1].ravel(), u[1:].ravel()
                    self.assertAlmostEqual(2*(p@q)/(p@p + q@q), expected)

    def test_location_invariance(self):
        offset = np.array([1., -2., .5])
        first = b.estimates(self.x, self.y)
        second = b.estimates(self.x + offset, self.y + offset)
        for index in (0, 1, 3):
            np.testing.assert_allclose(first[index], second[index], atol=1e-14)
        self.assertFalse(np.allclose(first[4], second[4]))

    def test_invalid_records_stop(self):
        for x, y in ((self.x[:, :-1], self.y), (self.x, self.y[:2]),
                     (self.x, self.y[:, :-1]), (self.x[:, :, :2], self.y),
                     (self.x, self.y*np.nan), (self.x*0, self.y), (self.x, self.y*0)):
            with self.assertRaises(ValueError):
                b.estimates(x, y)
        with self.assertRaises(ValueError):
            b.estimate(np.ones_like(self.x))

    def test_signs_are_paired_before_root(self):
        x = np.array([[.7, .6, .8, .5, .7]])
        row = b.losses(.7, np.array([.5]), np.array([.8]), x)
        np.testing.assert_allclose(row, [[.04, .01, 0., .01, .02]])

    def test_threshold_and_signed_weight(self):
        old = np.zeros((1, 1))
        r = np.array([[-.3, -.15, .075, .15, .3]])
        keep, half, switch, mix = b.policies(old, r)
        np.testing.assert_array_equal(keep, old)
        np.testing.assert_allclose(half, r/2)
        np.testing.assert_array_equal(switch, [[-.3, 0., 0., 0., .3]])
        np.testing.assert_allclose(mix, r*[[.8, .5, .2, .5, .8]])

    def test_contrast_order(self):
        roots = np.tile([.3, .1, .2, .3, .5], (4, 1))
        roots[:, 2] = [.31, .32, .12, .33]
        np.testing.assert_allclose(b.contrasts(roots**2),
                                   [.2, .18, 0., -.02, 0., -.2, -.01, -.02, -.03],
                                   atol=1e-15)

    def test_whole_records_across_batches(self):
        rows = np.random.default_rng(5).random((7, 4, 5))
        idx = np.random.default_rng([5135, 9280, 90]).integers(7, size=(251, 7))
        np.testing.assert_allclose(b.resample(rows, 251),
                                   b.contrasts(rows[idx].mean(axis=1)), atol=1e-14)

    def test_decisions(self):
        self.assertEqual(b.verdict(np.array([[1, 2], [2, 3]])), "supported")
        for edge in ([-1, 1], [-1, 0], [0, 1]):
            self.assertEqual(b.verdict(np.array([[1, 2], edge])), "unresolved")
        self.assertEqual(b.verdict(np.array([[0, 1], [-2, -1]])), "contradicted")


if __name__ == "__main__":
    unittest.main()
