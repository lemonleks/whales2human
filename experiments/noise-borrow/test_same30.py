"""Old noise fixtures and independent arithmetic for the shared comparison."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import same30 as s


class PanelTests(unittest.TestCase):
    def test_frozen_and_split(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (3019343936, 3438774336))
        self.assertEqual(s.REPEATS, 64)
        s.check(s.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        k = s.frozen()
        s.check(k[[10, 21]], [[.12487, .30387, .14180], [.13512, .28204, .14413]])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"copy.txt"
            raw = s.TABLE.read_bytes().replace(b"\r\n", b"\n")
            path.write_bytes(raw.replace(b"\n", b"\r\n"))
            np.testing.assert_array_equal(k, s.frozen(path))
            path.write_bytes(raw.replace(b"30387", b"30388"))
            with self.assertRaises(ValueError):
                s.frozen(path)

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
        low, high, pool = s.frozen().T
        w = np.vstack((np.tile(pool[:, None], n), np.where(np.arange(n)%2, high[:, None], low[:, None])))
        actual = s.losses(y.reshape(-1, 50, 3), b, a-b, w, m)
        for j, weights in enumerate(w):
            ref = weights[:, None, None]*a+(1-weights[:, None, None])*b
            z = y-ref[:, None]
            p, q = z[:, :, :-1], z[:, :, 1:]
            corr = 2*(p*q).sum((2, 3))/(p*p+q*q).sum((2, 3))
            s.check(actual[:, j], ((corr-.5)**2).mean(axis=1))

    def test_identical_and_distinct(self):
        weights = s.frozen()
        weights[0, :2] = weights[0, 2]
        row = s.block(7, weights, size=8192)
        self.assertTrue((row[2:4] > 0).all())
        self.assertEqual(row[4], row[34])
        self.assertNotEqual(row[5], row[35])
        other = s.block(7, weights, size=8192, batch=401)
        s.check(row, other)

    def test_paired_omissions(self):
        rng = np.random.default_rng(13)
        counts = [6, 11, 5, 14, 8]
        samples = [rng.random((n, 60)) for n in counts]
        rows = np.array([[i, n+2, n-1, 1, *x.sum(0)]
                         for i, (n, x) in enumerate(zip(counts, samples))])
        def gains(groups):
            scores = np.sqrt(np.concatenate(groups).mean(0))
            g = scores[:30]-scores[30:]
            return np.r_[g, g.mean()]
        _, _, point, se, limits, omitted = s.paired(rows)
        expected = np.array([gains(samples[:i]+samples[i+1:]) for i in range(5)])
        s.check(point, gains(samples))
        s.check(omitted, expected)
        s.check(se, expected.std(axis=0)*2)
        s.check(limits[0], point-3.160322968320392*se)
        s.check(limits[1], point+3.160322968320392*se)

    def test_missing_group_and_order(self):
        rows = np.ones((4, 64))
        rows[:, 1] = 5
        rows[1:, 2] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)
        with self.assertRaises(ValueError):
            s.report(rows)

    def test_identical_omissions(self):
        rows = np.tile([0, 2, 1, 1]+[.0002]*30+[.0008]*30, (1280, 1))
        _, _, _, se, limits, _ = s.paired(rows)
        self.assertTrue((se == 0).all())
        self.assertEqual(s.verdict(se[-1], *limits[:, -1]), "unresolved")

    def test_interval_signs(self):
        self.assertEqual(s.verdict(1, 1, 9), "switch")
        self.assertEqual(s.verdict(1, -9, -1), "constant")
        for args in ((1, -1, 0), (1, 0, 1), (0, 1, 1)):
            self.assertEqual(s.verdict(*args), "unresolved")


if __name__ == "__main__":
    unittest.main()
