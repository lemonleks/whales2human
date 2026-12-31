"""Small deterministic fixtures, independent of the reserved simulations."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import longer as study


class TestLonger(unittest.TestCase):
    def test_only_the_long_reference_uses_the_first_thirty_seconds(self):
        rng = np.random.default_rng(16)
        x = np.zeros((2, 500, 3))
        x[:, :375] = [4., -4., 8.]
        short, long = study.references(x)
        np.testing.assert_array_equal(short, np.zeros((2, 1, 3)))
        np.testing.assert_array_equal(long[:, 0], [[3., -3., 6.]] * 2)
        y = rng.normal(size=(2, 50, 3))
        values = study.estimates(y, short, long)
        np.testing.assert_array_equal(values[:, 1], values[:, 2])
        np.testing.assert_array_equal(values[:, 3], study.estimate(y-long))
        with self.assertRaises(ValueError):
            study.estimates(y, short[:1], long)
        with self.assertRaises(ValueError):
            study.references(x[:, 1:])

    def test_retention_and_improvement_are_separate(self):
        gains = study.contrasts(np.square([20., 10., 13., 11.]))
        np.testing.assert_allclose(gains, [10., 7., 9., 2., -2., 0.])
        bounds = np.column_stack((gains, gains))
        yes, no, unclear = "supported", "contradicted", "unresolved"
        self.assertEqual(study.decisions(bounds), (no, unclear, unclear))
        bounds[5] = [.1, .2]
        self.assertEqual(study.decisions(bounds), (no, yes, yes))
        bounds[3] = [-.1, .1]
        self.assertEqual(study.decisions(bounds), (no, yes, unclear))

    def test_one_stream_for_all_methods(self):
        self.assertEqual((study.FIRST, study.SIZE, study.DRAWS), (18496, 4096, 100000))
        rows = np.arange(56.).reshape(7, 2, 4)
        rng = np.random.default_rng([5135, 18496, 90])
        ids = rng.integers(0, 7, (129, 7), dtype=np.int64)
        expected = np.stack([study.contrasts(rows[i].mean(0)) for i in ids])
        np.testing.assert_allclose(study.resample(rows, 129), expected, atol=1e-12, rtol=0)


if __name__ == "__main__":
    unittest.main()
