"""Tests using synthetic peak lists and the compact timing table."""

from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import links


class Transitions(unittest.TestCase):
    def test_inclusive_boundaries(self):
        old = ([1000], [1144])
        new = ([1480], [1624])
        self.assertEqual(links.classify(old, new, 480), (1, 0, 0, 0, 0))
        self.assertEqual(links.classify(old, new, 479), (0, 0, 0, 0, 1))

    def test_missing_sides(self):
        old = ([1000, 11000, 21000], [1000, 11000, 21000])
        new = ([11001, 40000, 61000], [1000, 41200, 58000])
        self.assertEqual(links.classify(old, new, 480), (0, 0, 1, 1, 1))

    def test_timing_loss_and_selection_gain_cancel(self):
        bands = {(3, 20): (5, [1000, 20000], [1144, 30000]),
                 (3, 12): (5, [1000, 40000], [1145, 40000])}
        row = links.transition(9, bands, 3, "fixed", 10)
        self.assertEqual(row, (0, 1, 0, 0, 0, 0, 0, 0, 1))
        self.assertEqual(links.net(row), (-1, 1))

    def test_local_clock_sign_and_no_wrap(self):
        bands = {(6, 20): (6, [1000], [1145]), (6, 12): (6, [1000], [1144])}
        self.assertEqual(links.transition(9, bands, 6, "fixed", 10)[5], 1)
        self.assertEqual(links.transition(9, bands, 6, "local", 10)[0], 1)
        self.assertEqual(links.nearby([0], [links.N - 1], 144), {})

    def test_deployments_receive_equal_weight(self):
        lost = (0, 0, 1, 0, 0, 0, 0, 0, 0)
        zero = (0,) * 9
        panel = {(9, "a"): lost, (11, "b"): zero, (11, "c"): zero}
        self.assertEqual(links.rates(panel), (Fraction(1, 58), 0))

    def test_majority_requires_a_drop_and_strict_lead(self):
        for s, t in ((1, 1), (0, -2), (1, 2)):
            self.assertEqual(links.verdict([links.margin(s, t)], [1]), "failed")
        self.assertEqual(links.verdict([1], [1, 0]), "unresolved")
        self.assertEqual(links.verdict([1], [1, 2]), "supported here")

    def test_replay(self):
        out = StringIO()
        with redirect_stdout(out):
            links.run()
        self.assertEqual(out.getvalue(), (links.HERE / "results.txt").read_text())


if __name__ == "__main__":
    unittest.main()
