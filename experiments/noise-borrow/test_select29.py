"""Check the scale choice with constructed examples and an old seed."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import select29 as r
from near import check
from rms import scores


def fixture():
    rng = np.random.default_rng(5471)
    rows = np.zeros((r.BLOCKS, r.WIDTH))
    rows[:, 0] = r.FIRST+r.BLOCK*np.arange(r.BLOCKS, dtype=np.int64)
    rows[:, 2:6] = rng.integers(1, 20, (r.BLOCKS, 4))
    rows[:, 1] = rows[:, 2:6].sum(1)
    sums = rows[:, 6:].reshape(-1, 2, 2, 30)
    sums[:] = rng.uniform(.004, .006, sums.shape)*rows[:, 4:6, None, None]
    return rows


class ChoiceTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual((r.FIRST, r.FIRST+r.BLOCKS*r.BLOCK), (12246812736, 12666243136))
        self.assertEqual((r.BLOCKS, r.BLOCK, r.REPEATS), (1280, 327680, 64))
        check(r.SHIFT[1], [np.sqrt(3)*.50, 0, 0])
        check(r.other_means()[10, [2, 1]], np.array([428380, 649748])/2900000)

    def test_boundaries(self):
        gap = np.array([.601329, .60133, .62, .63386, .633861])
        keep, low = r.choose(gap, np.array([.9, .999999, 1., 1.000001, 1.]))
        np.testing.assert_array_equal(keep, [False, True, True, True, False])
        np.testing.assert_array_equal(low, [True, False, False])

    def test_observed_scale_and_gap(self):
        x = np.random.default_rng(37).normal(size=(11, 500, 3))
        x[:, :375] += [1, 0, 0]
        gap, scale, t, delta = r.observe(x)
        g, recent, full = scores(x)
        check(gap, g[:, 1])
        check(scale**2, (.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        check(t, recent)
        check(t+.75*delta, full)
        g2, s2, _, _ = r.observe(2*x+3)
        check(g2, gap)
        check(s2, 2*scale)
        with self.assertRaisesRegex(ValueError, "scale"):
            r.observe(np.ones((1, 500, 3)))

    def test_old_stream_and_equal_weights(self):
        weights = r.other_means()
        weights[0, 1] = weights[0, 2]
        row = r.block(7, weights, size=65536)
        check(row, r.block(7, weights, size=65536, batch=401))
        self.assertEqual(row[1], row[2:6].sum())
        self.assertTrue((row[4:6] > 0).all())
        check(r.contrasts(row)[1][:, 0], 0)

    def test_pool_before_root(self):
        row = fixture()[0]
        row[4:6] = 1, 3
        row[6:].reshape(2, 2, 30)[:] = np.array([[.01, .04], [.27, .48]])[:, :, None]
        rmse, gains = r.contrasts(row)
        check(rmse[1:, :, 0], [[.1, .2, .1], [.3, .4, .4]])
        expected = np.sqrt(np.array([.28, .52, .49])/4)
        check(rmse[0, :, 0], expected)
        check(gains[:, -1], expected[:2]-expected[2])

    def test_same_block_omitted(self):
        rows = fixture()
        _, point, se, limits, omitted = r.paired(rows)
        for i in (0, 450, 1279):
            check(omitted[i], r.contrasts(np.delete(rows, i, axis=0).sum(0))[1])
        check(se, np.sqrt(1279)*omitted.std(0))
        check(limits[0], point-3.3585955362650095*se)
        self.assertEqual(point.shape, (2, 31))

    def test_coverage(self):
        rows = fixture()
        rows[1:, 1] -= rows[1:, 5]
        rows[1:, 5] = 0
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            r.paired(rows)
        rows[1:, 66:] = 0
        with self.assertRaisesRegex(ValueError, "coverage"):
            r.paired(rows)

    def test_both_comparisons_must_win(self):
        self.assertEqual(r.decision("positive", "unresolved"), "unresolved")
        self.assertEqual(r.decision("negative", "unresolved"), "failed")
        for offset, expected in [(0, "unresolved"), (.001, "supported"), (-.001, "failed")]:
            rows = fixture()
            sums = rows[:, 6:].reshape(-1, 2, 2, 30)
            sums[:, 0, 1] = sums[:, 0, 0]+offset*rows[:, 4:5]
            sums[:, 1, 0] = sums[:, 1, 1]+.001*rows[:, 5:6]
            out = io.StringIO()
            with redirect_stdout(out):
                r.report(rows)
            self.assertEqual(out.getvalue().splitlines()[-1], "full prediction "+expected)


if __name__ == "__main__":
    unittest.main()
