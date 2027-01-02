"""Old noise and constructed examples only. See above29-plan.md."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import above29 as s
from near import check
from retain29 import TABLE


def fixture():
    rng = np.random.default_rng(37)
    rows = np.zeros((7, s.WIDTH))
    for j, row in enumerate(rows):
        counts = rng.integers(1, 12, size=4)
        row[:10] = j, 125, 111, 100, 46, 50, *counts
        sums = rng.uniform(.01, .2, (4, 2, 2, 30))
        for g, k in ((0, 0), (0, 1), (1, 0), (2, 1)):
            sums[g, k, 1] = sums[g, k, 0]
        row[10:] = sums.ravel()
    return rows


class GroupTests(unittest.TestCase):
    def test_sample_and_weights(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (7633078336, 8052508736))
        self.assertEqual((s.BLOCK, s.BLOCKS, s.REPEATS), (327680, 1280, 64))
        check(s.SHIFT, np.sqrt(3)*np.array([[.45, 0, 0], [.50, 0, 0]]))
        k = np.loadtxt(TABLE, skiprows=1, dtype=np.int64)[:, 4:]
        expected = [np.delete(k, i, axis=0).sum(0)/2900000 for i in range(30)]
        np.testing.assert_array_equal(s.other_means(), expected)

    def test_cutoff_and_weights(self):
        self.assertEqual(s.GATE, .475)
        gap = np.array([[.475, .579], [.579, .580], [.580, .475], [.6, .580]])
        np.testing.assert_array_equal(s.groups(gap), [0, 1, 2, 3])
        w = s.choices(s.other_means(), s.choose(gap[:, 0]))
        np.testing.assert_array_equal(w[10], np.repeat(428380/2900000, 4))
        np.testing.assert_array_equal(w[40], np.repeat([408641, 649748], 2)/2900000)

    def test_old_screen_and_ties(self):
        row = s.block(7213647936, s.other_means())
        np.testing.assert_array_equal(row[:10],
                                      [7213647936, 25615, 14800, 14800, 1102, 2722, 855, 203, 0, 44])
        sums = row[10:].reshape(4, 2, 2, 30)
        np.testing.assert_array_equal(sums[0, :, 0], sums[0, :, 1])
        np.testing.assert_array_equal(sums[1, 0, 0], sums[1, 0, 1])
        self.assertFalse(sums[2].any())
        self.assertTrue((sums[3, :, 0] != sums[3, :, 1]).all())

    def test_batching_and_identical_weights(self):
        weights = s.other_means()
        weights[:, 1] = weights[:, 2]
        row = s.block(7, weights, size=32768)
        check(row, s.block(7, weights, size=32768, batch=1501))
        self.assertGreater(row[9], 0)
        np.testing.assert_array_equal(s.contrasts(row)[1], 0)

    def test_intervals_and_decomposition(self):
        rows = fixture()

        def expected(sample):
            n = sample[:, 6:10].sum(0)
            sums = sample[:, 10:].sum(0).reshape(4, 2, 2, 30)
            root = np.sqrt(sums/n[:, None, None, None])
            all_scores = np.sqrt(sums.sum(0)/n.sum())
            difference = root[:, :, 1]-root[:, :, 0]
            h, i = difference[3]
            j = difference[1, 1]
            a, b = all_scores[:, 1]-all_scores[:, 0]
            # Recompose using each subgroup's own RMSEs and share of histories.
            parts = difference*root.sum(2)/all_scores.sum(1)*n[:, None, None]/n.sum()
            c, d = parts[3]
            effects = np.array([h, i, j, a, b, i-h, j-i, b-a, c, parts[2, 0], d, parts[1, 1], d-c])
            return np.column_stack([effects, effects.mean(1)])

        _, point, se, limits, omitted = s.paired(rows)
        ref = np.array([expected(np.delete(rows, i, 0)) for i in range(len(rows))])
        check(point, expected(rows))
        check(point[7], point[12]+point[11]-point[9])
        check(omitted, ref)
        check(se, np.sqrt(6)*ref.std(0))
        check(limits[0], point-3.8497752522317668*se)
        check(limits[1], point+3.8497752522317668*se)

    def test_empty_downward_group(self):
        rows = fixture()
        rows[:, 8] = 0
        rows[:, 10:].reshape(-1, 4, 2, 2, 30)[:, 2] = 0
        _, point, se, _, _ = s.paired(rows)
        self.assertTrue((point[9] == 0).all() and (se[9] == 0).all())
        check(point[3], point[8])

    def test_missing_group_on_omission(self):
        rows = fixture()
        rows[1:, 9] = 0
        rows[1:, 10:].reshape(-1, 4, 2, 2, 30)[:, 3] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)

    def test_inconsistent_counts_and_id(self):
        rows = fixture()
        with self.assertRaises(ValueError):
            s.report(rows)
        rows[0, 3] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)

    def test_decisions(self):
        p, n, u = "positive", "negative", "unresolved"
        self.assertEqual(s.verdict([n, n, p, n, p]), "supported")
        self.assertEqual(s.verdict([n, p, p, n, p]), "failed")
        self.assertEqual(s.verdict([n, u, p, n, p]), u)
        self.assertEqual(s.verdict([n, u, n, n, p]), "failed")
        self.assertEqual(s.direction(0, 2, 3), u)
        self.assertEqual(s.direction(1, -1, 0), u)


if __name__ == "__main__":
    unittest.main()
