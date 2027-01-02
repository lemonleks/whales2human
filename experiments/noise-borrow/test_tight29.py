"""Constructed and previous cases only. See tight29-plan.md."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tight29 as r
from rms29 import block, choose, GATE, REPEATS, match, score, selections
from near import check
from retain29 import TABLE


def fixture():
    rng = np.random.default_rng(5464)
    rows = np.zeros((r.POOLS, r.WIDTH))
    for j, row in enumerate(rows):
        row[:11] = r.FIRST+j*r.PER_POOL*r.BLOCK, 100, 60, 55, 40, 35, 18, 12, 11, 10, j % 9
        n = r.sizes(row)
        row[11:17] = .62*n
        sums = row[17:].reshape(6, 2, r.RUNS)
        sums[:] = rng.uniform(.003, .007, sums.shape)*n[:, None, None]
    return rows


class PairTests(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(r.FIRST+r.POOLS*r.PER_POOL*r.BLOCK, 10569091136)
        self.assertEqual((r.POOLS, r.PER_POOL, r.BLOCK, REPEATS), (256, 20, 327680, 64))
        self.assertEqual((r.LIMIT, r.TIGHT, GATE), (.00005, .00001, .475))
        k = np.loadtxt(TABLE, skiprows=1, dtype=np.int64)[:, 4:]
        expected = [np.delete(k, i, axis=0).sum(0)/2900000 for i in range(30)]
        np.testing.assert_array_equal(r.other_means(), expected)

    def test_reciprocal_ties_and_no_second_choice(self):
        ids = np.arange(6)
        g = np.array([.625, .625, .75, .5, .75, .875])
        high = np.array([False, False, True, True, True, False])
        np.testing.assert_array_equal(match(ids, g, high), [[0, 2]])
        with self.assertRaises(ValueError):
            match(ids[::-1], g, high)

    def test_cutoff_and_nested_selection(self):
        gap = np.array([[.58, .62], [.579, .62002], [.56, .62004],
                        [.59, .621], [.57, .621001], [.55, .65], [.58, .66]])
        groups, pairs = selections(np.arange(7), gap)
        for got, wanted in zip(groups, [[1, 2, 4, 5], [0, 3, 6], [1, 4], [0, 3], [4], [3]], strict=True):
            np.testing.assert_array_equal(got, wanted)
        self.assertEqual(len(pairs), 3)

    def test_empty_group(self):
        groups, pairs = selections(np.arange(1), np.array([[.58, .58]]))
        self.assertEqual([len(g) for g in groups], [0, 1, 0, 0, 0, 0])
        self.assertEqual(pairs.shape, (0, 4))

    def test_old_block_and_equal_weights(self):
        _, (ids, gap, _, state) = block(7633078336, r.BLOCK, 16384)
        keep = (gap[:, 0] >= GATE) & choose(gap[:, 1])
        groups, _ = selections(ids[keep], gap[keep])
        self.assertEqual([len(g) for g in groups[:2]], [188, 51])
        weights = r.other_means()
        weights[:, 1] = weights[:, 2]
        v = score(7633078336, state[keep], weights)
        np.testing.assert_array_equal(v[:, 0], v[:, 1])

    def test_paired_omissions(self):
        rows = fixture()

        def expected(sample):
            n = sample[:, [6, 7, 9, 9, 10, 10]].sum(0)
            sums = sample[:, 17:].sum(0).reshape(6, 2, 30)
            scores = np.sqrt(sums/n[:, None, None])
            g = np.diff(scores, axis=1)[:, 0].reshape(3, 2, 30)
            d = g[:, 0]-g[:, 1]
            sub = np.concatenate([g, d[:, None]], axis=1).reshape(9, 30)
            values = np.vstack([sub, d[0]-d[1], d[2]-d[1]])
            return np.column_stack([values, values.mean(1)])

        _, point, se, limits, omitted = r.paired(rows)
        ref = np.stack([expected(np.delete(rows, i, 0)) for i in range(len(rows))])
        check(point, expected(rows))
        check(omitted, ref)
        check(se, np.sqrt(255)*ref.std(0))
        check(limits[0], point-3.854873462052828*se)
        check(limits[1], point+3.854873462052828*se)

    def test_invalid_counts_and_coverage(self):
        rows = fixture()
        rows[0, 9] = 12
        with self.assertRaisesRegex(ValueError, "counts"):
            r.paired(rows)
        rows = fixture()
        rows[2:, 10] = 0
        rows[2:, 15:17] = 0
        rows[2:, -120:] = 0
        with self.assertRaisesRegex(ValueError, "coverage"):
            r.paired(rows)

    def test_tight_decides_even_when_wide_disagrees(self):
        for wide, tight, expected in [("positive", "negative", "failed"),
                                      ("negative", "positive", "supported"),
                                      ("positive", "unresolved", "unresolved")]:
            signs = ["unresolved"]*len(r.NAMES)
            signs[r.NAMES.index("matchD")] = wide
            signs[r.NAMES.index("tightD")] = tight
            self.assertEqual(r.primary(signs), expected)

    def test_reject_previous_ids(self):
        rows = fixture()
        rows[:, 0] -= r.PER_POOL*r.BLOCK*128
        with self.assertRaisesRegex(ValueError, "invalid pool table"):
            r.paired(rows)


if __name__ == "__main__":
    unittest.main()
