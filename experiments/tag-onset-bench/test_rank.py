"""Tests of the nearer-side count in rank.py. Made-up numbers, no extract.

    python3 -I experiments/tag-onset-bench/test_rank.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rank  # noqa: E402
import tag_onset_bench as tb  # noqa: E402


class RankP(unittest.TestCase):
    def test_fair_band_is_ten_of_201(self):
        # The observed score takes each of the 201 ranks once. Ten of them reach .05.
        values = [float(i) for i in range(201)]
        found = 0
        for i, observed in enumerate(values):
            sets = values[:i] + values[i + 1:]
            found += rank.rank_p(observed, sets) <= 0.05
        self.assertEqual(found, 10)

    def test_middle_of_the_sets_is_not_found(self):
        self.assertEqual(rank.rank_p(0.0, [-1.0] * 100 + [1.0] * 100), 1.0)

    def test_a_tie_counts_on_both_sides(self):
        # 4 sets above, 1 tie: the nearer side holds 5, p = 2 * 6 / 201.
        sets = [0.0] * 195 + [5.0] + [9.0] * 4
        self.assertAlmostEqual(rank.rank_p(5.0, sets), 12 / 201)

    def test_a_set_with_no_cue_counts_on_both_sides(self):
        sets = [0.0] * 196 + [float("nan")] * 4
        self.assertAlmostEqual(rank.rank_p(5.0, sets), 2 * 5 / 201)
        self.assertLessEqual(rank.rank_p(5.0, [0.0] * 200), 0.05)

    def test_missing_observed_score_is_not_found(self):
        self.assertEqual(rank.rank_p(None, [0.0] * 200), 1.0)
        self.assertEqual(rank.rank_p(float("nan"), [0.0] * 200), 1.0)
        self.assertEqual(rank.rank_p(1.0, []), 1.0)

    def test_the_two_counts_part_when_the_sets_are_off_zero(self):
        # Controls centred on -10, an observed score of 0: outside every control,
        # and nearer zero than every control.
        sets = [-10.0 + 0.01 * i for i in range(200)]
        self.assertAlmostEqual(rank.rank_p(0.0, sets), 2 / 201)
        self.assertEqual(tb.band_p(0.0, sets), 1.0)
        # Controls centred on zero: the two counts agree on a far score.
        sets = [-1.0 + 0.01 * i for i in range(200)]
        self.assertLessEqual(rank.rank_p(5.0, sets), 0.05)
        self.assertLessEqual(tb.band_p(5.0, sets), 0.05)


if __name__ == "__main__":
    unittest.main()
