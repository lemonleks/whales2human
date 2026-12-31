"""Fixtures for the two-shift test in turn.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import turn as r


class TestTurn(unittest.TestCase):
    def test_boundaries(self):
        np.testing.assert_array_equal(r.large(np.array([np.nextafter(.475, 0.), .475, .6])),
                                      [False, True, True])
        np.testing.assert_array_equal(r.disagreeing(np.array([np.nextafter(.5, 0.), .5, 1.])),
                                      [0])
        with self.assertRaises(ValueError):
            r.cosine(np.zeros((1, 500, 3)))

    def test_membership_and_references(self):
        x = np.zeros((2, 500, 3))
        x[:, :187, 0] = 1.
        x[:, 188:375, 1] = 1.
        x[1, 188:375] = [1., 0., 0.]
        x[:, 187] = 2.
        x[:, 437] = -1.
        np.testing.assert_array_equal(r.cosine(x), [0., 1.])
        original = x.copy()
        angle, idx, gap, c, zero, fixed = r.select(x, np.eye(3)[:2], np.array([0., .25]))
        np.testing.assert_array_equal(angle, [0])
        np.testing.assert_array_equal(idx, [0])
        np.testing.assert_array_equal(c, [0.])
        np.testing.assert_array_equal(x[:, 375:], original[:, 375:])
        np.testing.assert_allclose(x[1, :375], original[1, :375]+[0., np.sqrt(3)/4, 0.])
        a, b = x[0, :375].mean(0), x[0, 375:].mean(0)
        scale = np.sqrt(np.mean(np.vstack((x[0, :375]-a, x[0, 375:]-b))**2))
        np.testing.assert_allclose(gap, [np.sqrt(np.mean((a-b)**2))/scale])
        np.testing.assert_allclose(zero[0, 0], b)
        np.testing.assert_allclose(fixed[0, 0], .24691*a+.75309*b)

    def test_empty_angle_group(self):
        x = np.zeros((1, 500, 3))
        x[:, :375] = 1.
        angle, idx, *_ = r.select(x, np.eye(3)[:1], np.array([0.]))
        self.assertFalse(len(angle))
        self.assertFalse(len(idx))

    def test_streams_and_record_order(self):
        slots = [.45, -.45, .50, -.50]
        np.testing.assert_array_equal(r.SLOTS, slots)
        n, parts = r.block(7, 2048, 1024)
        m, split = r.block(7, 2048, 113)
        np.testing.assert_array_equal(n, m)
        self.assertEqual(n[:, 0].sum(), 2048)
        self.assertTrue((np.diff(n, axis=1) <= 0).all())
        cols = [np.concatenate(v) for v in zip(*parts)]
        self.assertGreater(len(cols[0]), 1)
        for j, mag in enumerate(r.MAG):
            self.assertEqual(n[j, 2], (abs(cols[1]) == mag).sum())
        for a, b in zip(cols, zip(*split)):
            np.testing.assert_array_equal(a, np.concatenate(b))
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"eligible.txt"
            r.write_records(p, *cols)
            np.testing.assert_array_equal(np.loadtxt(p, skiprows=1)[:, 0], cols[0])
            self.assertNotIn(b"\r", p.read_bytes())
            with self.assertRaises(FileExistsError):
                r.write_records(p, *cols)

    def test_stratified_draws_and_omissions(self):
        step = np.array([.50, -.45, .50, .45, -.50])
        loss = np.array([[1., 8.], [4., 1.], [9., 9.], [3., 2.], [4., 8.]])

        def direct(a, b):
            x = np.sqrt(a[:, 1].mean())-np.sqrt(a[:, 0].mean())
            y = np.sqrt(b[:, 1].mean())-np.sqrt(b[:, 0].mean())
            return [x, y, y-x]

        a, b = loss[[1, 3]], loss[[0, 2, 4]]
        point, samples, omitted = r.analyze(step, loss, 37)
        np.testing.assert_allclose(point, direct(a, b))
        i = np.random.default_rng([5135, r.FIRST, 90]).integers(2, size=(37, 2), dtype=np.int64)
        j = np.random.default_rng([5135, r.FIRST, 91]).integers(3, size=(37, 3), dtype=np.int64)
        np.testing.assert_allclose(samples, [direct(a[u], b[v]) for u, v in zip(i, j)])
        for k in range(len(step)):
            keep = np.arange(len(step)) != k
            np.testing.assert_allclose(omitted[k], direct(loss[keep & (abs(step) == .45)],
                                                         loss[keep & (abs(step) == .50)]))
        with self.assertRaises(ValueError):
            r.analyze(step[:3], loss[:3], 2)

    def test_need_both_signs_and_difference(self):
        ok = np.array([[-2., 1., 2.], [-1., 2., 4.]])
        self.assertEqual(r.decision(ok), "supported")
        for j in range(3):
            touch = ok.copy()
            touch[int(j == 0), j] = 0.
            self.assertEqual(r.decision(touch), "unresolved")
            opposite = ok.copy()
            opposite[:, j] = -ok[::-1, j]
            self.assertEqual(r.decision(opposite), "contradicted")


if __name__ == "__main__":
    unittest.main()
