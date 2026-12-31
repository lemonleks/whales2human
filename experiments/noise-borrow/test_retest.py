"""Hand-built histories only. No reserved records."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retest as r


class TestRetest(unittest.TestCase):
    def setUp(self):
        self.x = np.tile([-1., 0., 1., 0., 0.], (2, 3, 100)).transpose(0, 2, 1).copy()
        self.y = np.random.default_rng(72).normal(size=(2, 50, 3))

    def test_threshold_and_cancellation(self):
        # Mean gap 0.875 and residual scale 6.25 are exact in binary64.
        x = np.zeros_like(self.x)
        x[0, :-125] = .875
        x[1, :-125] = [1., -1., 0.]
        x[:, -4:] = 6.25*np.array([15., -15., 5., -5.])[:, None]
        gap, ten, means = r.choose(x)
        np.testing.assert_array_equal(gap, [.14, 0.])
        np.testing.assert_array_equal(ten, [True, False])
        np.testing.assert_array_equal(means[:, 0], [[0., 0., 0.], [.75, -.75, 0.]])

    def test_agreement_and_difference_after_grouping(self):
        self.x[0, :-125] += 1.
        before = self.x.copy(), self.y.copy()
        gap, ten, estimates = r.evaluate(self.x, self.y)
        np.testing.assert_array_equal(self.x, before[0])
        np.testing.assert_array_equal(self.y, before[1])
        self.assertTrue(ten[0].all())
        np.testing.assert_allclose(gap[1], np.abs(r.STEPS)/np.sqrt(.4))
        self.assertFalse(ten[1, 1])
        self.assertTrue(ten[1, 3])
        shifted = self.x[1:].copy()
        shifted[:, :-125] += .05
        expected = r.estimate(self.y[1:] - shifted.mean(1, keepdims=True))
        np.testing.assert_allclose(estimates[1, 1, 1], expected[0])
        rows = r.magnitudes((estimates-.5)**2).mean(1)
        self.assertEqual(rows[0, 0], rows[0, 1])
        self.assertNotEqual(rows[1, 0], rows[1, 1])

    def test_weights(self):
        a = np.eye(21)
        weights = r.magnitudes(a).mean(1)
        np.testing.assert_allclose(weights, [1/11] + [1/22]*20)

    def test_invalid_segments(self):
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y[:, 1:])
        with self.assertRaises(ValueError):
            r.choose(self.x*0)
        self.x[0, 0, 0] = np.inf
        with self.assertRaises(ValueError):
            r.choose(self.x)

    def test_draws_keep_both_methods_together(self):
        rows = np.random.default_rng(100).random((9, 2))
        indices = np.random.default_rng([5135, 34880, 90]).integers(9, size=(103, 9))
        roots = np.sqrt(rows[indices].mean(1))
        np.testing.assert_allclose(r.resample(rows, 103), roots[:, 0]-roots[:, 1],
                                   rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
