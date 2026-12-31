"""Controls for the two source exclusions added after independent review."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from minute import File, predict
from source_control import exclude, retained, score_panel


class SourceExclusions(unittest.TestCase):
    def setUp(self):
        key = ("unit", "20200101T000000Z")
        self.model = (1, {"A": 2, "peers": 3})
        data = {1: {i: {"depth": str(10 * i)} for i in range(1, 8)}}
        self.files = {key: File(180, True, {}, data)}
        self.rows = []
        for track, ids, y in [(1, [2, 3, 4, 5], 10), (2, [1, 3, 5], 20),
                              (3, [1, 6], None), (4, [1], 40)]:
            row = dict(file=key, day="20200101", block="20200101", m=1, track=track,
                       ids=ids, peers=len(ids), A=10 * sum(ids) / len(ids), H=0, y=y)
            self.rows.append(dict(row, P=predict(self.model, row)))

    def test_drop_before_screen_and_do_not_recount_neighbours(self):
        updated = exclude(self.rows, self.files, self.model, "graded")
        a, b = retained(updated)
        # 4 has no external source but must remain excluded from 1's mean.
        self.assertEqual((a["outside"], b["outside"]), (40, 40))
        self.assertEqual((a["changed"], b["changed"]), (93, 90))
        self.assertEqual(a["P"], self.rows[0]["P"])
        self.assertEqual(a["A"], 35)
        self.assertEqual(a["H"], 0)
        summary = score_panel([a, b], self.model)
        self.assertEqual(summary["varying"], 0)
        self.assertEqual(summary["direct"]["pct"], 0)
        self.assertAlmostEqual(summary["restricted"]["pct"], summary["refit"]["pct"])

    def test_issued_mask_works_before_outcomes_and_excludes_missing_target(self):
        blind = [{k: v for k, v in r.items() if k != "y"} for r in self.rows]
        early = exclude(blind, self.files, self.model, "issued")
        self.assertEqual([(r["track"], r["outside"]) for r in early],
                         [(1, 50), (2, 50), (3, 60)])
        for label in [None, 100]:
            self.rows[2]["y"] = label
            actual = exclude(self.rows, self.files, self.model, "issued")
            self.assertEqual([r["changed"] for r in actual], [r["changed"] for r in early])
            self.assertEqual(len(retained(actual)), 2 if label is None else 3)

    def test_within_denominator_and_direction(self):
        a, b = [dict(r, P=0, outside=r["y"] / 2, changed=r["y"] / 2)
                for r in self.rows[:2]]
        panel = score_panel([a, b], (0, {"A": 1}))
        self.assertEqual(panel["varying"], 1)
        self.assertEqual(panel["restricted"]["pct"], -75)
        self.assertEqual(panel["difference"]["pct"], 75)
        self.assertEqual(panel["refit"]["pct"], 0)
        self.assertEqual(panel["direct"]["pct"], -75)
        self.assertEqual(panel["gain_restricted"]["pct"], 75)

    def test_no_pair_across_minutes_or_recorders(self):
        a, b, c, _ = self.rows
        other = dict(b, file=("another", b["file"][1]))
        self.assertFalse(retained([a, dict(b, m=2), other, c]))
        self.assertEqual(retained([a, b, c, other]), [a, b])
        with self.assertRaises(ValueError):
            exclude(self.rows, self.files, self.model, "all")


if __name__ == "__main__":
    unittest.main()
