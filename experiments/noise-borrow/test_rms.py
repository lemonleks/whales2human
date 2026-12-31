"""Small fixtures only. No calibration or evaluation IDs."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rms as r
from selector import observe


class TestRMS(unittest.TestCase):
    def setUp(self):
        self.x = np.tile([-1., 0., 1., 0., 0.], (2, 3, 100)).transpose(0, 2, 1).copy()
        self.y = np.random.default_rng(72).normal(size=(2, 50, 3))
        self.d = np.array([[1., 1., 1.], [1., -1., 0.]])
        self.d /= np.linalg.norm(self.d, axis=1, keepdims=True)

    def test_old_score_and_scale(self):
        x = np.random.default_rng(90).normal(size=self.x.shape)
        gap, b, full = r.scores(x)
        old, recent, long = observe(x)
        np.testing.assert_array_equal(gap[:, 0], old)
        np.testing.assert_array_equal(b, recent)
        np.testing.assert_array_equal(full, long)
        np.testing.assert_allclose(r.scores(x*3 + [1., 2., -3.])[0], gap)

    def test_rank_and_ambiguous_split(self):
        self.assertEqual(r.split_at(np.array([7., 3., 1., 4.]), 2), (3., 4., 3.5))
        self.assertEqual(r.TARGET, 11496)
        self.assertEqual(r.FIRST, 133184)
        with self.assertRaises(ValueError):
            r.split_at(np.array([1., 2., 2., 3.]), 2)

    def test_ten_at_equality(self):
        x = self.x*0
        x[:, :-125] = .875
        x[:, -4:] = 6.25*np.array([15., -15., 5., -5.])[:, None]
        gap, ten, _ = r.evaluate(x, self.y, self.d, [.14, .14])
        np.testing.assert_array_equal(gap[:, 0], .14)
        self.assertTrue(ten[:, 0].all())

    def test_cancellation_after_grouping(self):
        before = self.x.copy(), self.y.copy()
        gap, ten, values = r.evaluate(self.x, self.y, self.d, [.14, .14])
        np.testing.assert_array_equal(self.x, before[0])
        np.testing.assert_array_equal(self.y, before[1])
        np.testing.assert_allclose(gap[1, :, 0], 0., atol=1e-14)
        np.testing.assert_allclose(gap[1, :, 1], np.abs(r.STEPS)/np.sqrt(.4))
        self.assertFalse(ten[1, -1, 0])
        self.assertTrue(ten[1, -1, 1])
        np.testing.assert_array_equal(values[0, :, 1], values[0, :, 2])
        self.assertEqual(values[1, -1, 0], values[1, -1, 2])
        rows = r.weighted((values-.5)**2)
        self.assertEqual(rows[0, 1], rows[0, 2])
        self.assertNotEqual(rows[1, 1], rows[1, 2])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            r.scores(self.x*0)
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y, self.d*2, [.14, .25])
        with self.assertRaises(ValueError):
            r.evaluate(self.x, self.y[:, 1:], self.d, [.14, .25])

    def test_decisions_need_both_gains_and_rate(self):
        bounds = np.array([[.01, .02], [.03, .04]])
        self.assertEqual(r.decision(bounds, [-.009, .009]), (True, "supported"))
        self.assertEqual(r.decision(bounds, [-.009, .01]), (False, "unresolved"))
        bounds[1] = [-.01, 0.]
        self.assertEqual(r.decision(bounds, [-.002, .005]), (True, "unresolved"))
        bounds[1] = [-.01, -.001]
        self.assertEqual(r.decision(bounds, [-.01, .01]), (False, "contradicted"))

    def test_draws_keep_models_and_zero_together(self):
        rows = np.random.default_rng(100).random((9, 4))
        rows[:, 3] = [-1., 0., 1.]*3
        ids = np.random.default_rng([5135, 133184, 90]).integers(9, size=(103, 9))
        means = rows[ids].mean(1)
        roots = np.sqrt(means[:, :3])
        expected = np.column_stack((roots[:, :2]-roots[:, 2:3], means[:, 3]))
        np.testing.assert_allclose(r.resample(rows, 103), expected, rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
