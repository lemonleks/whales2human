"""Old fixtures, exact small grids and run-level decisions for refits.py."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refits as r
from tune import grid


class RefitsTests(unittest.TestCase):
    def test_split(self):
        starts = [i for run in range(1, 31) for phase in (True, False)
                  for i in r.starts(run, phase)]
        self.assertEqual(starts, list(range(2232911936, 3019343936, 327680)))
        self.assertEqual(len(r.starts(30, True)), 64)
        self.assertEqual(len(r.starts(30, False)), 16)
        self.assertEqual(r.REPEATS, 64)
        r.check(r.SHIFT[0], [np.sqrt(3)*.45, 0., 0.])

    def test_grid(self):
        _, rows = r.block(7, size=8192)
        high = rows[:, 1] >= .580
        self.assertEqual(set(high), {False, True})
        for data in (rows, rows[high], rows[~high]):
            coef = data[:, 3:].T
            self.assertEqual(r.best_index(coef), grid(coef).argmin())

    def test_nonmonotone_and_tie(self):
        # Equal minima where E(w) = 2V, on either side of the vertex.
        coef = np.array([[19.], [-16.], [16.], [8.]])
        self.assertEqual(r.best_index(coef, 100), 25)
        for k in (1., 15.):
            coef[3] = k
            self.assertEqual(r.best_index(coef, 100), grid(coef, 100).argmin())

    def test_restarts(self):
        n = 8192
        weights = np.array([.12, .24, .15])
        count, rows = r.block(7, weights, n)
        other, small = r.block(7, weights, n, 401)
        self.assertEqual(count, other)
        r.check(rows, small)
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
        r.check(rows[:, 0], 7+idx[keep])
        r.check(rows[:, 1], gap[keep])
        r.check(rows[:, 2], c[idx[keep]])
        y = np.random.default_rng([5143, 7, 25]).normal(size=(len(rows), 64, 50, 3))
        prev = x[keep, None, -1]
        for t in range(50):
            y[:, :, t] = prev = .5*prev + np.sqrt(.75)*y[:, :, t]
        for j, w in enumerate([.15, np.where(gap[keep, None] >= .580, .24, .12)]):
            ref = w*a[keep]+(1-w)*b[keep]
            z = y-ref[:, None, None]
            energy = (z[:, :, :-1]**2+z[:, :, 1:]**2).sum(axis=(2, 3))
            err = .5-(np.diff(z, axis=2)**2).sum(axis=(2, 3))/energy
            r.check(rows[:, 3+j], (err**2).mean(axis=1))

    def test_same_lower_weight(self):
        _, rows = r.block(7, np.array([.15, .24, .15]), 8192)
        lower = rows[:, 1] < .580
        self.assertTrue(lower.any())
        np.testing.assert_array_equal(rows[lower, 3], rows[lower, 4])
        self.assertTrue((rows[~lower, 3] != rows[~lower, 4]).any())

    def test_lock(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"fit.txt"
            lines = [r.FIT_HEADER]+[f"{i} 12 9 2 {i} 100000 750" for i in range(1, 31)]
            path.write_text("\n".join(lines))
            r.check(r.locked(path)[30], [.0003, 1., .0075])
            for row in ("1 12 9 2 1 1 1", "30 12 9 2 1 100001 1", "30 12 9 0 1 1 1", ""):
                path.write_text("\n".join(lines[:-1]+[row]))
                with self.assertRaises(ValueError):
                    r.locked(path)

    def test_wins_and_ties(self):
        for w, l, winner in ((21, 9, "switch"), (20, 10, "unresolved"),
                             (20, 0, "unresolved"), (0, 0, "unresolved"), (8, 21, "constant")):
            rmse = np.ones((30, 2))
            rmse[:w, 0] += 1e-13
            rmse[w:w+l, 1] += .05
            out = io.StringIO()
            with redirect_stdout(out):
                r.summarize(rmse)
            self.assertIn("winner "+winner, out.getvalue())
            self.assertIn(f"wins ties losses {w} {30-w-l} {l}", out.getvalue())
        with self.assertRaises(ValueError):
            r.summarize(rmse[:-1])

    def test_exact(self):
        self.assertAlmostEqual(2*r.tail(21, .5), .04277394525706768)
        self.assertLess(r.lower(20), .5)
        self.assertGreater(r.lower(21), .5)
        self.assertEqual(r.lower(0), 0.)
        self.assertAlmostEqual(r.lower(30), .025**(1/30))


if __name__ == "__main__":
    unittest.main()
