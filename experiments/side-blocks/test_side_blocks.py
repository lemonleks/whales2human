"""Small deterministic tests independent of the Norway recordings."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from side_blocks import MARGIN, average, contrast, decision, fourth, match, membership, score


class BlockTests(unittest.TestCase):
    def test_shared_and_open_keys_are_never_controls(self):
        a, b, c, d = [("A", 500000 + i*10000) for i in range(4)]
        groups = membership({0: [a, b], 1: [b, c, d], 2: [d]}, ["excluded", "feasible", "open"])
        self.assertEqual(groups, {a: "X", b: "XF", c: "F", d: "FO"})
        self.assertEqual(match(groups, groups, False), {("A", 5): [(a, c)]})
        self.assertEqual(match([a, b, d], groups, False), {})

    def test_fourth_keeps_shared_membership(self):
        a = [(b, t) for b in "BCDA" for t in range(4)]
        b = [(k, t+3) for k, t in a]
        rows = {0: a, 1: b}
        labels = membership(rows, ["excluded", "feasible"])
        ends = fourth(rows)
        self.assertEqual(ends[0], [(k, 3) for k in "BCDA"])
        self.assertEqual(ends[1], [(k, 6) for k in "BCDA"])
        self.assertEqual({labels[k] for k in ends[0]}, {"XF"})
        with self.assertRaises(ValueError):
            fourth({0: a[:-1]})

    def test_block_edge_and_greedy_tie(self):
        x, y = ("B", 510000), ("B", 526000)
        a, b = ("B", 502000), ("B", 518000)
        groups = {x: "X", y: "X", a: "F", b: "F", ("B", 499999): "F",
                  ("B", 510001): "F", ("D", 502000): "F"}
        pairs = match(groups, groups, False)["B", 5]
        self.assertEqual(set(pairs), {(x, a), (x, b), (y, a), (y, b), (y, ("B", 510001))})
        self.assertEqual(match(groups, groups, True)["B", 5], [(x, a), (y, b)])

    def test_switch_of_limiting_sensor(self):
        x = np.array([[2., 8., 8.], [0., 0., 0.]])
        f = np.array([[8., 4., 8.], [0., 2., 0.]])
        np.testing.assert_allclose(contrast(x, f), [2/3, -2/3, 1, -1])

    def test_equal_x_and_block_weights(self):
        levels = {i: np.array([[p]*3, [0.]*3]) for i, p in enumerate((1., 4., 5., 7.))}
        cell = score([(0, 2), (0, 3), (1, 2)], levels)
        np.testing.assert_allclose(cell, [3., 0., 3., 0.])
        rows = {("A", 5): cell, ("B", 5): cell*3, ("A", 34): cell*4}
        np.testing.assert_allclose(average(rows), cell*3)
        np.testing.assert_allclose(average(rows, omit_buoy="A"), cell*3)
        np.testing.assert_allclose(average(rows, omit_block=34), cell*2)
        self.assertIsNone(average({}))

    def test_coverage_margin_and_signs(self):
        self.assertEqual(decision(None, [], 2, 3, 9), "limited overlap")
        self.assertEqual(decision([4, 0], [], 3, 3, 4), "limited overlap")
        self.assertEqual(decision([MARGIN, 1], [[2, 1]], 3, 3, 5), "centre")
        self.assertEqual(decision([1, 4], [[-1, 2]], 3, 3, 5), "background")
        self.assertEqual(decision([4, 0], [[1, -1]], 3, 3, 5), "unresolved")
        self.assertEqual(decision([4, 0], [[1, 1]], 3, 3, 5), "unresolved")
        self.assertEqual(decision([3, 0], [[1, 0]], 3, 3, 5), "unresolved")


if __name__ == "__main__":
    unittest.main()
