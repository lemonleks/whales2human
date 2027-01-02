"""Old noise fixtures and independent arithmetic for the shared comparison."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retain29 as s
from near import check


class PanelTests(unittest.TestCase):
    def test_means_and_sample(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (5955356736, 6374787136))
        self.assertEqual((s.BLOCKS, s.BLOCK, s.REPEATS), (1280, 327680, 64))
        check(s.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        k = np.loadtxt(s.TABLE, skiprows=1, dtype=np.int64)[:, 4:]
        expected = [np.delete(k, i, axis=0).sum(0)/2900000 for i in range(30)]
        np.testing.assert_array_equal(s.other_means(), expected)
        np.testing.assert_array_equal(s.other_means()[10], np.array([408641, 649748, 428380])/2900000)

    def test_boundaries(self):
        g = np.array([.475, .475, .474999, .580])
        c = np.array([.5, .499, .2, -.1])
        np.testing.assert_array_equal(s.eligible(g, c), [False, True, False, True])
        np.testing.assert_array_equal(s.choose(g), [False, False, False, True])

    def test_direct_scores(self):
        rng = np.random.default_rng(7)
        n, m = 9, 3
        y = rng.normal(size=(n, m, 50, 3))
        a, b = rng.normal(size=(2, n, 1, 3))
        low, high, pool = s.other_means().T
        w = np.vstack((np.tile(pool[:, None], n), np.where(np.arange(n)%2, high[:, None], low[:, None])))
        actual = s.losses(y.reshape(-1, 50, 3), b, a-b, w, m)
        for j, weights in enumerate(w):
            ref = weights[:, None, None]*a+(1-weights[:, None, None])*b
            z = y-ref[:, None]
            p, q = z[:, :, :-1], z[:, :, 1:]
            corr = 2*(p*q).sum((2, 3))/(p*p+q*q).sum((2, 3))
            check(actual[:, j], ((corr-.5)**2).mean(axis=1))

    def test_identical_and_distinct(self):
        weights = s.other_means()
        weights[0, 0] = weights[0, 2]  # B and H differ only below the cutoff.
        weights[1, 1] = weights[1, 2]  # H and P differ only at or above it.
        row = s.block(7, weights, size=8192)
        self.assertTrue((row[2:4] > 0).all())
        p, h, b = np.split(row[4:], 3)
        self.assertEqual(b[0], h[0])
        self.assertNotEqual(h[0], p[0])
        self.assertEqual(h[1], p[1])
        self.assertNotEqual(h[1], b[1])
        other = s.block(7, weights, size=8192, batch=401)
        check(row, other)

    def test_paired_omissions(self):
        rng = np.random.default_rng(13)
        counts = [6, 11, 5, 14, 8]
        samples = [rng.random((n, 90)) for n in counts]
        rows = np.array([[i, n+2, n-1, 1, *x.sum(0)]
                         for i, (n, x) in enumerate(zip(counts, samples))])
        def gains(groups):
            scores = np.sqrt(np.concatenate(groups).mean(0))
            p, h, b = scores.reshape(3, 30)
            diffs = np.array([p-b, p-h, h-b, .1*p-h+.9*b]).T
            return np.vstack((diffs, diffs.mean(0)))
        _, point, se, limits, omitted = s.paired(rows)
        expected = np.array([gains(samples[:i]+samples[i+1:]) for i in range(5)])
        check(point, gains(samples))
        check(omitted, expected)
        check(se, expected.std(axis=0)*2)
        check(limits[0], point-3.5473335535785795*se)
        check(limits[1], point+3.5473335535785795*se)

    def test_missing_group_and_order(self):
        rows = np.ones((4, 94))
        rows[:, 1] = 5
        rows[1:, 2] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)
        with self.assertRaises(ValueError):
            s.report(rows)

    def test_identical_omissions(self):
        rows = np.tile([0, 2, 1, 1]+[.0002]*30+[.0008]*60, (1280, 1))
        _, _, se, limits, _ = s.paired(rows)
        self.assertTrue((se == 0).all())
        self.assertEqual(s.direction(se[-1, 0], *limits[:, -1, 0]), "unresolved")

    def test_interval_signs(self):
        self.assertEqual(s.direction(1, 1, 9), "positive")
        self.assertEqual(s.direction(1, -9, -1), "negative")
        for args in ((1, -1, 0), (1, 0, 1), (0, 1, 1)):
            self.assertEqual(s.direction(*args), "unresolved")

    def test_margin_requires_full_gain(self):
        p, n, u = "positive", "negative", "unresolved"
        self.assertEqual(s.decision(p, p), "supported")
        self.assertEqual(s.decision(p, n), "failed")
        for signs in ((p, u), (u, p), (u, n), (n, n), (n, p)):
            self.assertEqual(s.decision(*signs), u)


if __name__ == "__main__":
    unittest.main()
