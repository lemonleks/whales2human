"""Small independent edge cases. No outside files or PR code."""
import sys
import unittest
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import guard
import score


def labels(word):
    return [score.Mark(Decimal(i), i+2, Decimal(".5"), letter, "1")
            for i, letter in enumerate(word)]


class Cases(unittest.TestCase):
    def test_only_first_opportunity(self):
        for word, expected in (("AAABABAB", "complete"), ("ABABA", "missing"),
                               ("ABABAB", "complete"), ("ABABAABABAB", "other"),
                               ("ABACAB", "none")):
            self.assertEqual(score.structure(labels(word)), expected)
        sample = labels("ABABAB")
        sample[-1] = sample[-1]._replace(bout="2")
        self.assertEqual(score.structure(sample), "missing")
        sample[2] = sample[2]._replace(bout="")
        self.assertEqual(score.structure(sample), "none")

    def test_time_boundaries(self):
        for t, lengths in (("0.010", [4]), ("0.499", [5]), ("0.5", [6]),
                           ("10", [6]), ("10.0001", [5])):
            seq = labels("ABABAB")
            seq[0] = seq[0]._replace(t=1-Decimal(t))
            self.assertEqual([len(s) for s in score.runs(seq, Counter())], lengths)

    def test_six_observations(self):
        t, c = score.make(300, 100, 0, True, False)
        u, external = score.make(300, 100, 0, True, True)
        self.assertEqual(t, (0, 800, 3000, 3800, 6100, 6900))
        self.assertEqual(u, t)
        self.assertEqual((score.sign(t, c), score.sign(u, external)), (1, 0))
        self.assertEqual(score.predictions(t[:-1]), (7500, 6900, 6800))

    def test_small_sign_test_by_listing(self):
        # At five through seven votes only a sweep passes. At eight, seven suffice.
        for n in range(9):
            count = Counter({1: F(1, 2), -1: F(1, 4), 0: F(1, 4)})
            wins = 0
            for seq in product((1, 1, -1, 0), repeat=n):
                yes, no = seq.count(1), seq.count(-1)
                wins += (yes >= 5 and not no) or (yes == 7 and no == 1)
            self.assertEqual(score.rate(n, count), (F(wins, 4**n), F(1, 4**n)))

    def test_exact_rates(self):
        # Compare integers before rounding, through the first crossing and beyond.
        for q in (F(0), F(1, 4), F(1, 2), F(1)):
            table = score.enumerate_worlds(q)[1]
            for mode in (("raw", "perfect", "miss20") if q == F(1, 2) else ("raw",)):
                tally = table[mode]
                f, c = (int(4*q), 0) if mode == "raw" else (0, 2)
                w = guard.weights(f, c, False, False) if mode != "perfect" else (1, 1, 6)
                for n, other in enumerate(check.tails(*w, 80)):
                    self.assertEqual(score.rate(n, tally), other)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    unittest.main()
