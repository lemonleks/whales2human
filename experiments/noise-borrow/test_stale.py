"""Fixtures only, without the reserved records."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stale as st


class TestStale(unittest.TestCase):
    def test_only_first_375_change(self):
        rng = np.random.default_rng(52)
        x = rng.normal(size=(3, 500, 3))
        y = rng.normal(size=(3, 50, 3))
        original = x.tobytes(), y.tobytes()
        values = st.estimates(y, *st.references(x))
        self.assertEqual(values.shape, (3, 24))
        for j, s in enumerate(st.STEPS):
            shifted = x.copy()
            shifted[:, :375] += s
            np.testing.assert_allclose(values[:, j+3], st.estimate(y-shifted.mean(1, keepdims=True)),
                                       rtol=0, atol=1e-12)
            np.testing.assert_array_equal(values[:, 2], st.estimate(y-shifted[:, 375:].mean(1, keepdims=True)))
        self.assertEqual(original, (x.tobytes(), y.tobytes()))
        with self.assertRaises(ValueError):
            st.references(x[:, 1:])

    def test_sign_pair_is_one_observation(self):
        values = np.zeros((2, 24))
        values[:, 2:6] = [4., 3., 1., -7.]
        loss = st.losses(values, 0.)
        self.assertEqual(loss.shape, (2, 12))
        np.testing.assert_array_equal(loss[0, :3], [16., 9., 25.])
        result = st.contrasts(loss.mean(0))
        np.testing.assert_array_equal(result[[0, 1, 11]], [1., -1., 2.])
        self.assertEqual(st.sign(0., 1.), "unresolved")
        self.assertEqual(st.sign(-1., 0.), "unresolved")

    def test_bootstrap_keeps_pairs_across_batches(self):
        self.assertEqual((st.FIRST, st.SIZE, st.DRAWS), (22592, 4096, 100000))
        rows = np.arange(7*2*12.).reshape(7, 2, 12)
        rng = np.random.default_rng([5135, 22592, 90])
        ids = rng.integers(0, 7, (251, 7), dtype=np.int64)
        expected = st.contrasts(rows[ids].mean(1))
        np.testing.assert_allclose(st.resample(rows, 251), expected, atol=1e-12, rtol=0)


if __name__ == "__main__":
    unittest.main()
