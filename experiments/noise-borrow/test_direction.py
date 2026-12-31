"""Hand-built histories only. No reserved records."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import direction as r


class TestDirection(unittest.TestCase):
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
        np.testing.assert_array_equal(means[:, 0], [[.65625]*3, [.75, -.75, 0.]])

    def test_equal_length_and_perpendicular(self):
        d = r.normalize(np.array([[1., 1., 1.], [1., -1., 0.]]))
        before = self.x.copy(), self.y.copy()
        gap, ten, values = r.evaluate(self.x, self.y, d)
        np.testing.assert_array_equal(self.x, before[0])
        np.testing.assert_array_equal(self.y, before[1])
        np.testing.assert_allclose(gap[0, :, 0], gap[0, :, 1])
        np.testing.assert_allclose(gap[1, :, 1], 0., atol=1e-14)
        self.assertFalse(ten[1, :, 1].any())
        self.assertTrue(ten[1, -1, 0])
        np.testing.assert_allclose(values[0, :, 1], values[0, :, 2])
        self.assertEqual(values[1, -1, 3], values[1, -1, 0])
        # Last signed step is -0.5, applied only to the first 375 rows.
        expected = r.estimate(self.y[1:] + .75*.5*np.sqrt(3)*d[1])
        np.testing.assert_allclose(values[1, -1, 2], expected[0])
        rows = r.magnitudes((values-.5)**2).mean(1)
        self.assertAlmostEqual(rows[0, 1], rows[0, 2])
        self.assertNotEqual(rows[1, 1], rows[1, 2])

    def test_control_uses_random_long_mean(self):
        self.x[:, :-125] += .32
        d = r.normalize(-np.ones((2, 3)))
        _, ten, values = r.evaluate(self.x, self.y, d)
        j = r.STEPS.index(-.3)
        self.assertFalse(ten[:, j, 0].any())
        self.assertTrue(ten[:, j, 1].all())
        np.testing.assert_allclose(values[:, j, 3], r.estimate(self.y-.75*.62))
        np.testing.assert_array_equal(values[:, j, 2], values[:, j, 0])

    def test_invalid_directions(self):
        with self.assertRaises(ValueError):
            r.normalize(np.zeros((2, 3)))
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y, np.ones((2, 3)))

    def test_weights(self):
        a = np.eye(21)
        weights = r.magnitudes(a).mean(1)
        np.testing.assert_allclose(weights, [1/11] + [1/22]*20)

    def test_invalid_segments(self):
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y[:, 1:], np.eye(3)[:2])
        with self.assertRaises(ValueError):
            r.choose(self.x*0)
        self.x[0, 0, 0] = np.inf
        with self.assertRaises(ValueError):
            r.choose(self.x)

    def test_draws_keep_all_methods_together(self):
        rows = np.random.default_rng(100).random((9, 3))
        indices = np.random.default_rng([5135, 51264, 90]).integers(9, size=(103, 9))
        roots = np.sqrt(rows[indices].mean(1))
        expected = roots[:, [0, 0, 1]] - roots[:, [2, 1, 2]]
        np.testing.assert_allclose(r.resample(rows, 103), expected,
                                   rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
