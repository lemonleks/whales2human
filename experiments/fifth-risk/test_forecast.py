"""Synthetic tests of scope, prefix isolation, grouping and falsification."""
from decimal import Decimal as D
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from periods import Row
from remote import first_views
from cases import prefix, eligible, Case
from forecast import train, score
from rotate import contrast


def create(ms=70, sensor="a", day="A", extra=0):
    gaps = [220, 220, ms, 115] + [75]*extra
    return Row(day, sensor, sensor+str(ms), tuple(D(x)/1000 for x in gaps))


class Rules(unittest.TestCase):
    def test_exact_thresholds(self):
        self.assertEqual(prefix(*map(D, [".22", ".22", ".015", ".13"])), (True, False))
        self.assertEqual(prefix(*map(D, [".225", ".225", ".15", ".129"])), (False, True))
        for v in (".014999", ".16"):
            self.assertIsNone(prefix(D(1), D(1), D(v), D(1)))
        self.assertIsNone(prefix(D(".219999"), D(1), D(".08"), D(1)))

    def test_tail_independence(self):
        a, b = eligible([create(), create(extra=2)])
        self.assertEqual((a.sharp, a.quick), (b.sharp, b.quick))
        self.assertFalse(a.seven)
        self.assertTrue(b.seven)
        self.assertFalse(eligible([Row("A", "B", "x", create().gaps[:3])]))

    def test_two_ms_and_scope(self):
        rows = [create(), create(72), create(72, "b"), create(72, "c", "B")]
        self.assertEqual(first_views(rows, "local"), [rows[0], rows[-1]])
        self.assertEqual(first_views(rows, "train"), [rows[0], rows[1], rows[-1]])

    def test_disputed_boundaries_are_not_merged(self):
        a = create()
        b = create(extra=2, sensor="b")
        self.assertEqual(first_views([a, b], "train"), [a, b])

    def test_empty_fit_and_laplace(self):
        self.assertEqual(train([])[True, True], (0.5, 0.5))
        fit = train(eligible([create()]))
        self.assertEqual(fit[True, False], (1/3, 0.5))
        with self.assertRaises(ValueError):
            score(fit, [])

    def test_equal_block_weight(self):
        fit = {(True, True): (0.0, 1.0)}
        rows = eligible([create(extra=2)] + [create(day="B")]*3)
        self.assertEqual(score(fit, rows)[2], 0.0)
        self.assertEqual(score(fit, rows, pooled=True)[2], -0.5)

    def test_rotated_adversary(self):
        fit = {(False, False): (0.5, 0.0), (False, True): (0.5, 1.0)}
        rows = [Case("A", "1", False, False, False), Case("A", "2", False, True, True)]
        self.assertEqual(contrast(fit, rows), (1, 1, 2, 1.0))
        self.assertEqual(contrast(fit, rows[:1]), (0, 1, 0, 0.0))


if __name__ == "__main__":
    unittest.main()
