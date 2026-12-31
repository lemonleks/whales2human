"""Offline checks for contrast_check.py. Run python3 -I tools/test_contrast_check.py."""
import math
from collections import Counter
from pathlib import Path
import subprocess
import sys
from types import MappingProxyType
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import contrast_check as c


class Contrasts(unittest.TestCase):
    cases = [("zero", 0, "same"), ("one", 1, "different")]

    def scores(self, cases=None, eligible=lambda x: True):
        return c.contrast("score", self.cases if cases is None else cases,
                          lambda x: x, lambda x: 2*x, eligible)

    def test_witness_and_control(self):
        result = self.scores()
        self.assertTrue(result["checks_met"])
        self.assertEqual(result["comparisons"], {"zero": (0, 0), "one": (1, 2)})
        self.assertEqual(result["witnesses"], ["one"])
        self.assertEqual(result["missing"], [])

    def test_score_difference_can_disappear_at_decision_time(self):
        result = c.contrast("alarm", self.cases, lambda x: x > 2,
                            lambda x: 2*x > 2, lambda x: True)
        self.assertFalse(result["checks_met"])
        self.assertEqual(result["witnesses"], [])
        self.assertEqual(result["unexpected"], ["one"])
        self.assertEqual(result["missing"], ["different"])

    def test_exclusion_skips_both_rules(self):
        def zero(x):
            self.assertEqual(x, 0)
            return 0

        result = c.contrast("score", self.cases, zero, zero, lambda x: x == 0)
        self.assertEqual(result["excluded"], ["one"])
        self.assertEqual(result["witnesses"], [])
        self.assertEqual(result["missing"], ["different"])
        self.assertFalse(result["checks_met"])

    def test_missing_controls(self):
        self.assertEqual(self.scores([])["missing"], ["same", "different"])
        self.assertEqual(self.scores(self.cases[1:])["missing"], ["same"])
        self.assertFalse(self.scores(eligible=lambda x: False)["checks_met"])

    def test_unexpected_difference_is_reported_even_with_both_controls(self):
        result = self.scores(self.cases + [("two", 2, "same")])
        self.assertFalse(result["checks_met"])
        self.assertEqual(result["unexpected"], ["two"])
        self.assertEqual(result["witnesses"], ["one", "two"])

    def test_mutation_cannot_produce_a_false_difference(self):
        example = [1, 2, 3]
        result = c.contrast("score", [("list", example, "same")],
                            list.pop, list.pop, lambda a: a.pop() == 3)
        self.assertEqual(result["comparisons"]["list"], (3, 3))
        self.assertEqual(example, [1, 2, 3])

    def test_missing_or_mixed_outputs_never_count_as_a_witness(self):
        for value in (None, math.nan, math.inf, -math.inf, True, "1", [1]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                c.contrast("score", self.cases, lambda x: 1, lambda x: value, lambda x: True)
        with self.assertRaises(ValueError):
            c.contrast("mixed", self.cases, lambda x: x or False, lambda x: x or False,
                       lambda x: True)

    def test_invalid_or_failed_callbacks(self):
        with self.assertRaises(ValueError):
            self.scores(eligible=lambda x: 1)
        with self.assertRaises(ZeroDivisionError):
            c.contrast("score", self.cases, lambda x: 1/x, lambda x: x, lambda x: True)

    def test_labels_and_expectations(self):
        for bad in ([("a", 0, "tie")], [(" ", 1, "different")], self.cases*2):
            with self.assertRaises(ValueError):
                self.scores(bad)
        with self.assertRaises(ValueError):
            self.scores(self.cases*2, eligible=lambda x: False)


class Support(unittest.TestCase):
    def test_held_out_groups(self):
        self.assertEqual(c.median_folds([2, 5, 0, 4], 9),
                         [(9, "forced tie"), (6, "forced tie"), (7, "forced tie")])
        self.assertEqual(c.median_folds([3, 10], 9), [(10, "not ruled out"), (3, "forced tie")])

    def test_group_ids_are_not_counts(self):
        counts = {1: 10, 2: 10, 3: 10}
        for groups in (counts, Counter(counts), MappingProxyType(counts)):
            with self.subTest(kind=type(groups).__name__):
                with self.assertRaisesRegex(ValueError, r"\.values\(\)"):
                    c.median_folds(groups, 9)
                self.assertEqual(c.median_folds(groups.values(), 9), [(20, "not ruled out")] * 3)

    def test_unsupported_folds(self):
        self.assertIsNone(c.median_folds(None, 9))
        self.assertIsNone(c.median_folds([2, None, 3], 9))
        self.assertEqual(c.median_folds([0, 0], 9), [])
        self.assertEqual(c.median_folds([0, 1], 9), [(0, "no training rows")])

    def test_upper_bound(self):
        self.assertEqual(c.paired_support(None, 20), "unknown")
        self.assertEqual(c.paired_support(1, 20), "below floor")
        self.assertEqual(c.paired_support(20, 20), "not ruled out")

    def test_invalid_counts(self):
        for value in (True, -1, 1.0, math.nan, "2"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    c.median_folds([None, value], 9)
                with self.assertRaises(ValueError):
                    c.paired_support(value, 20)
        for value in (False, 0, -1, None):
            with self.assertRaises(ValueError):
                c.median_folds(None, value)
            with self.assertRaises(ValueError):
                c.paired_support(None, value)


class Examples(unittest.TestCase):
    def test_offsets(self):
        grids = (0, 64, 128, 192)
        self.assertEqual([c._fifth((64, g), None) for g in grids], [9, 9, 9, 9])
        self.assertEqual([c._fifth((64, g), 3) for g in grids], [0, 0, 9, 9])

    def test_replay(self):
        out = subprocess.check_output(
            [sys.executable, "-IB", str(HERE / "contrast_check.py"), "cases"], text=True)
        for item in ("(9, 'forced tie')", "below floor", "unknown", "'4 + 1': (9, 0)",
                     "'2 + 3': (9, 9)", "'checks_met': True", "'checks_met': False"):
            self.assertIn(item, out)


if __name__ == "__main__":
    unittest.main()
