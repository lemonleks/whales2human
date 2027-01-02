"""Small old-ID fixtures for the independent fit and evaluation."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split45 as r
from near import check


class SplitTests(unittest.TestCase):
    def test_separate_samples_and_lock(self):
        self.assertEqual(r.TRAIN, 1876396096)
        self.assertEqual(r.TRAIN+r.FIT_BLOCKS*r.BLOCK, 1897367616)
        self.assertEqual(r.TEST, 2065139776)
        self.assertEqual(r.TEST+r.TEST_BLOCKS*r.BLOCK, 2232911936)
        check(r.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"fit.txt"
            path.write_text("grid_indices 0 100000\nother rows\n")
            self.assertEqual(r.locked_indices(path), (0, 100000))
            for line in ("grid_indices -1 1", "grid_indices 2 100001", "weight 5 9"):
                path.write_text(line)
                with self.assertRaises(ValueError):
                    r.locked_indices(path)

    def test_ids_across_int32_boundary(self):
        ids = np.array([2147483646, 2147483647, 2147483648, 2232911935], dtype=np.int64)
        rows = np.column_stack((ids, np.zeros((4, 4))))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"rows.txt"
            r.save(path, rows)
            recovered = np.loadtxt(path, skiprows=1, usecols=0, dtype=np.int64)
            np.testing.assert_array_equal(recovered, ids)
            with self.assertRaises(FileExistsError):
                r.save(path, rows)

    def test_pooled_uses_sums_and_first_minimum(self):
        curves = np.array([[2., 2., 7.], [.5, .4, .1]])
        pair, pooled = r.select(curves)
        np.testing.assert_array_equal(pair, [0, 2])
        self.assertEqual(pooled, 1)
        self.assertEqual((curves[0]/50+curves[1]).argmin(), 2)

    def test_train_replay_and_grid(self):
        count, rows = r.block(7, size=8192)
        other, small = r.block(7, size=8192, batch=401)
        self.assertEqual(count, other)
        check(rows, small)
        high = rows[:, 1] >= .580
        self.assertEqual(set(high), {False, True})
        coef = rows[:, 5:].T
        for i, w in enumerate([.14859, np.where(high, .21013, .07806)]):
            check((r.predict(coef, w)-.5)**2, rows[:, 3+i])
        curves = [r.grid(coef[:, mask], units=100) for mask in (~high, high)]
        check(np.sum(curves, axis=0), r.grid(coef, units=100))

    def test_selection_restarts_and_order(self):
        n = 8192
        count, rows = r.block(7, (.12, .24), n)
        other, small = r.block(7, (.12, .24), n, 401)
        self.assertEqual(count, other)
        check(rows, small)
        d = r.projection()[2] @ np.random.default_rng([5135, 7, 25]).standard_normal((n, 2, 3))
        v = d+[np.sqrt(3)*.45, 0., 0.]
        unit = v/np.linalg.norm(v, axis=2, keepdims=True)
        c = (unit[:, 0]*unit[:, 1]).sum(1)
        idx = np.flatnonzero(c < .5)
        self.assertEqual(len(idx), count)
        x = r.restore(d[idx], np.random.default_rng([5290, 7, 25]).normal(size=(count, 500, 3)))
        a, b = x[:, :375].mean(1)+r.SHIFT[0], x[:, 375:].mean(1)
        scale = np.sqrt((.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        gap = np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale
        keep = gap >= .475
        check(rows[:, 0], 7+idx[keep])
        check(rows[:, 1], gap[keep])
        check(rows[:, 2], c[idx[keep]])
        y = np.random.default_rng([5143, 7, 25]).normal(size=(len(rows), 64, 50, 3))
        prev = x[keep, None, -1]
        for t in range(50):
            y[:, :, t] = prev = .5*prev + np.sqrt(.75)*y[:, :, t]
        for j, w in enumerate([.14859, np.where(gap[keep, None] >= .580, .24, .12)]):
            ref = w*a[keep]+(1-w)*b[keep]
            z = y-ref[:, None, None]
            energy = (z[:, :, :-1]**2+z[:, :, 1:]**2).sum(axis=(2, 3))
            err = .5-(np.diff(z, axis=2)**2).sum(axis=(2, 3))/energy
            check(rows[:, 3+j], (err**2).mean(axis=1))

    def test_switch_boundary_and_ties(self):
        rng = np.random.default_rng(32)
        y = rng.normal(size=(4, 50, 3))
        b, delta = rng.normal(size=(2, 4, 1, 3))
        loss = r.measure(y, b, delta, np.array([.579, .580, .579, .580]), (.14859, .21), 1)
        check(loss[::2, 0], loss[::2, 1])
        self.assertTrue((loss[1::2, 0] != loss[1::2, 1]).all())

    def test_gain_sign_and_omissions(self):
        rows = np.array([[10, .5, 0, .25, .01], [11, .6, 0, .36, .01],
                         [12, .6, 0, .49, .01]])
        for sign, winner in [(1, "switch"), (-1, "constant")]:
            data = rows.copy()
            data[:, 3:] = rows[:, 3:][:, ::sign]
            out = io.StringIO()
            with redirect_stdout(out):
                r.report(data, np.array([2, 1]), range(10, 14, 2))
            self.assertIn(f"winner {winner}", out.getvalue())
            gain = float(out.getvalue().split("gain SE limits ")[1].split()[0])
            check(gain, sign*(np.sqrt(rows[:, 3].mean())-.1))


if __name__ == "__main__":
    unittest.main()
