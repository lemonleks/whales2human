"""Small checks for shifts, transition counts and the decision rule."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class Spacing(unittest.TestCase):
    def test_no_wrap_and_signed_local_shift(self):
        picks = ((0, 5000, 10000), (5144, 10145, 1391999))
        self.assertEqual(score.links(picks), [(5000, 5144)])
        self.assertEqual(score.links(picks, 48), [(5000, 5096), (10000, 10097)])

    def test_both_endpoints_required(self):
        pair = [(1000, 1040)]
        self.assertEqual(score.followed(pair, [(1480, 1520)], 480), set(pair))
        self.assertFalse(score.followed(pair, [(1480, 1521)], 480))

    def test_recover_both_kinds_and_lose_two(self):
        wide = ((1000, 11000, 21000),) * 2
        old = ((11000, 21000, 31000), (11200, 21000, 31000))
        new = ((1000, 11000),) * 2
        self.assertEqual(score.compare(wide, old, new, 0, 480),
                         score.Counts(2, 2, 0, 2, 2, 1, 1, 1, 1, 1, 1, 0))

    def test_proximity_is_not_transitive(self):
        wide, old, new = [((i,),) * 2 for i in (1000, 1480, 1960)]
        row = score.compare(wide, old, new, 0, 480)
        self.assertEqual((row.kept, row.displaced, row.outside_new), (1, 1, 1))

    def test_rotate_b_in_time_order_per_device(self):
        one = ((0,), (1000,))
        two = ((1000,), (2000,))
        three = ((2000,), (0,))
        data = {("g", 9): {"2": (two, one), "1": (one, one), "3": (three, three)},
                ("g", 11): {"4": (three, one), "5": (one, one)}}
        self.assertEqual(score.wrong_minutes(data)["g"],
                         {(9, "1"): (0, 0), (9, "2"): (0, 1), (9, "3"): (0, 0),
                          (11, "4"): (0, 0), (11, "5"): (1, 0)})

    def test_deployments_get_equal_weight(self):
        panel = {(9, "1"): (0, 2), (9, "2"): (0, 4), (11, "3"): (3, 1)}
        self.assertEqual(score.gain(panel), Fraction(1, 58))

    def test_decision(self):
        self.assertEqual(score.verdict([1, 1, 0, 1], [True]), "failed")
        self.assertEqual(score.verdict([1, 1, 1, 1], [True, False]), "unresolved")
        self.assertEqual(score.verdict([1, 1, 1, 1], [True]), "supported here")


if __name__ == "__main__":
    unittest.main()
