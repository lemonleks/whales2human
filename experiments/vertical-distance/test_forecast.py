"""No recording data. Test decisions at the boundary and the memory contrast."""
import sys
import unittest
from collections import Counter
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import forecasts


def track(depths, angle):
    return {i: (z, 0, 3500, angle) for i, z in enumerate(depths)}


class Boundary(unittest.TestCase):
    def test_memory(self):
        tracks = {1: track([401, 403, 411], 350), 2: track([500]*3, 5)}
        issued = list(forecasts(tracks, 450, Counter()))
        self.assertEqual(len(issued), 4)
        # Fixed positive cue coefficient. The first issue has no follow-up.
        scores = [(m, 10+x[-1], 10+first) for b, m, choices in issued
                  for x, first in choices.values() if b == 2]
        self.assertEqual(scores, [(2, 12, 12), (3, 18, 12)])

    def test_boundary(self):
        tracks = {1: track([401, 403], 350), 2: track([500, 501], 5)}
        def first():
            return list(islice(forecasts(tracks, 450, Counter()), 2))
        expected = first()
        for t in tracks.values():
            for m in (2, 3, 4):
                t[m] = (800, 1, 3600, 0)
        self.assertEqual(first(), expected)
        tracks[1][0] = (401, 0, 3500, 351)
        self.assertEqual(first(), [])


if __name__ == "__main__":
    unittest.main()
