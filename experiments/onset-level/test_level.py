"""Tests of level.py on made-up numbers. No table of the repository is read for a score.

    python3 -I experiments/onset-level/test_level.py
"""
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level


class StudentT(unittest.TestCase):
    def test_known_places(self):
        for df, t in ((1, 12.7062047), (10, 2.2281389), (53, 2.0057460), (120, 1.9799304)):
            self.assertAlmostEqual(level.t_p(t, df), 0.05, places=6)

    def test_closed_forms(self):
        # 1 degree of freedom: p = 1 - (2 / pi) atan(t). 2 degrees: p = 1 - t / sqrt(t^2 + 2)
        for t in (0.1, 0.7, 1.0, 2.5, 9.0, 40.0):
            self.assertAlmostEqual(level.t_p(t, 1), 1 - 2 / math.pi * math.atan(t), places=10)
            self.assertAlmostEqual(level.t_p(t, 2), 1 - t / math.sqrt(t * t + 2), places=10)

    def test_ends(self):
        self.assertEqual(level.t_p(0.0, 7), 1.0)
        self.assertLess(level.t_p(1e6, 7), 1e-12)
        self.assertAlmostEqual(level.t_p(-2.0, 9), level.t_p(2.0, 9), places=14)

    def test_falls_with_t(self):
        ps = [level.t_p(t / 10, 53) for t in range(0, 60)]
        self.assertEqual(ps, sorted(ps, reverse=True))


class LeftOut(unittest.TestCase):
    def test_by_hand(self):
        # weeks with sums 2, -1, 3 and cases 2, 1, 3: T = 4, K = 6
        each, v, t = level.left_out([2, -1, 3], [2, 1, 3])
        self.assertEqual([round(e, 12) for e in each], [0.5, 1.0, round(1 / 3, 12)])
        self.assertAlmostEqual(v, 13 / 81, places=12)
        self.assertAlmostEqual(t, 6 / math.sqrt(13), places=12)
        self.assertAlmostEqual(level.p_left_out([2, -1, 3], [2, 1, 3]), 1 - t / math.sqrt(t * t + 2), places=10)

    def test_one_week_has_no_p(self):
        self.assertEqual(level.p_left_out([5], [3]), 1.0)

    def test_no_spread_has_no_p(self):
        # every week has the same score, so leaving one out changes nothing
        self.assertEqual(level.p_left_out([1, 2, 3], [1, 2, 3]), 1.0)

    def test_sign(self):
        a = level.left_out([3, 1, 4, 1, 5], [2, 2, 2, 2, 2])
        b = level.left_out([-3, -1, -4, -1, -5], [2, 2, 2, 2, 2])
        self.assertAlmostEqual(a[2], -b[2], places=12)
        self.assertAlmostEqual(a[1], b[1], places=12)

    def test_scale_of_the_score_does_not_matter(self):
        num, cases = [3, -1, 4, 1, -5, 9], [2, 1, 3, 2, 2, 4]
        self.assertAlmostEqual(level.p_left_out(num, cases), level.p_left_out([12 * n for n in num], cases), places=12)


class Flipped(unittest.TestCase):
    def test_signs_are_those_of_the_plan(self):
        rng = random.Random(0)
        want = [[1 if rng.getrandbits(1) else -1 for _ in range(7)] for _ in range(level.FLIPS)]
        self.assertEqual(level.signs(7), want)
        self.assertEqual(len(level.signs(7)), 999)
        self.assertIs(level.signs(7), level.signs(7))

    def test_one_week(self):
        self.assertEqual(level.p_flipped([5.0]), 1.0)

    def test_all_zero(self):
        self.assertEqual(level.p_flipped([0.0, 0.0, 0.0]), 1.0)

    def test_counts_the_sets_at_least_as_far(self):
        num = [3.0, -1.0, 2.5, 0.5, -4.0, 1.0, 2.0, 6.0]
        far = sum(abs(sum(s * n for s, n in zip(signs, num))) >= abs(sum(num)) - 1e-9 for signs in level.signs(len(num)))
        self.assertEqual(level.p_flipped(num), (far + 1) / 1000)

    def test_both_sides_alike(self):
        num = [3.0, -1.0, 2.5, 0.5, -4.0, 1.0, 2.0, 6.0]
        self.assertEqual(level.p_flipped(num), level.p_flipped([-n for n in num]))

    def test_all_on_one_side(self):
        # 30 equal weeks: only a set with all signs alike is as far, and none of the 999 is
        self.assertEqual(level.p_flipped([1.0] * 30), 0.001)

    def test_a_tie_counts(self):
        # two equal weeks: both signs alike in about half the sets, and those are ties
        p = level.p_flipped([1.0, 1.0])
        self.assertGreater(p, 0.4)
        self.assertLess(p, 0.6)

    def test_a_tie_within_the_room_counts(self):
        # every set is as far as the score within 1e-9: a week of 4e-10 moves the sum by 8e-10 at most
        self.assertEqual(level.p_flipped([1.0, 4e-10]), 1.0)

    def test_beyond_the_room_is_no_tie(self):
        p = level.p_flipped([1.0, 4e-9])
        self.assertGreater(p, 0.4)
        self.assertLess(p, 0.6)


class Found(unittest.TestCase):
    def test_cut_offs(self):
        self.assertTrue(level.is_found(0.05, "P"))
        self.assertFalse(level.is_found(0.052, "P"))
        self.assertTrue(level.is_found(2 * 15 / 1000, "C"))
        self.assertFalse(level.is_found(2 * 16 / 1000, "C"))
        self.assertTrue(level.is_found(50 / 1000, "F"))
        self.assertFalse(level.is_found(51 / 1000, "F"))
        self.assertTrue(level.is_found(0.05, "J"))

    def test_no_week(self):
        self.assertEqual(level.ways([], [], 1.0), {"P": 1.0, "C": 1.0, "J": 1.0, "F": 1.0})

    def test_c_is_p_at_another_cut(self):
        p = level.ways([3, -1, 4, 1, -5, 9], [2, 1, 3, 2, 2, 4], 0.04)
        self.assertEqual(p["P"], p["C"])
        self.assertTrue(level.is_found(p["P"], "P"))
        self.assertFalse(level.is_found(p["C"], "C"))

    def test_counts_of_results(self):
        # (p of P, of J, of F, score) for H and for H2
        res = [((0.02, 0.2, 0.01, -1.0), (0.04, 0.03, 0.2, +1.0)),
               ((0.2, 0.01, 0.05, +1.0), (0.03, 0.05, 0.051, -1.0))]
        self.assertEqual(level.found(res, "H", "P"), [True, False])
        self.assertEqual(level.found(res, "H", "C"), [True, False])
        self.assertEqual(level.found(res, "H", "J"), [False, True])
        self.assertEqual(level.found(res, "H", "F"), [True, True])
        self.assertEqual(level.found(res, "H2", "P"), [True, True])
        self.assertEqual(level.found(res, "H2", "C"), [False, True])
        self.assertEqual(level.found(res, "H2", "F"), [False, False])
        self.assertEqual(level.below(res, "H", "F"), 1)
        self.assertEqual(level.below(res, "H2", "P"), 1)


class Level(unittest.TestCase):
    def test_where_the_rule_turns(self):
        self.assertEqual(level.level(236, 4000), "generous")
        self.assertEqual(level.level(235, 4000), "")
        self.assertEqual(level.level(164, 4000), "strict")
        self.assertEqual(level.level(165, 4000), "")
        self.assertEqual(level.level(200, 4000), "")

    def test_limits(self):
        low, high = level.wilson(236, 4000)
        self.assertAlmostEqual(100 * low, 5.01, places=2)
        self.assertAlmostEqual(100 * high, 6.93, places=2)


if __name__ == "__main__":
    unittest.main()
