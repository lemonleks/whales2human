"""Old or constructed cases only. See scale29-plan.md."""
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scale29 as r
from borrow import estimate
from near import check


def fixture():
    rng = np.random.default_rng(5468)
    rows = np.zeros((r.POOLS, r.WIDTH))
    n = rng.integers(1, 10, r.POOLS)
    rows[:, 0] = r.FIRST+r.STRIDE*np.arange(r.POOLS, dtype=np.int64)
    rows[:, 1:9] = 90, 65, 60, 55, 44, 26, 12, 10
    rows[:, 9] = n
    rows[:, 10:14] = n[:, None]*[.620001, .62, .99, 1.01]
    rows[:, 14] = n
    rows[:, 16:] = rng.uniform(.004, .006, (len(n), 360))*n[:, None]
    return rows


class ScaleTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual((r.FIRST, r.FIRST+r.POOLS*r.STRIDE), (10569091136, 12246812736))
        self.assertEqual((r.POOLS, r.PER_POOL, r.BLOCK, r.REPEATS), (256, 20, 327680, 64))
        self.assertEqual((r.TIGHT, r.GATE), (1e-5, .475))
        check(r.other_means()[10, [2, 1]], np.array([428380, 649748])/2900000)

    def test_matching_and_ties(self):
        gap = np.array([[.58, .62], [.56, .62], [.55, .62], [.59, .63], [.52, .63002]])
        groups, _ = r.selections(np.arange(5), gap)
        np.testing.assert_array_equal(groups[4:], [[1], [0]])
        empty, _ = r.selections(np.arange(2), gap[[1, 2]])
        self.assertFalse(len(empty[-1]))

    def test_innovation_order_including_unmatched(self):
        expected = []
        for j, n in enumerate([3, 2, 5]):
            rng = np.random.default_rng([5143, 8891369536+j*r.BLOCK, 25])
            expected.extend(rng.standard_normal((n, 64, 50, 3)))
        indices = np.array([6, 2, 1, 9])
        u = r.innovations(8891369536, [3, 2, 5], indices)
        np.testing.assert_array_equal(u.reshape(4, 64, 50, 3), np.array(expected)[indices])

    def test_full_transform_and_control(self):
        rng = np.random.default_rng(57)
        x = rng.normal(size=(2, 500, 3))*np.array([.8, 1.1])[:, None, None]
        x[:, :375, 0] += .85
        t, o = x[:, 375:].mean(1), x[:, :375].mean(1)
        v = np.concatenate([x[:, :375]-o[:, None], x[:, 375:]-t[:, None]], axis=1)
        s = np.sqrt((v**2).mean((1, 2)))
        gaps = np.sqrt(((o-t)**2).mean(1))/s
        state = np.stack([t, t+r.FIXED*(o-t), x[:, -1]], axis=1)
        delta, recovered = r.scales(state, gaps)
        check(s, recovered)
        a = (s[::-1]/s)[:, None, None]
        z = t[:, None]+a*(x-t[:, None])
        check(z[:, 375:].mean(1), t)
        check(np.sqrt(((z[:, :375].mean(1)-t)**2).mean(1))/s[::-1], gaps)
        u = rng.normal(size=(128, 50, 3))
        weights = r.other_means()
        actual = r.score(state, delta, recovered, u, weights)
        y = r.ar1(u, .5, x[:, -1].repeat(64, 0))
        transformed = r.ar1(u, .5, z[:, -1].repeat(64, 0))
        for k, j in enumerate((2, 1)):
            w = weights[10, j]
            own = (w*o+(1-w)*t).repeat(64, 0)[:, None]
            swapped = (w*z[:, :375].mean(1)+(1-w)*t).repeat(64, 0)[:, None]
            for i, values in enumerate((y-own, transformed-swapped, y-swapped)):
                check(actual[i, :, k, 10], ((estimate(values)-.5)**2).reshape(2, 64).mean(1))
            control = t.repeat(64, 0)[:, None]
            check(estimate(y-own), estimate(control+a.repeat(64, 0)*(y-control)-swapped))
        equal = r.score(state, delta, np.ones(2), u, weights)
        check(equal, equal[0])

    def test_mixing_and_decomposition(self):
        rows = fixture()
        rmse, point = r.contrasts(rows.sum(0))
        check(rmse[2:4]**2, (rmse[:2]**2+rmse[4:6]**2)/2)
        effects = point[:-2].reshape(16, 31)
        check(effects[12], effects[5]-effects[2])
        check(effects[13], effects[14]+effects[15])
        check(point[-2:], [-.02, .5])

    def test_uncertainty(self):
        rows = fixture()
        _, point, se, limits, omitted = r.paired(rows)
        ref = np.stack([r.contrasts(np.delete(rows, i, axis=0).sum(0))[1] for i in range(256)])
        self.assertEqual(point.shape, (498,))
        check(omitted, ref)
        check(se, np.sqrt(255)*(ref-ref[0]).std(0))
        check(limits[0], point-3.952000404000467*se)
        check(limits[1], point+3.952000404000467*se)

    def test_coverage_and_ranks(self):
        rows = fixture()
        rows[:, 15] = rows[:, 9]
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            r.paired(rows)
        rows[:, 14] = 0
        check(r.paired(rows)[1][-1], 0)
        rows[1:, 9:] = 0
        with self.assertRaisesRegex(ValueError, "coverage"):
            r.paired(rows)

    def test_only_balanced_change_decides(self):
        for offset, expected in [(0, "unresolved"), (.001, "supported"), (-.001, "failed")]:
            rows = fixture()
            sums = rows[:, 16:].reshape(-1, 3, 2, 2, 30)
            sums[:, 1] = sums[:, 0]
            sums[:, 1, 0, 1] += rows[:, 9, None]*offset
            n = int(rows[:, 9].sum())
            pairs = np.column_stack([np.arange(2*n).reshape(n, 2), np.tile([.62, .62, .99, 1.01], (n, 1))])
            out = io.StringIO()
            with redirect_stdout(out):
                r.report(rows, pairs)
            self.assertEqual(out.getvalue().splitlines()[-1], "full prediction "+expected)


if __name__ == "__main__":
    unittest.main()
