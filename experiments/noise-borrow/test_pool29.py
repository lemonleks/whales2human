"""Check the matched weights and their use in the #5360 scorer on old examples."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool29 as s
from same30 import REPEATS, choose


class PooledTests(unittest.TestCase):
    def test_explicit_deletion(self):
        k = np.loadtxt(s.TABLE, dtype=np.int64, skiprows=1)[:, 4:]
        expected = [np.delete(k, i, axis=0).sum(0)/2900000 for i in range(30)]
        means = s.other_means()
        np.testing.assert_array_equal(means, expected)
        np.testing.assert_array_equal(means[10], np.array([408641, 649748, 428380])/2900000)
        self.assertTrue(((means[:, 0] < means[:, 2]) & (means[:, 2] < means[:, 1])).all())

    def test_design(self):
        self.assertEqual((s.FIRST, s.FIRST+s.BLOCK*s.BLOCKS), (5535926336, 5955356736))
        self.assertEqual((s.BLOCKS, s.BLOCK, REPEATS), (1280, 327680, 64))
        np.testing.assert_array_equal(choose(np.array([.5, .58])), [False, True])

    def test_ties_and_differences_on_old_histories(self):
        triples = s.other_means()
        row = s.block(7, triples, size=8192)
        self.assertTrue((row[2:4] > 0).all())
        constant, switch = np.split(row[4:], 2)
        self.assertTrue((constant != switch).all())
        tied = s.block(7, triples[:, 2:].repeat(3, axis=1), size=8192)
        np.testing.assert_array_equal(tied[:34], row[:34])
        np.testing.assert_array_equal(tied[34:], constant)

    def test_report_order_and_mean(self):
        rows = np.ones((1280, 64))
        rows[:, 0] = s.FIRST+np.arange(1280, dtype=np.int64)*s.BLOCK
        rows[:, 1] = 4
        rows[1:3, 2] = 2
        rows[:, 4:34] = 4
        rows[:, 34:] = 1
        out = StringIO()
        with redirect_stdout(out):
            s.report(rows)
        lines = out.getvalue().splitlines()
        mean = lines[32].split()
        self.assertEqual(mean[0], "mean")
        self.assertAlmostEqual(float(mean[3]), np.sqrt(1280/2562), places=11)
        self.assertEqual(mean[-1], "switch")
        self.assertEqual(int(lines[-1].split()[-2]), s.FIRST+s.BLOCK)
        with self.assertRaises(ValueError):
            s.report(rows[::-1])


if __name__ == "__main__":
    unittest.main()
