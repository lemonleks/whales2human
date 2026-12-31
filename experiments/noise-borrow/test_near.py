"""Small fixtures for near.py. No study streams."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import near as r


class NearTests(unittest.TestCase):
    def test_restored_history_and_both_shifts(self):
        rng = np.random.default_rng(12)
        l, p, chol = r.projection()
        d = chol @ rng.standard_normal((6, 2, 3))
        u = rng.standard_normal((6, 500, 3))
        x = r.restore(d, u)
        r.check(l @ x, d)
        original = r.ar1(u, .5)
        r.check(r.restore(l @ original, u), original)
        gap, state = r.summarize(x)
        for j, m in enumerate((.45, .50)):
            shifted = x.copy()
            shifted[:, :375, 0] += np.sqrt(3)*m
            a, b = shifted[:, :375].mean(axis=1), shifted[:, 375:].mean(axis=1)
            scale = np.sqrt((.75*shifted[:, :375].var(axis=1)
                             + .25*shifted[:, 375:].var(axis=1)).mean(axis=1))
            r.check(gap[:, j], np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale)
            means = [shifted[:, sl].mean(axis=1) for sl in
                     (slice(187), slice(188, 375), slice(375, 437), slice(438, None))]
            v, w = means[0]-means[2], means[1]-means[3]
            unit = [z/np.linalg.norm(z, axis=1, keepdims=True) for z in (v, w)]
            r.check(r.angles(d)[:, j], (unit[0]*unit[1]).sum(axis=1))
        r.check(state[:, 0], b)
        r.check(state[:, 1], .24691*a+.75309*b)
        r.check(state[:, 2], x[:, -1])
        with self.assertRaises(ValueError):
            r.angles(-np.broadcast_to(r.SHIFT[0], (1, 2, 3)))
        with self.assertRaises(ValueError):
            r.summarize(np.zeros_like(x))

    def test_batching_and_empty_screen(self):
        counts, rows = r.block(7, 8192, 8192)
        partial, pieces = r.block(7, 8192, 379)
        self.assertGreater(len(rows[0]), 2)
        np.testing.assert_array_equal(counts, partial)
        for a, b in zip(rows, pieces):
            r.check(a, b)
        self.assertEqual(r.restore(np.empty((0, 2, 3)), np.empty((0, 500, 3))).size, 0)

    def test_global_mutual_nearest(self):
        # Duplicates on the left, an equidistant probe, and both sides of the limit.
        ids = np.arange(12)*11+3
        g = np.array([.625, .625, .75, .5, .875, .875+r.LIMIT, .475,
                      .475, .9375, .9375+1.01*r.LIMIT, .75, .5625])
        e = np.array([0, 1, 2, 4, 6, 8, 10, 11])
        c = np.setdiff1d(np.arange(len(g)), e)
        gap = np.column_stack((np.full_like(g, .475), g))
        gap[e, 0] = np.nextafter(.475, 0)
        best = {}
        for probes, pool in ((e, c), (c, e)):
            for i in probes:
                best[i] = min(pool, key=lambda j: (abs(g[i]-g[j]), ids[j]))
            np.testing.assert_array_equal(r.closest(probes, pool, g, ids), [best[i] for i in probes])
        mutual = [(i, best[i]) for i in e if best[best[i]] == i]
        pairs, sizes = r.match(ids, gap)
        self.assertEqual(sizes, (len(e), len(c), len(mutual)))
        np.testing.assert_array_equal(pairs, [(i, j) for i, j in mutual if abs(g[i]-g[j]) <= 1e-7])
        self.assertEqual(r.closest(np.array([11]), np.array([3, 1, 0]), g, ids)[0], 0)
        with self.assertRaises(ValueError):
            r.match(ids[:2], gap[:2])

    def test_continuation_and_records(self):
        state = np.random.default_rng(19).normal(size=(5, 2, 3, 3))
        est = r.outcomes(state, first=7, batch=2)
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((5, 2, 50, 3))
        y = np.empty_like(noise)
        last = state[:, :, 2]
        for t in range(50):
            last = .5*last + np.sqrt(.75)*noise[:, :, t]
            y[:, :, t] = last
        for j in range(2):
            z = (y-state[:, :, j, None]).reshape(10, 50, 3)
            r.check(est[:, :, j], r.estimate(z).reshape(5, 2))
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"pairs.txt"
            ids = np.arange(10).reshape(5, 2)
            r.records(path, ids, est+1, est-1, est)
            self.assertNotIn(b"\r", path.read_bytes())
            self.assertTrue(path.read_bytes().endswith(b"\n"))
            a = np.loadtxt(path, skiprows=1).reshape(5, 2, 7)
            r.check(a[:, :, 0], ids)
            r.check(a[:, :, 5:], est)

    def test_resample_pairs_and_omit(self):
        loss = np.random.default_rng(4).random((11, 2, 2))
        point, draws, out = r.analyze(loss, draws=19, first=7)

        def score(x):
            zero, fixed = np.sqrt(x.mean(axis=0)).T
            a, b = fixed-zero
            return [a, b, a-b]

        idx = np.random.default_rng([5135, 7, 90]).integers(11, size=(19, 11), dtype=np.int64)
        r.check(point, score(loss))
        r.check(draws, [score(loss[i]) for i in idx])
        r.check(out, [score(np.delete(loss, i, axis=0)) for i in range(11)])


if __name__ == "__main__":
    unittest.main()
