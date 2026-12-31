"""Fixtures for the direct comparison in drops.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drops as r


class TestDrops(unittest.TestCase):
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
        count, idx, gap, c, zero, fixed = r.select(x, np.eye(3)[:2], np.array([0., .25]))
        self.assertEqual(count, 1)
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
        count, idx, *_ = r.select(x, np.eye(3)[:1], np.array([0.]))
        self.assertEqual(count, 0)
        self.assertFalse(len(idx))

    def test_streams_and_record_order(self):
        slots = [0., 0.]+[s for k in range(1, 11) for s in (k/20, -k/20)]
        np.testing.assert_array_equal(r.SLOTS, slots)
        n, parts = r.block(7, 2048, 1024)
        m, split = r.block(7, 2048, 113)
        self.assertEqual(n, m)
        cols = [np.concatenate(v) for v in zip(*parts)]
        self.assertGreater(len(cols[0]), 1)
        for a, b in zip(cols, zip(*split)):
            np.testing.assert_array_equal(a, np.concatenate(b))
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"eligible.txt"
            r.write_records(p, *cols)
            np.testing.assert_array_equal(np.loadtxt(p, skiprows=1)[:, 0], cols[0])
            self.assertNotIn(b"\r", p.read_bytes())
            with self.assertRaises(FileExistsError):
                r.write_records(p, *cols)

    def test_paired_resampling_and_omissions(self):
        loss = np.array([[1., 8.], [4., 1.], [9., 9.], [3., 2.]])
        def direct(x):
            return np.sqrt(x[:, 1].mean())-np.sqrt(x[:, 0].mean())

        rng = np.random.default_rng([5135, r.FIRST, 90])
        draws = rng.integers(4, size=(37, 4), dtype=np.int64)
        np.testing.assert_allclose(r.bootstrap(loss, 37), [direct(loss[j]) for j in draws])
        np.testing.assert_allclose(r.omit(loss), [direct(np.delete(loss, j, 0)) for j in range(4)])
        self.assertGreater(r.gain(loss.mean(0)), 0)


if __name__ == "__main__":
    unittest.main()
