"""Tiny transfer checks. No recordings or network needed."""

from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class Sheet:
    def __init__(self, rows):
        self.data = [score.HEADERS] + rows
        self.nrows = len(self.data)

    def row_values(self, i):
        return self.data[i]


class Transfer(unittest.TestCase):
    def test_blank_roles_and_duplicates(self):
        sheet = Sheet([[2, "", "", "", 5.2, 5.4], [""] * 6, [1, "", "", "", 5.4, ""]])
        self.assertEqual(score.marks(sheet), ([Decimal("5.2"), Decimal("5.4")], 3))

    def test_sheet_order_for_distinct_points_on_one_tick(self):
        sheet = Sheet([[1, "", "", "", 6.000001], [1, "", "", "", 6.0]])
        points, _ = score.marks(sheet)
        self.assertEqual(points[0], Decimal("6.000001"))
        self.assertEqual(score.pooled(points), {Decimal("6.0")})

    def test_next_block_across_files(self):
        class Picker:
            @staticmethod
            def hits(boxes, picks, margin):
                return set()

            @staticmethod
            def compare(boxes, picks, ms):
                return boxes[0][0], picks[0][0], ms

        blocks = [score.Block(name, [(i, i, i)], [[i], [i]], set(), {i})
                  for name, i in zip(["a", "b", "b"], [1, 2, 3])]
        rotated = score.evaluate(Picker, blocks)["wrong"]
        self.assertEqual(rotated, [(1, 2, 2), (2, 3, 2), (3, 1, 2)])

    def test_bad_arrivals(self):
        for count, times in [(2, [5.2]), (1, [5.2, 5.4]), (2, [5.2, 5.1]), (1, [float("nan")])]:
            with self.assertRaises(ValueError):
                score.marks(Sheet([[count, "", "", "", *times]]))

    def test_full_context(self):
        self.assertEqual(list(score.starts(37 * score.NATIVE - 1)), [])
        self.assertEqual(list(score.starts(37 * score.NATIVE)), [5])
        self.assertEqual(list(score.starts(66 * score.NATIVE)), [5, 34])

    def test_pool_against_last_retained(self):
        points = list(map(Decimal, ["5", "5.0004", "5.0005", "5.0009"]))
        self.assertEqual(score.pooled(points), {points[0], points[2]})

    def test_clipped_match_is_not_reassigned(self):
        class Picker:
            @staticmethod
            def hits(boxes, picks, margin):
                return {boxes[0][2]} if picks else set()

        b = score.Block("a", [(500, 500, 1), (501, 501, 2)], [[500], []], {1}, {1})
        self.assertEqual(score.counts(Picker, b, "unclipped"), (0, 0, 0, 1))

    def test_point_weighting_and_file_omission(self):
        rows = [(1, 1, 0, 0), (0, 0, 2, 0), (0, 0, 2, 4)]
        self.assertEqual(score.delta(rows), Fraction(3, 10))
        self.assertEqual(score.deletions(rows, ["a", "a", "b"]), [Fraction(1, 3), Fraction(1, 4)])

    def test_both_dates_and_all_checks(self):
        self.assertEqual(score.verdict([1, 0], [True]), "failed")
        self.assertEqual(score.verdict([1, 1], [True, False]), "unresolved")
        self.assertEqual(score.verdict([1, 1], [True]), "supported here")


if __name__ == "__main__":
    unittest.main()
