"""Small deterministic checks for the shuffled-angle comparison."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shuffle as r


class TestShuffle(unittest.TestCase):
    def setUp(self):
        self.group = np.array([0, 0, 0, 1, 1, 4])
        self.keep = np.array([True, False, True, False, False, True])
        self.loss = np.array([[1., 5.], [2., 3.], [4., 1.], [6., 2.], [3., 4.], [4., 3.]])

    def test_draws_and_batching(self):
        slots = [0., 0.]+[s for k in range(1, 11) for s in (k/20, -k/20)]
        np.testing.assert_array_equal(r.SLOTS, slots)
        whole = r.simulate(10, 100, 100)
        self.assertGreater(len(whole[0]), 1)
        for x, y in zip(whole, r.simulate(10, 100, 13)):
            np.testing.assert_array_equal(x, y)

    def test_edges(self):
        gap = np.array([.475, .4775, .48])
        b, keep = r.decisions(gap, np.array([.5, np.nextafter(.5, 0.), 1.]))
        np.testing.assert_array_equal(keep, [True, False, True])
        np.testing.assert_array_equal(b, [0, 0, 1])
        np.testing.assert_array_equal(r.bins(gap, 400), [0, 1, 2])
        with self.assertRaises(ValueError):
            r.bins(np.array([np.nextafter(.475, 0.), .5]))
        with self.assertRaises(ValueError):
            r.bins(gap[:1])

    def test_angle(self):
        x = np.zeros((4, 500, 3))
        x[:, :187, 0] = 1.
        x[0, 188:375, 0] = 1.
        x[1, 438:, 0] = 1.
        x[2, 188:375, 1] = 1.
        x[:, [187, 437]] = 99.
        np.testing.assert_array_equal(r.cosine(x), [1., -1., 0., 0.])

    def test_mean_over_all_permutations(self):
        _, _, p, observed, expected = r.compare(self.group, self.keep, self.loss)
        np.testing.assert_allclose(p, [2/3, 0., 0., 0., 1.])
        np.testing.assert_array_equal(observed, [5., 2., 1., 6., 3., 3.])
        results = []
        for perm in permutations(self.keep[:3]):
            mask = self.keep.copy()
            mask[:3] = perm
            results.append(np.where(mask, self.loss[:, 1], self.loss[:, 0]))
        np.testing.assert_allclose(expected, np.mean(results, axis=0))
        samples = r.permutations(self.group, self.keep, self.loss, 20)
        self.assertTrue(np.isin(samples, np.mean(results, axis=1)).all())

    def gain(self, ids):
        obs, exp = r.compare(self.group[ids], self.keep[ids], self.loss[ids])[-2:]
        return np.sqrt(exp.mean())-np.sqrt(obs.mean())

    def test_omissions_and_resampling(self):
        expected = [self.gain(np.arange(6) != i) for i in range(6)]
        np.testing.assert_allclose(r.omit(self.group, self.keep, self.loss), expected,
                                   rtol=0, atol=1e-14)
        ids = np.random.default_rng([5135, 493632, 90]).integers(6, size=(31, 6))
        draws = r.bootstrap(self.group, self.keep, self.loss, len(ids))
        np.testing.assert_allclose(draws, [self.gain(row) for row in ids], rtol=0, atol=1e-14)

    def test_no_mixed_bins(self):
        group = np.arange(6)
        obs, exp = r.compare(group, self.keep, self.loss)[-2:]
        np.testing.assert_array_equal(obs, exp)
        np.testing.assert_allclose(r.omit(group, self.keep, self.loss), 0., atol=1e-14)
        np.testing.assert_allclose(r.permutations(group, self.keep, self.loss, 3), obs.mean())


if __name__ == "__main__":
    unittest.main()
