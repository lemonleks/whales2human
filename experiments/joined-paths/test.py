"""Checks of a changed endpoint without changing the reference forecast."""
import sys
import unittest
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import Event, H, metrics, parent, veto


def mark(i, t, tag="a", focal=0):
    return parent.Mark(i, tag, "r", "b", focal, D(1), D(t), (D(".12"), D(".15")))


def event(times):
    e = Event.__new__(Event)
    e.alt = mark(0, "0")
    e.local = [mark(i, t) for i, t in enumerate(times, 1)]
    e.labels = {(m.line, False): (m.line % 2,) for m in e.local}
    e.lag = {m.line: m.time for m in e.local}
    e.blocked = {"local": set(), "joiner": {1}}
    e.p, e.day, e.arm, e.y = F(1, 2), "119", "C", 1
    return e


class Test(unittest.TestCase):
    def test_issue(self):
        e = event(["1", "16"])
        self.assertEqual(e.outcome("local", D(0)), ((0,), (2,), False))

    def test_tied(self):
        e = event(["1.1", "1.11", "1.110001"])
        self.assertEqual(e.outcome("local", D(0))[:2], ((0, 1), (1, 2)))

    def test_equal_credits(self):
        e = event([".85", "1.80"])
        e.labels[2, False] = (1,)
        self.assertEqual(e.outcome("joiner")[0], e.outcome("local")[0])

    def test_different_credits(self):
        e = event([".85", "1.80"])
        self.assertEqual(e.outcome("local")[0], (0, 1))
        self.assertEqual(e.outcome("joiner")[0], (0,))

    def test_new_unknown(self):
        e = event(["2", "3"])
        e.labels[2, False] = (0, 1)
        self.assertEqual(e.outcome("local")[0], (1,))
        self.assertEqual(e.outcome("joiner")[0], (0, 1))

    def test_absence(self):
        self.assertEqual(event(["2"]).outcome("joiner"), ((0, 1), (), True))

    def test_shift(self):
        e = event(["1.401", "16.401"])
        self.assertEqual(e.outcome("local", D(0), H)[1], (2,))

    def test_prefix(self):
        a, b = mark(1, "0", "b"), mark(2, "0")
        join, copy = mark(3, "1"), mark(4, "1.1", "b", 1)
        late, other = mark(5, "1.00001"), mark(6, ".9", "b", 1)
        links = {3: copy, 4: join, 5: other, 6: late}
        for mode in ("joiner", "prefix"):
            self.assertEqual(veto(mode, a, b, join, links, set(), True), {4})
            altered = {**links, 5: replace(other, focal=0), 6: replace(late, focal=1)}
            self.assertEqual(veto(mode, a, b, join, altered, set(), True), {4})
        self.assertFalse(veto("strict", a, b, join, links, {4}, True))
        self.assertFalse(veto("strict", a, b, join, links, set(), False))

    def test_contrast(self):
        a, b = event(["2"]), event(["2"])
        b.arm, b.p = "W", F(1, 4)
        scores = metrics([a, b], {a: ((1,), (), False), b: ((0, 1), (), True)})
        self.assertEqual(float(scores["low"]), -25.)
        self.assertEqual(float(scores["high"]), 75.)
        self.assertFalse(scores["passes"])


if __name__ == "__main__":
    unittest.main()
