"""Small fixtures only. No reserved records."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import large as r


class TestLargeShifts(unittest.TestCase):
    def setUp(self):
        self.x = np.tile([-1., 0., 1., 0., 0.], (2, 3, 100)).transpose(0, 2, 1).copy()
        self.y = np.random.default_rng(72).normal(size=(2, 50, 3))
        self.d = np.array([[1., 1., 1.], [1., -1., 0.]])
        self.d /= np.linalg.norm(self.d, axis=1, keepdims=True)

    def test_boundaries(self):
        edges = r.T*np.array([.75, 1., 1.25])
        np.testing.assert_array_equal(r.classify(np.nextafter(edges, 0.)), [-1, 0, 1])
        np.testing.assert_array_equal(r.classify(edges), [0, 1, -1])
        np.testing.assert_array_equal(r.classify(np.nextafter(edges, np.inf)), [0, 1, -1])

    def test_steps(self):
        np.testing.assert_array_equal(r.STEPS, [.3, -.3, .35, -.35, .4, -.4, .45, -.45, .5, -.5])

    def test_fixed_on_both_sides(self):
        before = self.x.copy(), self.y.copy()
        gap, scores = r.evaluate(self.x, self.y, self.d)
        np.testing.assert_array_equal(self.x, before[0])
        np.testing.assert_array_equal(self.y, before[1])
        np.testing.assert_allclose(gap[1], np.abs(r.STEPS)/np.sqrt(.4))
        # Offset the +0.30 displacement so one view lands in each band.
        target = np.array([.125, .16])[:, None, None]
        self.x[:, :-125] += target - np.sqrt(3)*.30*self.d[:, None]
        gap, scores = r.evaluate(self.x, self.y, self.d)
        np.testing.assert_array_equal(r.classify(gap[:, 0]), [0, 1])
        expected = r.estimate(self.y - .24691*target)
        np.testing.assert_allclose(scores[:, 0, 1], expected)
        np.testing.assert_allclose(scores[:, 0, 0], r.estimate(self.y))

    def test_pooled_denominators(self):
        band = np.full((3, 10), -1)
        band[0, :3] = [0, 0, 1]
        band[1, :2] = [1, 0]
        squared = np.ones((3, 10, 2))
        squared[0, 0] = [4., 0.]
        squared[1, :2] = [0., 9.]
        rows = r.group(band, squared)
        np.testing.assert_array_equal(rows[2], 0.)
        np.testing.assert_array_equal(rows.sum(0), [[3, 5, 10], [2, 1, 10]])
        expected = np.sqrt([10/3, 10/2])-np.sqrt([5/3, 1/2])
        np.testing.assert_allclose(r.gain(rows.sum(0)), expected)
        with self.assertRaises(ValueError):
            r.gain(rows[2])

    def test_scale_and_translation(self):
        original = r.evaluate(self.x, self.y, self.d)[1]
        shift = np.array([1., 2., -3.])
        moved = r.evaluate(self.x+shift, self.y+shift, self.d)[1]
        np.testing.assert_allclose(moved, original, atol=1e-14)
        self.x[:, :-125] += .125
        first = r.observe(self.x, self.d)[0]
        # Scale both the history and its imposed shift (+0.30 to +0.45).
        scaled = r.observe(1.5*self.x, self.d)[0]
        np.testing.assert_allclose(first[:, r.STEPS.index(.30)], scaled[:, r.STEPS.index(.45)])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            r.observe(self.x*0, self.d)
        with self.assertRaises(ValueError):
            r.observe(self.x, self.d*2)
        with self.assertRaises(ValueError):
            r.classify(np.full((2, 10), np.nan))
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y[:, 1:], self.d)

    def test_resampling(self):
        rows = np.random.default_rng(100).random((9, 2, 3))
        ids = np.random.default_rng([5135, 297024, 90]).integers(9, size=(103, 9))
        total = rows[ids].sum(1)
        roots = np.sqrt(total[..., 1:]/total[..., :1])
        np.testing.assert_allclose(r.resample(rows, 103), roots[..., 1]-roots[..., 0],
                                   rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
