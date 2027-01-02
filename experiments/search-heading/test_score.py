"""Small, data-free checks of the frozen rules."""
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
shifted = runpy.run_path(str(Path(__file__).with_name("clocks.py")))['shifted']
S = s["S"]


def tag(name, gap, heading):
    obj = s["Tag"].__new__(s["Tag"])
    obj.name, obj.offset = name, 0
    obj.z = np.full(501, 200.)
    obj.pitch = np.zeros(501)
    obj.head = np.radians(np.full(501, float(heading)))
    obj.stop = 501 * (S//10)
    obj.times = np.arange(0, 50*S, gap)
    obj.at = obj.times[1:]
    obj.gaps = np.diff(obj.times)
    obj.lines = np.arange(2, len(obj.times)+1)
    return obj


class Test(unittest.TestCase):
    def test_april_moves_sensors_only(self):
        cut = 64324 * (S//10)
        jump = 1123 * (S//100)
        tag_a = SimpleNamespace(name='091a', offset=0, stop=7000*S, state=lambda t: t,
                                times=np.array([cut-S, cut+S]))
        fixed = shifted(tag_a, 1123)
        self.assertIs(fixed.times, tag_a.times)
        self.assertEqual(fixed.state(cut-1), cut-1)
        self.assertIsNone(fixed.state(cut))
        first = cut + jump + 159*(S//10)
        self.assertIsNone(fixed.state(first-1))
        self.assertEqual(fixed.state(first), first-jump)
        self.assertEqual(fixed.stop, tag_a.stop+jump)

    def test_march_moves_both_clocks(self):
        offset = 246684 * (S//100)
        cut = offset + 1634625 * (S//100)
        times = np.array([cut-2*S, cut-S, cut+4*S, cut+5*S])
        tag_c = SimpleNamespace(name='078c', offset=offset, stop=40000*S, state=lambda t: t,
                                times=times.copy(), at=times[[1, 3]])
        fixed = shifted(tag_c, 900)
        np.testing.assert_equal(tag_c.times, times)
        np.testing.assert_equal(fixed.times, times + [0, 0, 9*S, 9*S])
        np.testing.assert_equal(fixed.at, fixed.times[[1, 3]])
        self.assertEqual(fixed.state(cut-S), cut-S)
        self.assertIsNone(fixed.state(cut+9*S))
        self.assertEqual(fixed.state(cut+30*S), cut+21*S)
        tag_c.times[2] = cut + S//2
        with self.assertRaises(ValueError):
            shifted(tag_c, 900)

    def test_boundaries(self):
        result = s["match"](np.array([.5, .500, .55]), np.array([.55, .550000001, .5]))
        np.testing.assert_equal(result, [1, 0, 1])
        a = tag('119a', S//2, 0)
        # Right endpoint at 10 belongs to the earlier block.
        a.gaps[(a.at > 10*S) & (a.at <= 15*S)] = S
        self.assertEqual(a.pace(20*S)[:2], (.5, .75))
        a.gaps[a.at > 20*S] = S
        self.assertEqual(a.pace(20*S)[:2], (.5, .75))
        self.assertEqual(a.pace(30*S)[:2], (.75, 1.))

    def test_all_four_gaps_and_latest_completion(self):
        x = np.arange(5)*S
        y = x + 3*S
        y[-1] += 3_000_000
        np.testing.assert_equal(s["common_ends"](x, y), [y[-1]])
        y[-1] += 1
        self.assertEqual(len(s["common_ends"](x, y)), 0)
        self.assertEqual(len(s["common_ends"](x, x+3*S+1)), 0)

    def test_freeze_a(self):
        a, b = tag('119a', S//2, 40), tag('119b', 540_000_000, 359)
        b.head[301:] = np.radians(1)
        a.head[251:] = np.radians(280)
        x = next(r for r in s["sample"]([a,b]) if r.a == '119a' and r.t == 30)
        self.assertAlmostEqual(x.change, 2)
        self.assertAlmostEqual(x.gap, 41)
        a.head[251:] = np.radians(20)
        b.head[301:] = np.radians(350)
        b.at = np.minimum(b.at, 30*S)
        y = next(r for r in s["sample"]([a,b]) if r.a == '119a' and r.t == 30)
        self.assertAlmostEqual(y.change, -9)
        self.assertEqual(x.features, y.features)
        self.assertEqual(x.pace_b, y.pace_b)

    def test_equal_dates(self):
        x = np.zeros((5, 1))
        y = np.array([1., 0., 0., 0., 0.])
        p = s["logistic"](x, y, np.array([0, 1, 1, 1, 1]), x[:1])
        self.assertAlmostEqual(p[0], .5)

    def test_incomplete_followup(self):
        a, b = tag('119a', S//2, 40), tag('119b', 540_000_000, 359)
        b.stop = 35*S
        b.z = b.z[:350]
        windows = s["sample"]([a,b])
        # Only a has the sensor endpoint at second 40.
        self.assertEqual([(r.b, r.t) for r in windows if r.t == 30], [('119a', 30)])


if __name__ == "__main__":
    unittest.main()
