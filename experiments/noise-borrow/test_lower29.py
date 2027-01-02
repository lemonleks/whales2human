"""Old noise and constructed examples only. See lower29-plan.md."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lower29 as s
from near import check
from retain29 import TABLE


def fixture():
    rng = np.random.default_rng(77)
    rows = np.zeros((6, s.WIDTH))
    for j, row in enumerate(rows):
        t = rng.integers(1, 15, size=(3, 3))
        t[0, 0] += s.BLOCK-t.sum()
        row[:4] = j, 110, 111, 72
        row[4:13] = t.ravel()
        row[13:] = rng.uniform(.01, .2, s.WIDTH-13)
    return rows


class LowerTests(unittest.TestCase):
    def test_sample_and_weights(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (7213647936, 7633078336))
        self.assertEqual((s.BLOCK, s.BLOCKS, s.REPEATS), (327680, 1280, 64))
        check(s.SHIFT, np.sqrt(3)*np.array([[.45, 0, 0], [.50, 0, 0]]))
        k = np.loadtxt(TABLE, skiprows=1, dtype=np.int64)[:, 4:]
        expected = [np.delete(k, i, axis=0).sum(0)/2900000 for i in range(30)]
        np.testing.assert_array_equal(s.other_means(), expected)

    def test_ties(self):
        status = s.groups(np.array([.475, .475, .474999, .580]), np.array([.5, .49, -.2, .1]))
        np.testing.assert_array_equal(status, [0, 1, 0, 2])
        w = s.choices(s.other_means(), np.array([False, True]))
        np.testing.assert_array_equal(w[[10, 40]], np.array([[428380, 428380],
                                                              [408641, 649748]])/2900000)

    def test_old_paired_screen(self):
        row = s.block(6374787136, s.other_means())
        np.testing.assert_array_equal(row[:13], [6374787136, 25727, 14717, 14717,
                                                 323523, 1631, 0, 1342, 862, 192, 85, 0, 45])
        np.testing.assert_array_equal(s.counts(row), [[2396, 130], [2493, 237],
                                                      [1054, 45], [862, 237]])

    def test_rule_agreement_and_batching(self):
        weights = s.other_means()
        weights[0, 0] = weights[0, 2]  # L=P everywhere.
        weights[1, 1] = weights[1, 2]  # L=B everywhere.
        a = s.block(7, weights, size=16384)
        check(a, s.block(7, weights, size=16384, batch=903))
        p, lower, both = a[13:].reshape(4, 3, 30).transpose(1, 0, 2)
        np.testing.assert_array_equal(p[:, 0], lower[:, 0])
        np.testing.assert_array_equal(both[:, 1], lower[:, 1])
        self.assertTrue((p[:2, 2] != lower[:2, 2]).all())
        self.assertTrue((both[:2, 2] != lower[:2, 2]).all())

    def test_omissions(self):
        rows = fixture()

        def expected(sample):
            t = sample[:, 4:13].sum(0).reshape(3, 3)
            common = t[1:, 1:].sum()
            sizes = [t[1:].sum(), t[:, 1:].sum(), common, common]
            gains = []
            for size, sums in zip(sizes, sample[:, 13:].sum(0).reshape(4, 3, 30)):
                p, lower, b = np.sqrt(sums/size)
                gains.append(np.array([p-lower, b-lower]))
            a, b, c, d = gains
            effects = np.vstack([*gains, b-a, d-c, b-a-d+c])
            return np.column_stack([effects, effects.mean(1)])

        _, point, se, limits, omitted = s.paired(rows)
        ref = np.array([expected(np.delete(rows, i, 0)) for i in range(len(rows))])
        check(point, expected(rows))
        check(omitted, ref)
        check(se, np.sqrt(5)*ref.std(0))
        check(limits[0], point-3.8681009327044356*se)
        check(limits[1], point+3.8681009327044356*se)

    def test_identical_omissions(self):
        rows = np.tile(fixture()[0], (6, 1))
        self.assertTrue((s.paired(rows)[2] == 0).all())
        self.assertEqual(s.direction(0, 1, 1), "unresolved")

    def test_counts_and_id_checks(self):
        rows = fixture()
        with self.assertRaises(ValueError):
            s.report(rows)
        rows[0, 1] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)

    def test_omit_last_common_upper(self):
        rows = fixture()
        rows[1:, 4] += rows[1:, 11:13].sum(1)
        rows[1:, 11:13] = 0
        with self.assertRaises(ValueError):
            s.paired(rows)

    def test_decisions(self):
        p, n, u = "positive", "negative", "unresolved"
        self.assertEqual(s.verdict([p, n, p, p]), "supported")
        self.assertEqual(s.verdict([p, n, u, p]), u)
        self.assertEqual(s.verdict([p, u, p, n]), "failed")
        self.assertEqual(s.direction(1, 0, 2), u)
        self.assertEqual(s.direction(1, -2, 0), u)


if __name__ == "__main__":
    unittest.main()
