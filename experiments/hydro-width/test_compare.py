"""Run with the pinned helper directory and no WAVs."""

from fractions import Fraction
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare


class Width(unittest.TestCase):
    def test_reference_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "score.py").write_text("raise RuntimeError")
            with self.assertRaises(ValueError):
                compare.reference(path)

    def test_equal_event(self):
        block = np.zeros(35 * base.F)
        t = np.arange(1440) / base.F
        for sec in range(3, 32):
            start = sec * base.F + 4800
            block[start:start + len(t)] = np.hanning(len(t)) * np.sin(2 * np.pi * 9000 * t)
        picks = compare.pick(base, block, 0)
        self.assertEqual(picks.shape, (5, 29))
        self.assertTrue(np.all(picks % base.F < 7200))

    def test_lower_and_upper_cutoffs(self):
        block = np.zeros(35 * base.F)
        t = np.arange(1440) / base.F
        for sec in range(3, 32):
            for shift, tone, amp in [(0, 9000, 1), (4800, 4000 if sec % 2 else 16000, 2)]:
                start = sec * base.F + 4800 + shift
                block[start:start + len(t)] = amp * np.hanning(len(t)) * np.sin(2 * np.pi * tone * t)
        picks = compare.pick(base, block, 0)
        self.assertEqual((picks % base.F > 7200).sum(axis=1).tolist(), [0, 29, 15, 14, 29])

    def test_contrast_signs(self):
        self.assertEqual(compare.edges([12, 7, 9, 11, 0]), (3, 4, 2, 1))
        self.assertEqual(compare.direction([1, 2]), "positive")
        self.assertEqual(compare.direction([-2, -1]), "negative")
        for values in ([0, 1], [-1, 2]):
            self.assertEqual(compare.direction(values), "mixed or tied")

    def test_omission_reweights_within_deployment(self):
        unit = np.ones((3, 5), dtype=int)
        groups = [dict(a=unit, b=3 * unit), dict(c=5 * unit, d=5 * unit, e=5 * unit)]
        self.assertEqual(compare.weighted(groups)[0, 1], Fraction(7, 2))
        self.assertEqual(compare.weighted(groups, omit="a")[0, 1], 4)

    def test_secondary_controls_cannot_rescue_a_loss(self):
        self.assertEqual(base.decision([1, 2], [5, 1], [0, 0], [2], [1, 1]), "failed")
        self.assertEqual(base.decision([3, 2], [2, 2], [0, 0], [2], [1, 1]), "unresolved")


if __name__ == "__main__":
    base, _ = compare.reference(Path(sys.argv.pop(1)))
    unittest.main()
