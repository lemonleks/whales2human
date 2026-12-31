"""Small deterministic checks for order.py. No field data used."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("order.py")))
extra = runpy.run_path(str(Path(__file__).with_name("sensitivity.py")))
mark, order = api["mark"], api["order"]


def synthetic(k):
    a = np.zeros((6000, 2), dtype=np.int16)
    for channel in (0, 1):
        for i in (4000, 400):
            a[i, channel] = 500
            a[i+k, channel] = -500
    return mark(a, 4000, k)


class TestOrder(unittest.TestCase):
    def test_two_peaks(self):
        a, b = synthetic(401), synthetic(412)
        self.assertEqual(a.at(401), (F(1, 2),)*4)
        self.assertEqual(order(a, b, 401, 412), (1,)*4)
        self.assertEqual(order(a, b, 412, 401), (0,)*4)
        self.assertEqual(order(a, b, 401, 401), (F(1, 2),)*4)
        self.assertEqual(api["credit"](F(1, 10**10)), F(1, 2))
        self.assertEqual(api["credit"](F(-2, 10**10)), 0)

    def test_limits(self):
        x = np.zeros((6000, 2), dtype=np.int16)
        self.assertIsNone(mark(x, 4000, 400))
        x[::2] = 32767
        x[1::2] = -32768
        self.assertIsNone(mark(x, 3959, 400))
        self.assertIsNone(mark(x, 4441, 400))
        for k in (120, 240, 1080):
            a = mark(x, 3960, k)
            self.assertEqual(a.at(k), (F(1920-k, 1920),)*4)
            self.assertEqual(a.peak, (32768,)*4)
        x[0:1920, 0] = 0
        self.assertIsNone(mark(x, 3960, 240))

    def test_direct_float(self):
        x = np.random.default_rng(5018).integers(-32768, 32768, size=(6000, 2), dtype=np.int16)
        for k in (120, 241, 411, 1080):
            a = mark(x, 4000, k)
            for j, (start, ch) in enumerate(((3640, 0), (3640, 1), (40, 0), (40, 1))):
                u = x[start:start+1920, ch].astype(float)
                u -= u.mean()
                val = abs(np.correlate(u, u, mode="full")[1919+k])/(u@u)
                self.assertLess(abs(val-float(a.at(k)[j])), 1e-13)

    def test_crowding(self):
        rows = {i: dict(Tag="sw061b", nClicks=2, TsTo=str(i), ICI1=d)
                for i, d in enumerate((".0500000", ".0500001", "0"))}
        self.assertEqual(api["crowded"](rows), {(0, 1), (0, 2)})

    def test_grouping(self):
        inputs = [(2, 4, 3), (0, 2, 1), (4, 8, 4), (1, 3, 2)]
        g = api["groups"](inputs)
        self.assertEqual(g, {1: 1, 2: 1, 3: 1, 4: 2})
        yes = (F(1), F(1), F(), F())
        no = (F(),)*4
        scores = [(1, yes), (1, no), (3, no), (4, yes)]
        with redirect_stdout(StringIO()):
            lines, groups, x, lower = api["report"]("test", scores, g)
        self.assertEqual((lines, groups), (3, 2))
        self.assertEqual(x[0], F(5, 8))
        self.assertEqual(lower, (F(1, 4),)*2)

    def test_donors(self):
        a, b = synthetic(400), synthetic(410)
        def pair(line, pos, first, second):
            return api["Pair"](line, pos, ("r", 4, pos), first, second, False, False, (1,)*4)
        same = [pair(1, 1, a, b), pair(2, 1, a, b), pair(3, 2, a, b)]
        g = {1: 1, 2: 1, 3: 2, 4: 3}
        with redirect_stdout(StringIO()):
            self.assertEqual(api["donors"](same, g), [])
            r = api["donors"](same+[pair(4, 1, b, a)], g)
        self.assertEqual(r, [(i, (1, 1, 0, 0)) for i in (1, 2, 4)])

    def test_equal_width(self):
        a = synthetic(180)
        self.assertEqual(extra["common"](a), (1,)*4)
        self.assertEqual(api["shorter"](a), (1,)*4)
        # The common reference segment must have nonzero energy.
        a.centered[:, :-360] = 0
        self.assertIsNone(extra["common"](a))

    def test_nonoverlapping_pairs(self):
        a, b = synthetic(400), synthetic(410)
        pairs = [api["Pair"](1, j, ("r", 4, j), u, v, False, False, (1,)*4)
                 for j, (u, v) in enumerate(((a, b), (b, b), (b, a)), 1)]
        for same, n in ((True, 0), (False, 2)):
            log = StringIO()
            with redirect_stdout(log):
                extra["within"](pairs, {1: 1}, same)
            self.assertIn(f"ordered substitutions {n}", log.getvalue())


if __name__ == "__main__":
    unittest.main()
