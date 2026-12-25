"""Synthetic links, collisions and query masking. No field data."""
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE / "run.py"))
c = runpy.run_path(str(HERE / "check.py"))


class Tests(unittest.TestCase):
    def setUp(self):
        self.stamps = {1: set(range(16)), 2: set(range(16, 24)), 3: set(range(8))}

    def test_minimum_in_both_lists(self):
        find = lambda: r["links"]([1, 2], [3], self.stamps)
        self.assertEqual(find(), [(1, 3)])
        self.stamps[1].add(30)
        self.assertFalse(find())
        self.stamps[1].remove(30)
        self.stamps[3].remove(0)
        self.assertFalse(find())

    def test_competing_links(self):
        self.stamps[2].update({0, 1})
        self.assertEqual(r["links"]([1, 2], [3], self.stamps), [(1, 3)])
        self.stamps[2].add(2)
        self.assertFalse(r["links"]([1, 2], [3], self.stamps))
        self.assertFalse(r["links"]([3], [2, 1], self.stamps))

    def test_rotation(self):
        # With two disjoint blocks of eight, only the half-turn moves the full set.
        sets = {1: set(range(8)), 2: set(range(8, 16)), 3: set(range(8))}
        self.assertEqual(r["control"]([1, 2], [3], sets, {1: [2], 2: [1], 3: []}),
                         Fraction(1, 15))

    def test_query_is_hidden_during_selection(self):
        z = {1: dict(site="A", A=6200, way=359), 2: dict(site="A", A=6300, way=2),
             3: dict(site="B", B=6200, way=80)}
        first = r["rivals"](1, [1, 2], z, self.stamps)
        self.assertEqual(first, (5, [2]))
        z[3]["B"], z[1]["B"] = None, 6300
        self.assertEqual(r["rivals"](1, [1, 2], z, self.stamps), first)
        self.assertEqual(r["links"]([1, 2], [3], self.stamps), [(1, 3)])

    def test_choice_ties_and_abstentions(self):
        for q in (None, 0, 10, 15, 17, 30):
            for i in (10, 20, 25):
                for j in (10, 20, 25):
                    self.assertEqual(r["judge"](q, i, j), c["pick"](q, i, j))
        self.assertEqual(r["judge"](15, 10, 20), "T")
        self.assertEqual(r["judge"](None, 10, 20), "-")

    def test_separated_windows(self):
        extra = runpy.run_path(str(HERE / "extra.py"))
        times = {4999, 5000, 6000, 7100, 8300, 9600, 25000,
                 34999, 35000, 37000, 39100, 41300, 43600, 55000}
        train = dict(site="A", channels={"A1": times})
        self.assertEqual(extra["windows"](train), [1150, 2150])
        times.remove(5000)
        self.assertIsNone(extra["windows"](train))


if __name__ == "__main__":
    unittest.main()
