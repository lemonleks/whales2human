"""Offline tests of tools/coda_rows.py on made-up rows: python3 -I tools/test_coda_rows.py"""
import csv
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coda_rows import MENDED, PAIRS, audit, day, load, mark_copies, mark_joined, overlapping, shared_click, usable  # noqa: E402

FIELDS = ["Tag", "TsTo", "guy_coda_type", "Focal", "nClicks", "Unit", "Date", "Bout", "Whale"] + [f"ICI{k}" for k in range(1, 41)]


def table(*rows):
    f = io.StringIO()
    w = csv.DictWriter(f, FIELDS, restval="0.0")
    w.writeheader()
    for tag, start, focal, whale, *gaps in rows:
        w.writerow({"Tag": tag, "TsTo": start, "guy_coda_type": "x", "Focal": focal, "nClicks": len(gaps) + 1, "Unit": "A",
                    "Date": "02-03-2015", "Bout": 1, "Whale": whale, **{f"ICI{k}": g for k, g in enumerate(gaps, 1)}})
    return load("", f.getvalue())


class Rows(unittest.TestCase):
    def test_one_day_has_one_name(self):
        self.assertEqual({day("02-מרץ-2015"), day("02-03-2015"), day("02/03/2015")}, {"2015-03-02"})
        self.assertEqual(day("12-מאי-2016"), "2016-05-12")

    def test_an_empty_role_is_not_another_whale(self):
        a, b, c = table(("t", 1, "", 2, .2, .2), ("t", 5, "0.0", 2, .2, .2), ("t", 9, "1.0", 1, .2, .2))
        self.assertEqual([a["role"], b["role"], c["role"]], [None, "other", "wearer"])
        self.assertEqual([r["line"] for r in usable([a, b, c])], [3, 4])
        self.assertEqual(len(usable([a, b, c], roles=False)), 3)

    def test_a_zero_between_gaps_is_marked(self):
        a, b, c = table(("t", 1, "1.0", 1, .2, 0, .2), ("t", 5, "1.0", 1, .2, .002), ("t", 9, "1.0", 1, .2, .2))
        self.assertEqual([("zero gap" in r["faults"]) for r in (a, b, c)], [True, True, False])

    def test_a_row_with_two_codas_is_left_out(self):
        rows = table(*[("t", 10 * k, "1.0", 1, .2, .2) for k in range(3)])
        mark_joined(rows, [{"line": "3", "clicks": "6 7"}, {"line": "4", "clicks": "3"}])
        self.assertEqual([("joined codas" in r["faults"]) for r in rows], [False, True, False])
        self.assertEqual([r["line"] for r in usable(rows)], [2, 4])
        self.assertEqual([r["line"] for r in usable(rows, once=False, roles=False)], [2, 4])

    def test_the_list_of_joined_codas_is_where_the_loader_looks(self):
        with open(MENDED, encoding="utf-8", newline="") as f:
            self.assertEqual(sum(len(m["clicks"].split()) > 1 for m in csv.DictReader(f)), 24)

    def test_after_the_tag_came_off_the_caller_is_not_known(self):
        rows = table(("sw106a", 30600, "1.0", 1, .2, .2), ("sw106a", 30700, "1.0", 1, .2, .2), ("sw106b", 30700, "1.0", 1, .2, .2))
        self.assertEqual([r["line"] for r in usable(rows)], [2, 4])
        self.assertEqual(len(usable(rows, roles=False)), 3)

    def test_a_shared_click_needs_one_tag_and_one_ms(self):
        a, b, c, d = table(("t", 1, "1.0", 1, .2, .2), ("t", 1.1, "0.0", 2, .1005, .3), ("t", 1.1, "0.0", 2, .12, .3), ("u", 1.1, "0.0", 2, .1005, .3))
        self.assertTrue(shared_click(a, b))
        self.assertFalse(shared_click(a, c))
        self.assertFalse(shared_click(a, d))

    def test_a_long_coda_overlaps_more_than_its_neighbour(self):
        rows = table(("t", 1, "1.0", 1, 2, 2), ("t", 2, "0.0", 2, .1, .1), ("t", 3, "0.0", 3, .1, .1), ("t", 9, "0.0", 2, .1, .1))
        self.assertEqual([(a["line"], b["line"]) for a, b in overlapping(rows)], [(2, 3), (2, 4)])

    def test_the_audit_counts_cases_and_codas(self):
        rows = table(("t", 1, "1.0", 1, .2, .2), ("t", 1.1, "", 2, .1005, .3), ("u", 3, "1.0", 1, .2, .2))
        rows[0]["copy_of"], rows[2]["copy_of"] = [4], [2]
        n, days, found = audit(rows, [[2, 3], [4]])
        found = {name: k for name, k, _ in found}
        self.assertEqual((n, days), (2, 1))
        self.assertEqual((found["repeated coda"], found["no role"], found["shared click"], found["same coda"]), (1, 1, 1, 0))

    def linked(self, *cases):
        """The audit of real line numbers of S19A, with the real links of T-3074 and made-up rows"""
        rows = table(*[("t", 10 * k, "1.0", 1, .2, .2) for k in range(5)])
        for r, line in zip(rows, (1328, 1331, 1455, 1458, 1469)):
            r["line"] = line
        with open(PAIRS, encoding="utf-8", newline="") as f:
            mark_copies(rows, csv.DictReader(f))
        return {name: k for name, k, _ in audit(rows, cases)[2]}

    def test_one_coda_on_three_tags_is_one_coda_with_two_extra_rows(self):
        found = self.linked([1328], [1455], [1469])
        self.assertEqual((found["repeated coda"], found["extra rows"], found["full links"], found["partial links"]), (1, 2, 3, 0))

    def test_a_partial_link_is_not_the_same_coda(self):
        found = self.linked([1331], [1458])
        self.assertEqual((found["repeated coda"], found["extra rows"], found["full links"], found["partial links"]), (0, 0, 0, 1))
        found = self.linked([1331, 1458])
        self.assertEqual((found["same coda"], found["part of other"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
