"""Fixtures for the RMS crossing comparison in entry.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entry as r
from borrow import estimate


class TestEntry(unittest.TestCase):
    def test_filters_and_equality(self):
        below = np.nextafter(.475, 0.)
        gap = np.array([[below, .475], [.475, .475], [.48, .55], [.4, below],
                        [.4, .51], [.48, .51], [.4, .51]])
        c = np.zeros_like(gap)
        c[0] = np.nextafter(.5, 0.)
        c[4:, 0] = [.5, .6, 0.]
        c[6, 1] = .5
        count, use, entrant = r.groups(gap, c)
        self.assertEqual(count, 5)
        np.testing.assert_array_equal(use, [True, True, True, False, False, False, False])
        np.testing.assert_array_equal(entrant, [True, False, False])

    def test_one_stream_one_scoring_shift(self):
        n = 4096
        counts, parts = r.block(7, n, 1024)
        other, split = r.block(7, n, 113)
        np.testing.assert_array_equal(counts, other)
        cols = [np.concatenate(v) for v in zip(*parts)]
        for x, y in zip(cols, zip(*split)):
            np.testing.assert_array_equal(x, np.concatenate(y))
        ids, sign, d, gap, c, entrant, values = cols
        self.assertEqual(counts[2], len(ids))
        self.assertTrue(entrant.any() and (~entrant).any())
        self.assertTrue((np.diff(ids) > 0).all())
        np.testing.assert_array_equal(entrant, gap[:, 0] < .475)
        self.assertTrue((gap[:, 1] >= .475).all() and (c < .5).all())
        old = np.random.default_rng([5135, 7, 25])
        fresh = np.random.default_rng([5143, 7, 25])
        x = r.ar1(old.standard_normal((n, 500, 3))[ids-7], .5)
        y = r.ar1(fresh.standard_normal((len(ids), 50, 3)), .5, x[:, -1])
        a = x[:, :375].mean(1)+np.sqrt(3)*.50*sign[:, None]*d
        b = x[:, 375:].mean(1)
        np.testing.assert_allclose(values[:, 0], estimate(y-b[:, None]), atol=1e-13, rtol=0)
        ref = .24691*a+.75309*b
        np.testing.assert_allclose(values[:, 1], estimate(y-ref[:, None]), atol=1e-13, rtol=0)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"records.txt"
            r.write_records(path, *cols)
            table = np.loadtxt(path, skiprows=1)
            np.testing.assert_array_equal(table[:, 0], ids)
            np.testing.assert_array_equal(table[:, 9], entrant)
            self.assertNotIn(b"\r", path.read_bytes())
            with self.assertRaises(FileExistsError):
                r.write_records(path, *cols)

    def test_paired_draws_and_omissions(self):
        entrant = np.array([False, True, False, True, False])
        loss = np.array([[1., 8.], [4., 1.], [9., 9.], [3., 2.], [4., 8.]])

        def direct(a, b):
            x = np.sqrt(a[:, 1].mean())-np.sqrt(a[:, 0].mean())
            y = np.sqrt(b[:, 1].mean())-np.sqrt(b[:, 0].mean())
            return [x, y, x-y]

        a, b = loss[[1, 3]], loss[[0, 2, 4]]
        point, samples, omitted = r.analyze(entrant, loss, 37)
        np.testing.assert_allclose(point, direct(a, b))
        i = np.random.default_rng([5135, r.FIRST, 90]).integers(2, size=(37, 2), dtype=np.int64)
        j = np.random.default_rng([5135, r.FIRST, 91]).integers(3, size=(37, 3), dtype=np.int64)
        np.testing.assert_allclose(samples, [direct(a[u], b[v]) for u, v in zip(i, j)])
        for k in range(len(loss)):
            keep = np.arange(len(loss)) != k
            np.testing.assert_allclose(omitted[k], direct(loss[keep & entrant], loss[keep & ~entrant]))
        with self.assertRaises(ValueError):
            r.analyze(entrant[:3], loss[:3], 1)

    def test_joint_claim(self):
        self.assertEqual(r.decision(np.array([[2., -1., 1.], [3., 1., 3.]])), "supported")
        self.assertEqual(r.decision(np.array([[2., 1., 0.], [3., 3., 2.]])), "unresolved")
        self.assertEqual(r.decision(np.array([[0., -3., 1.], [1., -1., 4.]])), "unresolved")
        self.assertEqual(r.decision(np.array([[-2., -4., 1.], [-1., -3., 3.]])), "contradicted")
        self.assertEqual(r.decision(np.array([[1., 4., -4.], [2., 5., -2.]])), "contradicted")


if __name__ == "__main__":
    unittest.main()
