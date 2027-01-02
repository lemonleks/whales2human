"""Synthetic contrasts and guards for the receiver-order diagnostic."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import receiver_sign as r


def event(second):
    return tuple(tuple((second + k) * 100000 + c for k in range(-3, 1)) for c in range(4))


EARLY = (10, 8)
LATE = (8, 10)
TIE = (8, 8)


class Order(unittest.TestCase):
    def test_tick_and_search_edges(self):
        self.assertEqual([r.tick(t) for t in (1, 2, 3)], [0, 1, 1])
        for i in (0, 240):
            x = np.zeros(241)
            x[i] = 1
            self.assertEqual(r.local_peak(x, 120), 24 if i == 0 else 216)
        self.assertEqual(r.local_peak(np.ones(241), 120), 24)
        with self.assertRaises(ValueError):
            r.local_peak(np.zeros(241), 120)

    def test_exact_comparison_near_tie(self):
        x = np.ones(241)
        x[-1] = 1 + 1e-14
        self.assertEqual(r.local_peak(x, 120), 216)

    def test_zero_earns_nothing(self):
        picks = {event(8): [TIE] * 4, event(9): [LATE, LATE, EARLY, TIE]}
        self.assertEqual(r.scores(picks), (Fraction(1, 6), 0))
        self.assertEqual(r.signs([EARLY, (1, 2), TIE, LATE], 1), (-1, 0, 0, 1))

    def test_aligned_and_reversed(self):
        picks = {event(8): [EARLY] * 4, event(9): [LATE] * 4}
        self.assertEqual(r.scores(picks), (1, 0))
        picks[event(8)][1] = LATE
        picks[event(9)][1] = EARLY
        self.assertEqual(r.scores(picks, (1,)), (0, 1))

    def test_event_weights_and_block_boundaries(self):
        picks = {event(t): [EARLY] * 4 for t in (8, 9, 10, 34)}
        picks[event(35)] = [LATE] * 4
        self.assertEqual(r.scores(picks), (1, Fraction(3, 5)))
        with self.assertRaises(ValueError):
            r.scores({event(8): [EARLY] * 4})

    def test_greedy_omits_new_singletons(self):
        events = [event(t) for t in (8, 9, 12, 37, 38)]
        self.assertEqual(r.disjoint(events[::-1]), [event(8), event(12)])
        self.assertIsNone(r.scores({}))

    def test_verdict(self):
        self.assertEqual(r.verdict(0, [1]), "failed")
        self.assertEqual(r.verdict(Fraction(1, 10), [1]), "supported here")
        for checks in ([0], [None]):
            self.assertEqual(r.verdict(1, checks), "unresolved")
        self.assertEqual(r.verdict(Fraction(9, 100), [1]), "unresolved")


if __name__ == "__main__":
    unittest.main()
