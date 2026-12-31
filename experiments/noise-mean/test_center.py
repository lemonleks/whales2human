"""Offline checks on fixtures outside the evaluation range."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import center as m


class Calibration(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(31).standard_normal((3, 125, 3))

    def test_start_and_recursion(self):
        h = .7
        y = m.ar1(self.x, h)
        np.testing.assert_array_equal(y[:, 0], self.x[:, 0])
        np.testing.assert_allclose(y[:, 1:] - h*y[:, :-1],
                                   np.sqrt(1 - h*h)*self.x[:, 1:], atol=1e-15)
        np.testing.assert_array_equal(m.ar1(self.x, 0.), self.x)

    def test_prefix_ignores_future(self):
        x = self.x.copy()
        x[:, 50:] += 100
        before = m.paired(m.ar1(self.x[:, :50], .7))
        after = m.paired(m.ar1(x, .7)[:, :50])
        np.testing.assert_array_equal(before, after)

    def test_axis_offsets_affect_only_zero_arm_and_energy(self):
        x = self.x[:, :50]
        before = m.paired(x)
        after = m.paired(x + [1, -2, 3])
        for i in (0, 2, 3):
            np.testing.assert_allclose(before[i], after[i], atol=1e-12)
        self.assertTrue(np.all(before[1] < after[1]))
        self.assertTrue(np.all(before[4] < after[4]))

    def test_equal_on_zero_mean_and_negative_estimates_retained(self):
        half = self.x[:, :25]
        x = np.concatenate((half, -half), axis=1)
        c, z, *_ = m.paired(x)
        np.testing.assert_allclose(c, z, atol=1e-14)
        self.assertTrue((m.estimate(m.ar1(self.x, -.7), True)[0] < 0).all())

    def test_pooled_adjacent_pairs_do_not_cross_records(self):
        c, z, a, bc, bz = m.paired(self.x)
        for i, x in enumerate(self.x):
            for y, r, b in ((x - x.mean(axis=0), c[i], bc[i]), (x, z[i], bz[i])):
                p, q = y[:-1].ravel(), y[1:].ravel()
                self.assertAlmostEqual(b, p@p + q@q)
                self.assertAlmostEqual(r, 2*(p@q)/b)
                self.assertAlmostEqual(a[i], (q-p)@(q-p))

    def test_invalid_samples_stop(self):
        for x in (self.x[0], self.x[:, :49], self.x[:, :, :2], self.x[:0],
                  self.x*np.nan, np.zeros_like(self.x), np.ones_like(self.x)):
            for center in (True, False):
                with self.assertRaises(ValueError):
                    m.estimate(x, center)

    def test_threshold_and_blend(self):
        n = np.array([-.3, -.15, 0., .075, .15, .3])
        old = np.zeros_like(n)
        models, weights, switch = m.policies(old, n)
        np.testing.assert_array_equal(switch, [1, 0, 0, 0, 0, 1])
        np.testing.assert_allclose(weights, [.8, .5, 0., .2, .5, .8])
        np.testing.assert_allclose(models["Mix"], n*weights)
        np.testing.assert_allclose(models["Switch"], n*switch)
        np.testing.assert_allclose(models["Half"], n/2)
        np.testing.assert_array_equal(models["Keep"], old)
        np.testing.assert_array_equal(models["Fresh"], n)

    def test_overshoot_can_raise_estimate_and_lose_accuracy(self):
        x = m.margins(np.array([.6, .6]), np.array([.68, .9]))
        np.testing.assert_allclose(x, [[.1, .08, .03, .02, .0096],
                                       [.1, .30, .25, -.20, -.03]])

    def test_paired_resampling_across_batch_boundary(self):
        rows = np.arange(35).reshape(7, 5)
        idx = np.random.default_rng([5135, 8256, 90]).integers(7, size=(253, 7))
        np.testing.assert_allclose(m.resample(rows, 253), rows[idx].mean(axis=1))

    def test_any_failure_and_boundary(self):
        self.assertEqual(m.verdict(np.array([[1, 2], [2, 3]])), "supported")
        for limits in ([0, 1], [-2, 0], [-1, 1]):
            self.assertEqual(m.verdict(np.array([[1, 2], limits])), "unresolved")
        self.assertEqual(m.verdict(np.array([[0, 1], [-2, -1]])), "contradicted")


if __name__ == "__main__":
    unittest.main()
