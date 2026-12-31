"""Fixtures for the shared-history comparison in common.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as r


def direct(keep, loss):
    def effect(mask, col):
        return np.sqrt(loss[mask, col].mean())-np.sqrt(loss[mask, 0].mean())

    both = keep.all(1)
    x, y = effect(both, 1), effect(both, 2)
    separate = effect(keep[:, 1], 2)-effect(keep[:, 0], 1)
    return [x, y, y-x, separate, separate-(y-x)]


class TestCommon(unittest.TestCase):
    def test_boundaries(self):
        g = np.array([.475, .475, np.nextafter(.475, 0.)])
        c = np.array([np.nextafter(.5, 0.), .5, 0.])
        np.testing.assert_array_equal(r.eligible(g, c), [True, False, False])
        with self.assertRaises(ValueError):
            r.select(np.zeros((1, 500, 3)), np.array([0]), np.eye(3)[:1])

    def test_shared_direction_and_unshifted_recent(self):
        x = np.zeros((2, 500, 3))
        x[:, :187, 0] = 2.
        x[:, 188:375, 1] = 2.
        x[:, 187] = 1.
        x[:, 437] = -1.
        original = x.copy()
        sign = np.array([1, -1])
        d = np.array([[0., 0., 1.]]*2)
        angles, (idx, gap, c, keep, refs) = r.select(x, sign, d)
        np.testing.assert_array_equal(x, original)
        np.testing.assert_array_equal(angles, [2, 2])
        np.testing.assert_array_equal(idx, [0, 1])
        np.testing.assert_array_equal(refs[0], refs[1])
        for j, mag in enumerate((.45, .50)):
            view = original.copy()
            view[:, :375] += (np.sqrt(3)*sign[:, None]*mag*d)[:, None]
            a, b = view[:, :375].mean(1), view[:, 375:].mean(1)
            np.testing.assert_allclose(refs[j+2][:, 0], .24691*a+.75309*b)
            np.testing.assert_allclose(gap[:, j], r.scores(view)[0][:, 1])
            np.testing.assert_allclose(c[:, j], 3*mag**2/(4+3*mag**2))
        self.assertTrue(keep.all())
        y = np.random.default_rng(1).standard_normal((2, 50, 3))
        np.testing.assert_array_equal(r.paired(y, refs)[:, 0], r.estimate(y-refs[0]))
        with self.assertRaises(ArithmeticError):
            r.paired(y, [refs[0], refs[1]+1, *refs[2:]])

    def test_stream_order_and_output(self):
        n, parts = r.block(7, 4096, 1024)
        m, split = r.block(7, 4096, 113)
        np.testing.assert_array_equal(n, m)
        cols = [np.concatenate(v) for v in zip(*parts)]
        for a, b in zip(cols, zip(*split)):
            np.testing.assert_array_equal(a, np.concatenate(b))
        ids, sign, _, gap, c, keep, _ = cols
        self.assertTrue(np.all(np.diff(ids) > 0))
        self.assertTrue(keep.any(1).all())
        self.assertEqual(len(np.unique(keep, axis=0)), 3)
        np.testing.assert_array_equal(keep, r.eligible(gap, c))
        rng = np.random.default_rng([5238, 7, 25])
        np.testing.assert_array_equal(sign, 1-2*rng.integers(2, size=4096, dtype=np.int64)[ids-7])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"records.txt"
            r.write_records(path, *cols)
            table = np.loadtxt(path, skiprows=1)
            np.testing.assert_array_equal(table[:, 0], ids)
            np.testing.assert_array_equal(table[:, 9:11], keep)
            self.assertNotIn(b"\r", path.read_bytes())
            with self.assertRaises(FileExistsError):
                r.write_records(path, *cols)

    def test_resample_union_and_omit(self):
        keep = np.array([[1, 0], [0, 1], [1, 1], [1, 1], [1, 1]]*4, dtype=bool)
        loss = np.arange(1., 61.).reshape(20, 3)
        p, samples, left = r.analyze(keep, loss, 57)
        np.testing.assert_allclose(p, direct(keep, loss), atol=1e-13)
        rng = np.random.default_rng([5135, r.FIRST, 90])
        draws = rng.integers(20, size=(57, 20), dtype=np.int64)
        np.testing.assert_allclose(samples, [direct(keep[i], loss[i]) for i in draws], atol=1e-13)
        for i in range(20):
            use = np.arange(20) != i
            np.testing.assert_allclose(left[i], direct(keep[use], loss[use]), atol=1e-13)
        # Altering the failed side cannot affect any contrast.
        loss[~keep[:, 0], 1] = 999.
        loss[~keep[:, 1], 2] = 999.
        np.testing.assert_allclose(r.analyze(keep, loss, 1)[0], p)

    def test_empty_groups_and_identical_membership(self):
        loss = np.array([[1., 4., 9.], [2., 3., 4.]])
        with self.assertRaises(ValueError):
            r.contributions(np.array([[True, True], [False, True]]), loss)
        with self.assertRaises(ValueError):
            r.contrasts(np.zeros(10))
        p, samples, _ = r.analyze(np.ones((2, 2), dtype=bool), loss, 10)
        self.assertEqual(p[4], 0.)
        np.testing.assert_array_equal(samples[:, 4], np.zeros(10))


if __name__ == "__main__":
    unittest.main()
