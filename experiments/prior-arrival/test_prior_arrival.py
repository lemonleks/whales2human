"""Check the paired score without the source audio or earlier PR."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior_arrival as p


class Paired(unittest.TestCase):
    def test_previous_arrival_uses_fourth_block(self):
        # Miniature rates preserve the resampling ratio. Position 4 is
        # exactly on the 34 s boundary. Both reads must use the 31 s crop.
        history = ((31000, 32000, 33000, 34000),) * 4
        seen = []

        def read(wave, t):
            seen.append(t)
            return t

        links = SimpleNamespace(lead=SimpleNamespace(WAV="example.wav"),
                                block=lambda e: (e[0][-1] // 1000 - 5) // 29)
        ref = SimpleNamespace(links=links, F=480, BANDS=((30, 200), (60, 120)),
                              CHANNELS="BCDA", tick=lambda t: t * 12 // 25, local_peak=read)
        with patch.object(p.sf, "SoundFile") as audio:
            audio.return_value.__enter__.return_value.read.return_value = np.zeros((70000, 4))
            p.measure(Path("."), [history], ref)
        self.assertEqual(seen, [960, 960, 1440, 1440] * 4)

    def test_event_specific(self):
        self.assertEqual(p.counts([([-1] * 4, [1] * 4)]),
                         (3, 3, 0, 3, 0, 3, 0, 0, 0))

    def test_persistent_order(self):
        self.assertEqual(p.counts([([1] * 4, [1] * 4)]),
                         (3, 3, 3, 3, 3, 0, 0, 3, 0))

    def test_reverse_and_forward_differ(self):
        self.assertEqual(p.counts([([1, -1], [1, 1])], (1,)),
                         (1, 1, 0, 0, 1, 1, 0, 0, 0))

    def test_ties_never_earn_credit(self):
        self.assertEqual(p.counts([([0] * 4, [0] * 4)]),
                         (3, 0, 0, 0, 0, 0, 0, 0, 3))

    def test_opposite_changes_cancel(self):
        row = ([0, -1, 1, 1], [1, 1, -1, 1])
        self.assertEqual(p.counts([row]), (3, 2, 2, 0, 0, 1, 1, 1, 0))
        self.assertEqual(p.counts([row], (2,)), (1, 0, 1, 0, 0, 0, 1, 0, 0))

    def test_fixed_threshold_and_guards(self):
        self.assertEqual(p.decision(0, [1]), "failed")
        self.assertEqual(p.decision(Fraction(29, 297), [1]), "unresolved")
        self.assertEqual(p.decision(Fraction(30, 297), [1]), "supported here")
        for check in (0, -1, None):
            self.assertEqual(p.decision(Fraction(1, 10), [1, check]), "unresolved")


if __name__ == "__main__":
    unittest.main()
