"""Small synthetic cases with the original #5483 matcher, no audio needed."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import norway_offsets as o

hits = None


class Timing(unittest.TestCase):
    def setUp(self):
        if hits is None:
            self.skipTest("pass the pinned #5483 scorer as in the replay")

    def test_half_tick(self):
        box = [(1000, 1001, 4)]
        self.assertEqual(o.assigned(box, [904], hits, True), {})
        self.assertEqual(o.assigned(box, [905], hits, True), {4: 905})
        self.assertEqual(o.assigned(box, [1097], hits, True), {})

    def test_width_allows_more_than_four_ms(self):
        data, widths = o.analyze([(1000, 1002, 3)], [[1098], [904]], hits)
        self.assertEqual(widths, [2])
        self.assertEqual(data, {"main": {3: (1098, 904)}, "locked": {}, "midpoint": {}})

    def test_exact_four_ms(self):
        data, _ = o.analyze([(999, 1001, 0)], [[1096], [904]], hits)
        self.assertTrue(all(row == {0: (1096, 904)} for row in data.values()))

    def test_midpoint_can_change_row(self):
        # The first interval ends first, the second has an earlier midpoint.
        data, _ = o.analyze([(1000, 1010, 1), (970, 1020, 2)], [[1000], [1001]], hits)
        self.assertEqual(data["main"], {1: (1000, 1001)})
        self.assertEqual(data["locked"], data["main"])
        self.assertEqual(data["midpoint"], {2: (1000, 1001)})

    def test_one_use(self):
        boxes = [(900, 12000, 1), (1000, 12000, 2)]
        self.assertEqual(o.assigned(boxes, [11000, 1000], hits), {1: 1000, 2: 11000})


class Summary(unittest.TestCase):
    def test_turnover_preserves_block(self):
        old = {(0, 5): (5, 8), (1, 6): (5, 8), (2, 7): (9, 10)}
        new = {(0, 5): (5, 8), (1, 2): (5, 8), (2, 7): (8, 10)}
        self.assertEqual(o.changes(old, new), (1, 1, 1, 1, 1))

    def test_direction_and_ties(self):
        self.assertEqual(o.share([-2, -1, 0, 1]), 0.5)
        self.assertEqual(o.share([-2, -1, 0, 1], 1), 0.25)
        self.assertIsNone(o.share([]))

    def test_majority(self):
        self.assertEqual(o.decision(0.5, [1]), "failed")
        self.assertEqual(o.decision(70 / 139, [0.5]), "unresolved")
        self.assertEqual(o.decision(1, [None]), "unresolved")
        self.assertEqual(o.decision(70 / 139, [0.51]), "supported here")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("pass the pinned #5483 scorer as in the replay")
    hits = o.previous(Path(sys.argv.pop(1))).hits
    unittest.main()
