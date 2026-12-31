"""Development and old-ID fixtures only."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import two as r
import twofit
from choice import SHIFT
import tune
from near import check


class TwoTests(unittest.TestCase):
    def test_grid_against_direct_centering(self):
        rng = np.random.default_rng(7)
        y = rng.standard_normal((91, 50, 3))
        a, b = rng.standard_normal((2, 91, 1, 3))
        coef = tune.coefficients(y, b, a-b)
        sse = []
        for k in range(101):
            w = k/100
            direct = r.estimate(y-(w*a+(1-w)*b))
            check(tune.predict(coef, w), direct)
            sse.append(((direct-.5)**2).sum())
        check(tune.grid(coef, units=100), sse)
        for w in (.06191, .07806, .21013):
            check(tune.predict(coef, w), r.estimate(y-b-w*(a-b)))
        self.assertEqual(int(tune.grid(np.array([[4.], [-2.], [2.], [2.]]), 10).argmin()), 0)

    def test_switch_and_verdict(self):
        g = np.array([.474, .475, .5, np.nextafter(.58, 0), .58, .62])
        keep = r.eligible(g, np.array([0., .49, .5, .1, .2, .4]))
        np.testing.assert_array_equal(keep, [False, True, False, True, True, True])
        w = r.weights(g[keep])
        np.testing.assert_array_equal(w, [.06191, .06191, .21013, .21013])
        self.assertEqual(r.verdict([1., 2.], .1, w == r.HIGH), "adaptive")
        self.assertEqual(r.verdict([-2., -1.], .1, w == r.HIGH), "constant")
        self.assertEqual(r.verdict([0., 1.], .1, w == r.HIGH), "unresolved")
        self.assertEqual(r.verdict([1., 2.], .1, w < 0), "unresolved")
        with self.assertRaises(ValueError):
            r.cosine(-np.broadcast_to(SHIFT, (1, 2, 3)))

    def test_equal_and_unequal_losses(self):
        # Choose a displacement giving equal endpoint energy for the two weights.
        rng = np.random.default_rng(12)
        y = rng.standard_normal((2, 50, 3))
        b = np.zeros((2, 1, 3))
        delta = (y[:, :-1]+y[:, 1:]).mean(axis=1, keepdims=True)/(r.LOW+r.POOLED)
        delta[1] *= .5
        vals = r.measure(y, b, delta, np.full(2, r.LOW))
        check(vals[0, 0], vals[0, 1])
        self.assertGreater(abs(vals[1, 0]-vals[1, 1]), 1e-8)

    def test_streams_and_direct_references(self):
        n = 8192
        count, rows = r.block(7, n, n)
        other, small = r.block(7, n, 401)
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
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((len(rows), 50, 3))
        y = r.ar1(noise, .5, x[keep, -1])
        self.assertEqual(set(rows[:, 3]), {.06191, .21013})
        for j, w in enumerate([rows[:, 3, None], .07806, .06191, .21013]):
            ref = w*a[keep]+(1-w)*b[keep]
            check(rows[:, 4+j], r.estimate(y-ref[:, None]))

    def test_fit_uses_sums_and_lower_tie(self):
        # With 20 low and 2 high histories equal averaging of group MSEs picks 2.
        sse = np.array([[1., 1., 1.5], [.2, .2, .1]])
        np.testing.assert_array_equal(twofit.select(sse), [0, 2, 0])
        self.assertEqual((sse[0]/20+sse[1]/2).argmin(), 2)

    def test_shuffle_control(self):
        both = np.array([[.1, .4], [.3, .9], [.6, .3]])
        errors = []
        for i in range(3):
            assigned = both[:, 0].copy()
            assigned[i] = both[i, 1]
            errors.append(((assigned-.5)**2).mean())
        check(r.shuffled_rmse(both, 1/3), np.sqrt(np.mean(errors)))

    def test_paired_covariance(self):
        loss = np.random.default_rng(5).random((101, 2))
        point, se, limits = r.primary(loss)
        rmse = np.sqrt(loss.mean(axis=0))
        check(point, rmse[1]-rmse[0])
        derivative = np.array([-1., 1.])/(2*rmse)
        check(se, np.sqrt(derivative @ np.cov(loss.T) @ derivative/101))
        check(limits[1]-point, 1.959963984540054*se)
        with self.assertRaises(ValueError):
            r.primary(loss[:, :1])

    def test_unequal_block_sizes(self):
        sizes = np.array([8, 13, 4, 1])
        loss = np.random.default_rng(11).random((26, 2))
        parts = np.split(loss, sizes.cumsum()[:-1])
        omitted, boot = r.sensitivity(loss, sizes, draws=280, first=7)

        def direct(idx):
            a, b = np.sqrt(np.concatenate([parts[i] for i in idx]).mean(0))
            return b-a

        idx = np.random.default_rng([5135, 7, 90]).integers(4, size=(280, 4), dtype=np.int64)
        check(boot, [direct(j) for j in idx])
        check(omitted, [direct(np.delete(np.arange(4), j)) for j in range(4)])


if __name__ == "__main__":
    unittest.main()
