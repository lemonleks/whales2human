"""Old noise fixtures and independent arithmetic for the shared comparison."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import four29 as s


class PanelTests(unittest.TestCase):
    def test_frozen_and_split(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (5116495936, 5535926336))
        self.assertEqual(s.REPEATS, 64)
        s.check(s.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        k = s.frozen()
        self.assertEqual(list(s.RUN), list(range(1, 31)))
        s.check(k[[0, -1]], [[14222, 30319], [14186, 20539]])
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

    def test_exclusion_and_upper_ties(self):
        k = s.frozen()
        groups = s.choose(np.array([.5, .58]))
        own, other = np.split(s.select(k, groups), 2)
        expected = [np.delete(k, i, axis=0).sum(axis=0)/2900000 for i in range(30)]
        np.testing.assert_array_equal(other, expected)
        np.testing.assert_array_equal(own, k/100000)
        s.check(other.mean(0), [421128/3000000, 680135/3000000])
        for i in range(30):
            changed = k.copy()
            changed[i] += 1
            after = np.split(s.select(changed, groups), 2)[1]
            np.testing.assert_array_equal(after[i], other[i])
            self.assertEqual(np.count_nonzero(after != other), 58)
        with self.assertRaises(ValueError):
            s.select(k[1:], groups)

    def test_large_ids(self):
        starts = s.FIRST+s.BLOCK*np.arange(s.BLOCKS, dtype=np.int64)
        self.assertGreater(starts[0], 2**32)
        self.assertEqual(starts[-1]+s.BLOCK, 5535926336)
        self.assertTrue((np.diff(starts) == 327680).all())

    def test_direct_scores(self):
        rng = np.random.default_rng(7)
        n, m = 9, 3
        y = rng.normal(size=(n, m, 50, 3))
        a, b = rng.normal(size=(2, n, 1, 3))
        w = s.select(s.frozen(), np.arange(n)%2 == 1)
        actual = s.losses(y.reshape(-1, 50, 3), b, a-b, w, m)
        for j, weights in enumerate(w):
            ref = weights[:, None, None]*a+(1-weights[:, None, None])*b
            z = y-ref[:, None]
            p, q = z[:, :, :-1], z[:, :, 1:]
            corr = 2*(p*q).sum((2, 3))/(p*p+q*q).sum((2, 3))
            s.check(actual[:, j], ((corr-.5)**2).mean(axis=1))

    def test_identical_and_distinct(self):
        weights = s.frozen()
        weights[:, 1] = weights[0, 1]
        row = s.block(7, weights, size=8192)
        self.assertTrue((row[2:4] > 0).all())
        f, low, u, b = np.split(row[4:], 4)
        np.testing.assert_array_equal(f, u)
        np.testing.assert_array_equal(low, b)
        self.assertTrue((low != f).all())
        other = s.block(7, weights, size=8192, batch=401)
        s.check(row, other)

    def test_paired_omissions(self):
        rng = np.random.default_rng(13)
        counts = [6, 11, 5, 14, 8]
        samples = []
        for n in counts:
            own, both = rng.random((2, n, 30))
            low, high = both.copy(), own.copy()
            low[-1], high[-1] = own[-1], both[-1]
            samples.append(np.hstack((own, low, high, both)))
        rows = np.array([[i, n+2, n-1, 1, *x.sum(0)]
                         for i, (n, x) in enumerate(zip(counts, samples))])
        def gains(groups):
            scores = np.sqrt(np.concatenate(groups).mean(0))
            f, low, u, b = scores.reshape(4, 30)
            diffs = np.array([f-low, f-u, f-b, low-b, u-b, low-u]).T
            return np.vstack((diffs, diffs.mean(0)))
        _, point, se, limits, omitted = s.paired(rows)
        expected = np.array([gains(samples[:i]+samples[i+1:]) for i in range(5)])
        s.check(point, gains(samples))
        avg = np.concatenate(samples).mean(0).reshape(4, 30).mean(axis=1)
        s.check(s.contributions(rows), avg[0]-avg[1:])
        rows[0, 4] += .01
        with self.assertRaises(ArithmeticError):
            s.paired(rows)
        s.check(omitted, expected)
        s.check(se, expected.std(axis=0)*2)
        s.check(limits[0], point-3.6538254144667777*se)
        s.check(limits[1], point+3.6538254144667777*se)

    def test_missing_group_and_order(self):
        rows = np.ones((4, 124))
        rows[:, 1] = 5
        rows[1:, 2] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)
        with self.assertRaises(ValueError):
            s.report(rows)

    def test_identical_omissions(self):
        rows = np.tile([0, 2, 1, 1]+[.0002]*30+[.0003]*30+[.0004]*30+[.0005]*30, (1280, 1))
        _, _, se, limits, _ = s.paired(rows)
        self.assertTrue((se == 0).all())
        self.assertEqual(s.direction(se[-1, 0], *limits[:, -1, 0]), "unresolved")

    def test_interval_signs(self):
        self.assertEqual(s.direction(1, 1, 9), "positive")
        self.assertEqual(s.direction(1, -9, -1), "negative")
        for args in ((1, -1, 0), (1, 0, 1), (0, 1, 1)):
            self.assertEqual(s.direction(*args), "unresolved")

    def test_joint_prediction(self):
        p, n, u = "positive", "negative", "unresolved"
        self.assertEqual(s.decision(p, p), "supported")
        self.assertEqual(s.decision(n, u), "failed")
        self.assertEqual(s.decision(p, n), "failed")
        self.assertEqual(s.decision(p, u), u)
        self.assertEqual(s.decision(u, p), u)
        ok, failed = "supported", "failed"
        self.assertEqual(s.verdicts([n, p, p, p, u, n]), (ok, u))
        self.assertEqual(s.verdicts([u, n, p, p, p, u]), (failed, ok))
        self.assertEqual(s.verdicts([p, p, p, n, p, p]), (failed, failed))


if __name__ == "__main__":
    unittest.main()
