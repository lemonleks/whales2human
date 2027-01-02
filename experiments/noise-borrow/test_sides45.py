"""Old fixtures and arithmetic checks for the two independent weight changes."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sides45 as s


class SideTests(unittest.TestCase):
    def test_split_and_boundaries(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (3438774336, 3858204736))
        self.assertEqual(s.REPEATS, 64)
        s.check(s.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        g = np.array([.475, .475, .474999, .580])
        c = np.array([.5, .499, .2, -.1])
        np.testing.assert_array_equal(s.eligible(g, c), [False, True, False, True])
        w = s.assign(s.choose(np.array([.579999, .580])))
        s.check(w[:, 0], [.14180, .12487, .14180, .12487, .14413, .13512, .14413, .13512])
        s.check(w[:, 1], [.14180, .14180, .30387, .30387, .14413, .14413, .28204, .28204])

    def test_direct_scores(self):
        rng = np.random.default_rng(7)
        n, m = 9, 3
        y = rng.normal(size=(n, m, 50, 3))
        a, b = rng.normal(size=(2, n, 1, 3))
        high = np.arange(n)%2 == 0
        w = s.assign(high)
        actual = s.losses(y.reshape(-1, 50, 3), b, a-b, w, high, m)
        for j, weights in enumerate(w):
            ref = weights[:, None, None]*a+(1-weights[:, None, None])*b
            z = y-ref[:, None]
            p, q = z[:, :, :-1], z[:, :, 1:]
            corr = 2*(p*q).sum((2, 3))/(p*p+q*q).sum((2, 3))
            s.check(actual[:, j], ((corr-.5)**2).mean(axis=1))

    def test_old_block(self):
        row = s.block(7, size=8192)
        self.assertTrue((row[2:4] > 0).all())
        self.assertNotEqual(row[4], row[7])
        s.check(row, s.block(7, size=8192, batch=401))

    def test_whole_sample_and_differences(self):
        # Eight lower histories and two upper ones. Both runs lose on the lower side.
        row = np.array([7, 32, 8, 2, 1., 1.2, .9, 1.1, 1., 1.1, .6, .7])
        expected = [-.02, .01, -.01, -.01, .04, .03, .01, .03, .04, -.02]
        s.check(s.contrasts(row)[1], expected)
        row[7] += .01
        with self.assertRaises(ArithmeticError):
            s.contrasts(row)

    def test_paired_omissions(self):
        rng = np.random.default_rng(41)
        samples, rows = [], []
        for i, n in enumerate((6, 11, 5, 14, 8)):
            c, u = rng.random((2, n, 2))
            high = np.arange(n)%3 == 0
            d = c-u
            gains = np.stack([d*(~high[:, None]), d*high[:, None], d], axis=2)
            samples.append(gains)
            loss = np.concatenate((c[:, :, None], c[:, :, None]-gains), axis=2)
            rows.append([i, n+2, sum(~high), sum(high), *loss.sum(0).ravel()])

        def values(parts):
            a, b = np.concatenate(parts).mean(axis=0)
            return np.r_[a, b, b-a, (b[0]-a[0])-(b[1]-a[1])]
        _, point, se, limits, omitted = s.paired(np.array(rows))
        expected = np.array([values(samples[:i]+samples[i+1:]) for i in range(5)])
        s.check(point, values(samples))
        s.check(omitted, expected)
        s.check(se, expected.std(axis=0)*2)
        s.check(limits[0], point-2.8119135814648994*se)
        s.check(limits[1], point+2.8119135814648994*se)

    def test_group_and_order_guards(self):
        rows = np.ones((4, 12))
        rows[:, 1] = 5
        rows[1:, 2] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)
        with self.assertRaises(ValueError):
            s.report(rows)

    def test_identical_omissions(self):
        rows = np.tile([0, 2, 1, 1]+[.2, .1, .3, .2]*2, (1280, 1))
        _, _, se, limits, _ = s.paired(rows)
        self.assertTrue((se == 0).all())
        self.assertTrue((s.signs(se, limits) == "unresolved").all())

    def test_joint_decision(self):
        decisions = s.signs(np.ones(4), np.array([[-2, 1, -1, 0], [-1, 2, 0, 1]]))
        self.assertEqual(list(decisions), ["negative", "positive", "unresolved", "unresolved"])
        self.assertEqual(s.primary(*decisions[:2]), "supported")
        self.assertEqual(s.primary("positive", "unresolved"), "refuted")
        self.assertEqual(s.primary("unresolved", "negative"), "refuted")
        self.assertEqual(s.primary("negative", "unresolved"), "unresolved")


if __name__ == "__main__":
    unittest.main()
