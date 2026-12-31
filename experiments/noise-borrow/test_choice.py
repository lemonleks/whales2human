"""Small fixtures for the single-gap switch. No test-set draws."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choice as r


class ChoiceTests(unittest.TestCase):
    def test_thresholds_and_both_branches(self):
        g = np.array([.474, .475, .50, np.nextafter(.580, 0), .580, .61])
        c = np.array([.3, .4, .5, -.1, .49, .4])
        keep = r.eligible(g, c)
        np.testing.assert_array_equal(keep, [False, True, False, True, True, True])
        fixed = r.choose(g[keep])
        np.testing.assert_array_equal(fixed, [False, False, True, True])
        zero, old = np.array([.45, .52, .7, .2]), np.array([.9, .3, .48, .55])
        picked = np.where(fixed, old, zero)
        np.testing.assert_array_equal(picked == zero, ~fixed)
        np.testing.assert_array_equal(picked == old, fixed)
        loss = (np.column_stack((zero, old, picked))-.5)**2
        _, _, se, ci = r.primary(np.tile(loss, (200, 1)))
        self.assertEqual(r.verdict(ci, se, np.tile(fixed, 200)), "supported")
        self.assertEqual(r.verdict(-ci[::-1], se, fixed), "contradicted")
        self.assertEqual(r.verdict(ci, se, ~np.zeros_like(fixed)), "unresolved")
        self.assertEqual(r.verdict(np.array([[-1, 1], [1, 2]]), se, fixed), "unresolved")
        with self.assertRaises(ValueError):
            r.choose(np.array([np.nan]))

    def test_reconstruction_and_qualification(self):
        rng = np.random.default_rng(17)
        l, _, chol = r.projection()
        d = chol @ rng.standard_normal((20, 2, 3))
        u = rng.standard_normal((20, 500, 3))
        x = r.restore(d, u)
        a = x[:, :187].mean(1)-x[:, 375:437].mean(1)
        b = x[:, 188:375].mean(1)-x[:, 438:].mean(1)
        r.check(a, d[:, 0]+r.SHIFT)
        r.check(b, d[:, 1]+r.SHIFT)
        r.check(r.cosine(d), (a*b).sum(1)/np.sqrt((a*a).sum(1)*(b*b).sum(1)))
        base = r.ar1(u, .5)
        shifted = r.restore(l @ base, u)
        r.check(shifted[:, 375:], base[:, 375:])
        r.check(shifted[:, :375], base[:, :375]+r.SHIFT)
        with self.assertRaises(ValueError):
            r.cosine(-np.broadcast_to(r.SHIFT, (1, 2, 3)))

    def test_streams_and_direct_references(self):
        n = 8192
        count, rows = r.block(7, n, n)
        other, small = r.block(7, n, 401)
        self.assertEqual(count, other)
        r.check(rows, small)
        chol = r.projection()[2]
        d = chol @ np.random.default_rng([5135, 7, 25]).standard_normal((n, 2, 3))
        idx = np.flatnonzero(r.cosine(d) < .5)
        u = np.random.default_rng([5290, 7, 25]).standard_normal((len(idx), 500, 3))
        x = r.restore(d[idx], u)
        a, b = x[:, :375].mean(1), x[:, 375:].mean(1)
        scale = np.sqrt((.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        gap = np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale
        keep = gap >= .475
        r.check(rows[:, 0], 7+idx[keep])
        r.check(rows[:, 1], gap[keep])
        r.check(rows[:, 2], r.cosine(d)[idx[keep]])
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((len(rows), 50, 3))
        y = r.ar1(noise, .5, x[keep, -1])
        self.assertEqual(set(rows[:, 3]), {0., .24691})
        for j, w in enumerate([0., .24691, rows[:, 3, None]]):
            ref = w*a[keep]+(1-w)*b[keep]
            r.check(rows[:, 4+j], r.estimate(y-ref[:, None]))

    def test_paired_covariance(self):
        loss = np.random.default_rng(5).random((101, 3))
        rmse, point, se, limits = r.primary(loss)
        r.check(point, rmse[:2]-rmse[2])
        derivative = np.array([[1., 0., -1.], [0., 1., -1.]])/(2*rmse)
        cov = derivative @ np.cov(loss.T) @ derivative.T
        r.check(se, np.sqrt(cov.diagonal()/101))
        r.check(limits[1]-point, 2.241402727604947*se)
        with self.assertRaises(ValueError):
            r.primary(loss[:, :2])

    def test_unequal_block_sizes(self):
        sizes = np.array([8, 13, 4, 1])
        loss = np.random.default_rng(11).random((26, 3))
        parts = np.split(loss, sizes.cumsum()[:-1])
        omitted, boot = r.sensitivity(loss, sizes, draws=280, first=7)

        def direct(idx):
            a, b, c = np.sqrt(np.concatenate([parts[i] for i in idx]).mean(0))
            return [a-c, b-c]

        idx = np.random.default_rng([5135, 7, 90]).integers(4, size=(280, 4), dtype=np.int64)
        r.check(boot, [direct(j) for j in idx])
        r.check(omitted, [direct(np.delete(np.arange(4), j)) for j in range(4)])


if __name__ == "__main__":
    unittest.main()
