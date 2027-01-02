"""Synthetic controls for selection, attribution and the decision."""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shifted_point as s


def window(outcome, sec=80, family="D", shift=2):
    ticks = tuple(sec*100000 + k*60000 for k in range(4))
    return s.Window(family, shift, 1, (ticks,)*4, False, 63, "F", "F", outcome, "test")


class Test(unittest.TestCase):
    def test_seam_and_original_channel(self):
        row = (6000100, 6100100, 6200100, 6300100)
        raw, wrap = s.raw([row]*4, "C", 1)
        self.assertTrue(wrap)
        self.assertEqual(raw[1], (26900100, 6000100, 6100100, 6200100))
        self.assertEqual((raw[0], *raw[2:]), (row, row, row))
        raw, wrap = s.raw([row]*4, "CDA", -1)
        self.assertFalse(wrap)
        self.assertTrue(all(r[0] == 6100100 for r in raw[1:]))

    def test_real_time_match_is_an_error(self):
        row = (8000000, 8100000, 8200000, 8300000)
        with self.assertRaises(ValueError):
            s.raw([row]*4, "A", 0)

    def test_reuse_at_any_position(self):
        a = window("F")
        b = window("X", sec=90)
        rows = list(b.original)
        rows[2] = (a.original[2][-1], *rows[2][1:])
        self.assertEqual(s.greedy([b._replace(original=tuple(rows)), a]), [a])
        c = a._replace(family="C")
        self.assertEqual(s.greedy([a, c, b]), [c, b])

    def test_previous_failures_do_not_count_as_joint_rejections(self):
        event = window("F").original

        def trial(labels):
            return s.score(event, lambda _: next(labels),
                           lambda _: SimpleNamespace(status="F", method="point2"))

        self.assertEqual(trial(iter("U")), ("U", "-", "-", "-"))
        self.assertEqual(trial(iter("FXUF")), ("F", "X", "-", "-"))
        self.assertEqual(trial(iter("FUFF")), ("F", "U", "-", "-"))
        self.assertEqual(trial(iter("FFFF")), ("F", "F", "F", "point2"))

    def test_inconclusive_and_robust(self):
        f, x, u = map(window, "FXU")
        self.assertEqual(s.counts([]), (0, 0, 0))
        self.assertEqual(s.decision([], []), "unresolved")
        self.assertEqual(s.decision([x, u], [[x]]), "unresolved")
        self.assertEqual(s.decision([x], []), "failed")
        self.assertEqual(s.decision([f], [[]]), "bypass, limited sensitivity")
        self.assertEqual(s.decision([f, u], [[f]]), "robust bypass")

    def test_coverage(self):
        f = window("F")
        self.assertFalse(s.broad([]))
        self.assertFalse(s.broad([f, f._replace(shift=-1)]))
        self.assertTrue(s.broad([f, f._replace(shift=-1, block=92)]))


if __name__ == "__main__":
    unittest.main()
