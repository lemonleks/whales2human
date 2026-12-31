"""Small fixtures only. No training or evaluation IDs."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import selector as s


class TestSelector(unittest.TestCase):
    def setUp(self):
        self.x = np.tile([-1., 0., 1., 0., 0.], (2, 3, 100)).transpose(0, 2, 1).copy()

    def test_history_only(self):
        x = self.x
        x[0, :-125] += .25
        x[1, :-125] += [1., -1., 0.]
        gap, short, long = s.observe(x)
        np.testing.assert_allclose(gap, [.25/np.sqrt(.4), 0.])
        np.testing.assert_allclose(s.observe(3*x + [7., 5., -4.])[0], gap)
        np.testing.assert_array_equal(short, 0.)
        np.testing.assert_array_equal(long, x.mean(1, keepdims=True))
        with self.assertRaises(ValueError):
            s.observe(np.concatenate((x, x[:, :50]), axis=1))

    def test_shifts_leave_recent_history_alone(self):
        before = self.x.copy()
        for step, (gap, recent, full) in zip(s.STEPS, s.histories(self.x), strict=True):
            np.testing.assert_array_equal(recent, 0.)
            np.testing.assert_allclose(full, .75*step)
            np.testing.assert_allclose(gap, abs(step)/np.sqrt(.4))
        np.testing.assert_array_equal(self.x, before)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            s.observe(self.x*0)
        self.x[1, 1, 1] = np.nan
        with self.assertRaises(ValueError):
            s.observe(self.x)

    def test_ties(self):
        risks = np.ones(len(s.GRID))
        self.assertEqual(s.best(risks), np.inf)
        risks[[1, 50]] = 0
        self.assertEqual(s.best(risks), .5)
        gap = np.array([[.49, .5, .51]])
        take, _ = s.select(gap, .5, np.zeros((1, 3, 2, 2)))
        np.testing.assert_array_equal(take, [[False, True, True]])

    def test_matching_within_id(self):
        # First ID selects ten only at zero, exactly where it is better.
        # Second ID always selects ten, so matching must agree exactly.
        gap = np.ones((2, 21))
        gap[0, 1:] = 0
        estimates = np.empty((2, 21, 2, 3))
        estimates[..., 0] = np.array(s.H) - .25
        estimates[..., 1] = s.H
        estimates[:, 0, :, :2] = estimates[:, 0, :, 1::-1].copy()
        take, estimates[..., 2] = s.select(gap, .5, estimates[..., :2])
        rows = s.losses(take, estimates)
        expected = np.array([[10/11, 1/11, 0., 20/121],
                             [10/11, 1/11, 10/11, 10/11]]) * .25**2
        for i in (0, 1):
            np.testing.assert_allclose(rows[:, i], expected)
        np.testing.assert_array_equal(rows[1, :, 2], rows[1, :, 3])

    def test_paired_resampling(self):
        rows = np.random.default_rng(25).random((7, 2, 4))
        ids = np.random.default_rng([5135, 30784, 90]).integers(7, size=(251, 7))
        error = np.sqrt(rows[ids].mean(1))
        expected = error[..., [0, 1, 3]] - error[..., 2:3]
        np.testing.assert_allclose(s.resample(rows, 251), expected, atol=1e-14, rtol=0)


if __name__ == "__main__":
    unittest.main()
