"""Fit checks on constructed costs and an old random stream."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cut29 as r
from near import check


def fixture():
    data = np.ones((5, 62))
    data[:, 0] = [4, 2, 3, 1, 5]
    data[:, 1] = [1.01, .97, 1, .97, 1.02]
    return data


def output(data):
    stream = io.StringIO()
    with redirect_stdout(stream):
        r.fit(data)
    return stream.getvalue().splitlines()


class CutTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual((r.FIRST, r.TRAIN, r.BLOCK), (12666243136, 640, 327680))
        self.assertEqual((r.TEST, r.TEST+r.BLOCKS*r.BLOCK), (12875958336, 13295388736))
        self.assertEqual((r.LOWER, r.UPPER, r.REPEATS), (.60133, .63386, 64))
        check(r.SHIFT[1], [np.sqrt(3)*.5, 0, 0])
        check(r.other_means()[10, [2, 1]], np.array([428380, 649748])/2900000)

    def test_all_realizable_choices(self):
        data = fixture()
        data[:, 2:] = np.random.default_rng(5473).uniform(.003, .01, (5, 60))
        x, cuts, scores = r.candidates(data)
        np.testing.assert_array_equal(x[:, 0], [1, 2, 3, 4, 5])
        np.testing.assert_array_equal(cuts, [5, 0, 2, 3, 4])
        for i, value in zip(cuts, scores):
            selected = np.vstack((x[:i, 2:32], x[i:, 32:]))
            check(np.sqrt(selected.mean(0)).mean(), value)

    def test_fixed_and_ties(self):
        data = fixture()
        self.assertEqual(output(data)[-1], "stop fixed L")
        data[:, 2:32] = 2.
        self.assertEqual(output(data)[-1], "stop fixed B")
        data[:, 1] = 1.
        self.assertEqual(output(data)[0], "choices 2")

    def test_boundary_goes_to_B(self):
        data = fixture()
        data[data[:, 1] < 1, 32:] = 2
        data[data[:, 1] >= 1, 2:32] = 2
        lines = output(data)
        self.assertEqual(lines[3].split()[:4], ["winner", "switch", "2", "3"])
        self.assertEqual(float.fromhex(lines[-1].split()[1]), 1.)
        data[data[:, 1] == 1, 2:32] = 1
        self.assertEqual(float.fromhex(output(data)[-1].split()[1]), 1.)

    def test_old_seed_invariant_to_batching(self):
        a = r.block(7, r.other_means(), size=65536)
        b = r.block(7, r.other_means(), size=65536, batch=401)
        np.testing.assert_array_equal(a[0], b[0])
        check(a[1], b[1])
        self.assertEqual(a[0][1], sum(a[0][2:]))
        self.assertGreater(a[0][4], 0)
        self.assertEqual(a[1].shape, (a[0][4], 62))
        self.assertTrue((np.diff(a[1][:, 0]) > 0).all())


class HeldOutTests(unittest.TestCase):
    def test_lock_and_stop(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"fit.txt"
            path.write_bytes(b"cutoff 0x1.0p+0\r\n")
            sha = r.sha256(b"cutoff 0x1.0p+0\n").hexdigest()
            self.assertEqual(r.locked(path, sha), 1.)
            path.write_bytes(b"stop fixed L\n")
            with self.assertRaisesRegex(ValueError, "does not match"):
                r.locked(path, sha)
            with self.assertRaisesRegex(ValueError, "no fitted switch"):
                r.locked(path, r.sha256(path.read_bytes()).hexdigest())

    def test_assignment_and_separation(self):
        a = fixture()
        a[:, 0] = r.FIRST+np.arange(5, dtype=np.int64)
        with self.assertRaisesRegex(ValueError, "test IDs"):
            r.totals(a, 1.)
        a[:, 0] = r.TEST+r.BLOCK*np.arange(5, dtype=np.int64)
        a[:, 2:] = np.random.default_rng(31).uniform(.004, .006, (5, 60))
        n, sums = r.totals(a, 1.)
        np.testing.assert_array_equal(n.sum(0), [2, 3])
        rmse, diffs = r.paired(n, sums)[:2]
        chosen = np.where(a[:, 1:2] < 1, a[:, 2:32], a[:, 32:])
        check(rmse[2], np.sqrt(chosen.mean(0)))
        check(diffs[:2], rmse[:2]-rmse[2])
        check(diffs[2:], .9999*rmse[:2]-rmse[2])
        with self.assertRaisesRegex(ValueError, "coverage"):
            r.paired(n[:1], sums[:1])

    def test_same_omissions(self):
        rng = np.random.default_rng(99)
        n = rng.integers(1, 20, (r.BLOCKS, 2))
        sums = rng.uniform(.004, .006, (r.BLOCKS, 2, 2, 30))*n[:, :, None, None]
        _, gains, se, bounds, omit = r.paired(n, sums)
        for j in (0, 471, 1279):
            count = np.delete(n, j, 0).sum()
            total = np.delete(sums, j, 0).sum(0)
            check(omit[j], r.contrasts(count, total)[1].mean(1))
        check(se, np.sqrt(1279)*omit.std(0))
        check(bounds[1], gains.mean(1)+2.5012441662865204*se)

    def test_verdict(self):
        self.assertEqual(r.decision("positive", "positive"), "supported")
        self.assertEqual(r.decision("unresolved", "negative"), "failed")
        self.assertEqual(r.decision("positive", "unresolved"), "unresolved")
        self.assertEqual(r.direction(0, 1, 1), "unresolved")


if __name__ == "__main__":
    unittest.main()
