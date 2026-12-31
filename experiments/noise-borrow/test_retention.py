"""Small fixtures only. No records from the new study."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retention as r


class TestRetention(unittest.TestCase):
    def test_means_are_per_axis(self):
        rng = np.random.default_rng(18)
        x = rng.normal(size=(4, 125, 3))
        y = rng.normal(size=(4, 50, 3))
        before = r.centered(x, y)
        step = np.array([1., -2., 3.])
        after = r.centered(x + step, y + step)
        np.testing.assert_allclose(before[:, [0, 2]], after[:, [0, 2]], atol=1e-12)
        self.assertTrue(np.all(abs(after[:, 1] - before[:, 1]) > .1))
        np.testing.assert_allclose(r.centered(x - x.mean(1, keepdims=True), y)[:, 2],
                                   before[:, 1], atol=1e-12)
        with self.assertRaises(ValueError):
            r.centered(x[:1], y)

    def test_help_can_miss_target(self):
        mse = np.square([[20., 10., 12.], [30., 10., 11.]])
        np.testing.assert_allclose(r.contrasts(mse), [[10., 8., -1.], [20., 19., 1.]])
        bounds = np.array([[1., 2.], [1., 2.], [-2., -.1]])
        self.assertEqual(r.verdict(bounds), "contradicted")
        bounds[2] = [0., .5]
        self.assertEqual(r.verdict(bounds), "unresolved")
        bounds[2] = [.1, .5]
        self.assertEqual(r.verdict(bounds), "supported")

    def test_pairing_across_batches(self):
        self.assertEqual((r.FIRST, r.SIZE, r.DRAWS, r.H), (14400, 4096, 100000, (.3, .5)))
        rows = np.arange(42.).reshape(7, 2, 3)
        rng = np.random.default_rng([5135, 14400, 90])
        ids = rng.integers(0, 7, (251, 7), dtype=np.int64)
        direct = r.contrasts(rows[ids].mean(axis=1))
        np.testing.assert_allclose(r.resample(rows, 251), direct, atol=1e-12, rtol=0)


if __name__ == "__main__":
    unittest.main()
