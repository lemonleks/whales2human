"""Small old-ID fixtures for the independent fit and evaluation."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import local as r
from near import check


class LocalTests(unittest.TestCase):
    def test_split_and_lock(self):
        self.assertEqual(r.TRAIN, 1876396096)
        self.assertEqual(r.TEST, 1897367616)
        self.assertEqual(r.TEST+r.TEST_BLOCKS*r.BLOCK, 2065139776)
        check(r.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"fit.txt"
            path.write_text("grid_index 14510\nother rows\n")
            self.assertEqual(r.locked_index(path), 14510)
            for line in ("grid_index -1", "grid_index 100001", "weight 5"):
                path.write_text(line)
                with self.assertRaises(ValueError):
                    r.locked_index(path)

    def test_training_grid_and_direct_losses(self):
        count, rows = r.block(7, size=8192)
        other, direct = r.block(7, .149, size=8192, batch=509)
        self.assertEqual(count, other)
        check(rows[:, :3], direct[:, :3])
        coef = rows[:, 3:].T
        grid = r.grid(coef, units=1000)
        check(grid[149], direct[:, 3].sum())
        high = direct[:, 1] >= .580
        self.assertEqual(set(high), {False, True})
        for i, w in enumerate([.149, np.where(high, .21013, .07806)]):
            check((r.predict(coef, w)-.5)**2, direct[:, 3+i])
        with self.assertRaises(ValueError):
            r.block(7, repeats=2, size=1)

    def test_selection_restarts_and_order(self):
        n = 8192
        count, rows = r.block(7, .14, 64, n)
        other, small = r.block(7, .14, 64, n, 401)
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
        for j, w in enumerate([.14, np.where(gap[keep, None] >= .580, .21013, .07806)]):
            ref = w*a[keep]+(1-w)*b[keep]
            z = y-ref[:, None, None]
            energy = (z[:, :, :-1]**2+z[:, :, 1:]**2).sum(axis=(2, 3))
            err = .5-(np.diff(z, axis=2)**2).sum(axis=(2, 3))/energy
            check(rows[:, 3+j], (err**2).mean(axis=1))

    def test_switch_boundary_and_ties(self):
        rng = np.random.default_rng(32)
        y = rng.normal(size=(4, 50, 3))
        b, delta = rng.normal(size=(2, 4, 1, 3))
        loss = r.measure(y, b, delta, np.array([.579, .580, .579, .580]), .07806, 1)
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
