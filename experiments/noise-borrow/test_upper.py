"""Development and old-ID fixtures only."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upper as r
from near import check


class UpperTests(unittest.TestCase):
    def test_cuts(self):
        gap = np.array([.47499, .475, .57999, .580, .581])
        check(r.eligible(gap, np.array([0., .49, .5, .49, .51])), [0, 1, 0, 1, 0])
        check(r.choose(gap), [0, 0, 0, 1, 1])

    def test_restarts_and_history_means(self):
        rng = np.random.default_rng(21)
        u = rng.normal(size=(3, 64, 50, 3))
        last, a, b = rng.normal(size=(3, 3, 3))
        high = np.array([True, False, True])
        args = last, b[:, None], (a-b)[:, None], high
        got = r.losses(u, *args)
        y = np.empty_like(u)
        prev = last[:, None]
        for t in range(50):
            y[:, :, t] = prev = .5*prev + np.sqrt(.75)*u[:, :, t]
        for j, w in enumerate([[.07806]*3, [.21013, .06191, .21013],
                               [.21013, .07806, .21013]]):
            weight = np.array(w)[:, None]
            ref = weight*a+(1-weight)*b
            z = y-ref[:, None, None]
            energy = (z[:, :, :-1]**2+z[:, :, 1:]**2).sum(axis=(2, 3))
            err = .5-(np.diff(z, axis=2)**2).sum(axis=(2, 3))/energy
            check(got[:, j], (err**2).mean(axis=1))
        with self.assertRaises(ValueError):
            r.losses(u[:, :-1], *args)

    def test_streams_and_direct_references(self):
        n = 8192
        count, rows = r.block(7, n, n)
        other, small = r.block(7, n, 401, 7)
        self.assertEqual(count, other)
        check(rows, small)
        chol = r.projection()[2]
        d = chol @ np.random.default_rng([5135, 7, 25]).standard_normal((n, 2, 3))
        idx = np.flatnonzero(r.cosine(d) < .5)
        u = np.random.default_rng([5290, 7, 25]).standard_normal((len(idx), 500, 3))
        x = r.restore(d[idx], u)
        a, b = x[:, :375].mean(1), x[:, 375:].mean(1)
        scale = np.sqrt((.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        gap = np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale
        keep = gap >= .475
        check(rows[:, 0], 7+idx[keep])
        check(rows[:, 1], gap[keep])
        check(rows[:, 2], r.cosine(d)[idx[keep]])
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((len(rows), 64, 50, 3))
        high = gap[keep] >= .580
        self.assertEqual(set(high), {False, True})
        check(rows[:, 3:], r.losses(noise, x[keep, -1], b[keep, None], (a-b)[keep, None], high))

    def test_paired_covariance(self):
        loss = np.random.default_rng(5).random((101, 3))
        root, point, se, limits = r.primary(loss)
        a, b, c = np.sqrt(loss.mean(axis=0))
        check(root, [a, b, c])
        check(point, [a-b, a-c, a-c-.9*(a-b)])
        for j, contrast in enumerate([[1, -1, 0], [1, 0, -1], [.1, .9, -1]]):
            derivative = np.array(contrast)/(2*root)
            check(se[j], np.sqrt(derivative @ np.cov(loss.T) @ derivative/101))
        check(limits[1]-point, 1.959963984540054*se)
        check(point-limits[0], 1.959963984540054*se)
        with self.assertRaises(ValueError):
            r.primary(loss[:, :2])

    def test_both_lower_bounds_required(self):
        groups = np.array([True, False])
        se = np.ones(3)
        positive = np.array([[1, 1, 1], [2, 2, 2]])
        self.assertEqual(r.verdict(positive, se, groups), "retained")
        self.assertEqual(r.verdict(positive, se, np.ones(2, bool)), "unresolved")
        self.assertEqual(r.verdict(positive, np.array([1., 1., 0.]), groups), "unresolved")
        for lower, upper, expected in [(0, 1, "unresolved"), (-1, 0, "unresolved"),
                                       (-2, -1, "below_target")]:
            limits = positive.copy()
            limits[:, 2] = lower, upper
            self.assertEqual(r.verdict(limits, se, groups), expected)
            limits[0, 0] = 0
            self.assertEqual(r.verdict(limits, se, groups), "unresolved")

    def test_unequal_block_sizes(self):
        sizes = np.array([8, 13, 4, 1])
        loss = np.random.default_rng(11).random((26, 3))
        parts = np.split(loss, sizes.cumsum()[:-1])
        omitted, boot = r.sensitivity(loss, sizes, draws=280, first=7)

        def direct(idx):
            a, b, c = np.sqrt(np.concatenate([parts[i] for i in idx]).mean(0))
            return a-b, a-c, a-c-.9*(a-b)

        idx = np.random.default_rng([5135, 7, 90]).integers(4, size=(280, 4), dtype=np.int64)
        check(boot, [direct(j) for j in idx])
        check(omitted, [direct(np.delete(np.arange(4), j)) for j in range(4)])


if __name__ == "__main__":
    unittest.main()
