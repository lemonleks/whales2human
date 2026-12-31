"""Development and old-ID fixtures only."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tuned as r
import tune
from near import check


class TunedTests(unittest.TestCase):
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
        for w in (.07806, .24691):
            check(tune.predict(coef, w), r.estimate(y-b-w*(a-b)))
        self.assertEqual(int(tune.grid(np.array([[4.], [-2.], [2.], [2.]]), 10).argmin()), 0)

    def test_switch_and_verdict(self):
        g = np.array([.474, .475, .5, np.nextafter(.58, 0), .58, .62])
        keep = r.eligible(g, np.array([0., .49, .5, .1, .2, .4]))
        np.testing.assert_array_equal(keep, [False, True, False, True, True, True])
        w = r.weights(g[keep])
        np.testing.assert_array_equal(w, [0., 0., .24691, .24691])
        self.assertEqual(r.verdict([1., 2.], .1, w > 0), "switch")
        self.assertEqual(r.verdict([-2., -1.], .1, w > 0), "constant")
        self.assertEqual(r.verdict([0., 1.], .1, w > 0), "unresolved")
        self.assertEqual(r.verdict([1., 2.], .1, w < 0), "unresolved")
        with self.assertRaises(ValueError):
            r.cosine(-np.broadcast_to(r.SHIFT, (1, 2, 3)))

    def test_equal_and_unequal_losses(self):
        # Centering by zero or twice the signal mean gives symmetric endpoint energy.
        rng = np.random.default_rng(12)
        y = rng.standard_normal((2, 50, 3))
        b = np.zeros((2, 1, 3))
        delta = (y[:, :-1]+y[:, 1:]).mean(axis=1, keepdims=True)/r.TUNED
        delta[1] *= .5
        vals = r.measure(y, b, delta, np.zeros(2))
        check(vals[0, 2], vals[0, 3])
        self.assertGreater(abs(vals[1, 2]-vals[1, 3]), 1e-8)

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
        x[:, :375] += r.SHIFT
        a, b = x[:, :375].mean(1), x[:, 375:].mean(1)
        scale = np.sqrt((.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        gap = np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale
        keep = gap >= .475
        check(rows[:, 0], 7+idx[keep])
        check(rows[:, 1], gap[keep])
        check(rows[:, 2], r.cosine(d)[idx[keep]])
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((len(rows), 50, 3))
        y = r.ar1(noise, .5, x[keep, -1])
        self.assertEqual(set(rows[:, 3]), {0., .24691})
        for j, w in enumerate([0., .24691, rows[:, 3, None], .07806]):
            ref = w*a[keep]+(1-w)*b[keep]
            check(rows[:, 4+j], r.estimate(y-ref[:, None]))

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
