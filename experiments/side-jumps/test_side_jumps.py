"""Known lags, admissible alternatives and adversarial missingness."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import side_jumps as j


def observed(*v):
    return v, [{lag} for lag in v]


class Delays(unittest.TestCase):
    def test_wave(self):
        rng = np.random.default_rng(19)
        x = rng.normal(0, .001, (3, 8000))
        pulse = rng.normal(size=100)
        for channel, lag in zip(x, (0, 13, -11)):
            channel[3950+lag:4050+lag] += pulse
        self.assertEqual(j.measure(x)[0], (13, -11, -24))
        x[0] = 0
        self.assertIsNone(j.measure(x))
        x[0] = np.nan
        self.assertIsNone(j.measure(x))

    def test_rivals_and_gate(self):
        s = np.zeros((3, 91))
        s[:, 45] = .60
        s[0, 46] = .55
        s[0, 50] = .59  # good correlation but violates closure
        self.assertEqual(j.choose(s)[1], [{0, 1}, {0}, {0}])
        s[2, 44] = .60
        self.assertEqual(j.choose(s)[0], (0, 0, -1))
        s[0, 74] = .61
        self.assertIsNone(j.choose(s))  # do not fall back to the in-range lag

    def test_steps(self):
        a = observed(0, 0, 0)
        b = ((13, 13, 0), [{11, 13}, {11, 13}, {0}])
        self.assertEqual(j.step(a, b), (13, 13, 11, 13))
        self.assertEqual(j.step(None, b), (0, 56, 0, 56))
        def lag(n):
            return (n,) * 4
        rows = [[lag(0), lag(0), lag(0)] for _ in range(4)]
        rows[0] = [lag(1), lag(4), lag(17)]
        self.assertEqual(j.excess(rows), lag(13))
        rows[1][2] = lag(5)
        self.assertEqual(j.excess(rows), lag(12))
        rows[1][2] = lag(17)
        self.assertEqual(j.excess(rows), lag(0))
        rows[1][2] = (0, 56, 0, 56)
        # Buoy 1 can score at worst 0 - 17 and at best 56 - 17.
        self.assertEqual(j.excess(rows), (-17, 39, -17, 39))

    def test_block_weights(self):
        case = j.History("excluded", 5, [], (13, 13, 10, 13))
        control = j.History("feasible", 5, [], (0, 0, 0, 0))
        rows = [case, control, control, case._replace(group="open"),
                case._replace(block=34), case._replace(group="feasible", block=34),
                control._replace(block=92)]
        diff = j.blocks(rows)
        self.assertEqual(j.average(diff), (Fraction(1, 2), Fraction(1, 2)))
        self.assertEqual(j.average(diff, 5), (0, 0))
        self.assertEqual(j.average(j.blocks(rows, 13, 2))[0], Fraction(-1, 2))
        self.assertEqual(j.decision(1, diff, diff), "unresolved")
        self.assertEqual(j.decision(2, diff, diff), "unresolved")
        tie = {5: (0, 0), 34: (0, 0)}
        yes = {5: (1, 1), 34: (1, 1)}
        self.assertEqual(j.decision(1, tie, tie), "unresolved")
        self.assertEqual(j.decision(2, tie, tie), "failed")
        self.assertEqual(j.decision(2, yes, yes), "supported here")
        self.assertEqual(j.decision(2, yes, tie), "unresolved")


if __name__ == "__main__":
    unittest.main()
