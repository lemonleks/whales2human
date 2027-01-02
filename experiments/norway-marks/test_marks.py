"""Boundary, recovery and decision examples that need no recordings."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class Norway(unittest.TestCase):
    def test_edges_before_rounding(self):
        rows = [dict(species="sperm whale", filename=score.WAV, channelIndex="1",
                     onset=a, offset=b) for a, b in
                [("4.999999", "5"), ("5", "5.00003125"), ("33.9", "34"),
                 ("34", "34.00009375"), ("265", "266")]]
        blocks, seen = score.annotations(rows)
        self.assertEqual(seen, 5)
        self.assertEqual(blocks[:2], [[(0, 2, 1)], [(0, 4, 3)]])
        self.assertEqual(sum(map(len, blocks)), 2)

    def test_circular_mask_and_exact_gap(self):
        # The first and last impulses are 120 samples apart across the edge.
        x = np.zeros(1200)
        x[[60, 260, 1140]] = [4, 2, 3]
        self.assertEqual(score.select(x, count=2, gap=200, edge=30), [36, 236])

    def test_cannot_fill(self):
        with self.assertRaises(ValueError):
            score.select(np.zeros(1200), count=1)

    def test_single_use_and_ties(self):
        boxes = [(10, 20, 0), (11, 19, 1), (9, 19, 3), (9, 19, 2)]
        self.assertEqual(score.hits(boxes, [15], 0), {2})
        self.assertEqual(score.hits(boxes, [19, 15, 20], 0), {2, 3, 0})

    def test_inclusive_tolerance_and_distinct_boxes(self):
        boxes = [(200, 230, 0), (12000, 12000, 1), (24000, 24001, 2), (36000, 36001, 3)]
        self.assertEqual(score.compare(boxes, ([104, 12096], [326, 12097, 24000]), 2),
                         (1, 1, 1, 1))

    def test_next_block_and_wrap(self):
        table = score.rows([[(n, n, n)] for n in (300, 600, 900)],
                           [([900], [300]), ([300], [600]), ([600], [900])])
        self.assertEqual(table[2], [(0, 0, 1, 0)] * 3)
        self.assertEqual(table["wrong"], [(0, 1, 0, 0)] * 3)

    def test_paired_difference_and_decision(self):
        yes = [(2, 2, 1, 0), (4, 1, 0, 1)]
        tie = [(1, 0, 0, 4), (0, 0, 0, 6)]
        data = {0: yes, 2: yes, 5: yes, "wrong": tie}
        self.assertEqual(score.paired(yes), Fraction(2, 11))
        self.assertEqual(score.decision(data), ("supported here", Fraction(1, 6), Fraction(1, 5)))
        self.assertEqual(score.decision({**data, 2: tie})[0], "failed")
        self.assertEqual(score.decision({**data, 5: tie})[0], "unresolved")
        self.assertEqual(score.decision({**data, 2: [yes[0], tie[1]]})[0], "unresolved")
        self.assertEqual(score.decision({**data, "wrong": yes})[0], "unresolved")


if __name__ == "__main__":
    unittest.main()
