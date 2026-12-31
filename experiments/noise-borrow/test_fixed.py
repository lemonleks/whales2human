"""Small fixtures only. No reserved records."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed as r


class TestFixed(unittest.TestCase):
    def setUp(self):
        self.x = np.tile([-1., 0., 1., 0., 0.], (2, 3, 100)).transpose(0, 2, 1).copy()
        self.y = np.random.default_rng(72).normal(size=(2, 50, 3))
        self.d = np.array([[1., 1., 1.], [1., -1., 0.]])
        self.d /= np.linalg.norm(self.d, axis=1, keepdims=True)

    def test_endpoints_and_constant_weight(self):
        gap = np.full((2, 21), r.T)
        gap[0, :3] = [0., r.T/2, 2*r.T]
        w = r.weights(gap)
        np.testing.assert_array_equal(w[1], 0.)
        np.testing.assert_array_equal(w[0, 2:], 0.)
        np.testing.assert_array_equal(w[0, :2, 1], [.75, .375])
        np.testing.assert_array_equal(w[0, :2, 0], .24691)
        gap[0, 0] = np.nextafter(r.T, 0.)
        self.assertGreater(r.weights(gap)[0, 0, 1], 0.)
        np.testing.assert_array_equal(r.weights(gap)[0, 1:], w[0, 1:])

    def test_signs(self):
        # Zero carries twice the weight of one signed nonzero view.
        x = np.zeros((2, 21))
        x[0, 0] = 1.
        x[1, 1] = 1.
        np.testing.assert_allclose(r.average(x), [1/11, 1/22])

    def test_blend_before_correlation(self):
        self.x[0, :-125] += 1.
        before = self.x.copy(), self.y.copy()
        gap, w, values = r.evaluate(self.x, self.y, self.d)
        np.testing.assert_array_equal(self.x, before[0])
        np.testing.assert_array_equal(self.y, before[1])
        np.testing.assert_array_equal(values[1, 0], values[1, 0, 0])
        np.testing.assert_array_equal(w[1, 0], [.24691, .75])
        np.testing.assert_allclose(gap[1], np.abs(r.STEPS)/np.sqrt(.4))
        j = r.STEPS.index(.1)
        full = .75*np.sqrt(3)*.1*self.d[1]
        expected = r.estimate(self.y[1:] - full*(1-.1/(r.T*np.sqrt(.4))))
        np.testing.assert_allclose(values[1, j, 2], expected[0])
        np.testing.assert_array_equal(values[gap >= r.T, 0], values[gap >= r.T, 2])
        rows = r.average((values-.5)**2)
        np.testing.assert_array_equal(rows[0], rows[0, 0])
        self.assertNotEqual(rows[1, 1], rows[1, 2])
        fixed = r.estimate(self.y[1:] - .24691*np.sqrt(3)*.1*self.d[1])
        np.testing.assert_allclose(values[1, j, 1], fixed[0])

    def test_scale_and_translation(self):
        original = r.evaluate(self.x, self.y, self.d)[2]
        shift = np.array([1., 2., -3.])
        moved = r.evaluate(self.x+shift, self.y+shift, self.d)[2]
        np.testing.assert_allclose(moved, original, atol=1e-14)
        self.x[:, :-125] += .125
        first = r.observe(self.x, self.d)[0]
        scaled = r.observe(3*self.x, self.d)[0]
        np.testing.assert_allclose(first[:, 0], scaled[:, 0])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            r.observe(self.x*0, self.d)
        with self.assertRaises(ValueError):
            r.observe(self.x, self.d*2)
        with self.assertRaises(ValueError):
            r.weights(np.full((2, 21), np.nan))
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y[:, 1:], self.d)

    def test_resampling(self):
        rows = np.random.default_rng(100).random((9, 2))
        ids = np.random.default_rng([5135, 165952, 90]).integers(9, size=(103, 9))
        roots = np.sqrt(rows[ids].mean(1))
        np.testing.assert_allclose(r.resample(rows, 103), roots[:, 0]-roots[:, 1],
                                   rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
