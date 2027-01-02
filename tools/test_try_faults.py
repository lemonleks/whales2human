"""Offline tests of tools/try_faults.py with an invented table and small programs: python3 -I tools/test_try_faults.py

They start programs of a few lines in a temporary folder. The real table is not needed. What they cannot show without it stands in tools/try-faults.md."""
import collections
import contextlib
import csv
import hashlib
import io
import json
import os
import socket
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import answer_faults  # noqa: E402
import try_faults as t  # noqa: E402

RERUN, LINKS = t.module("tools/rerun.py"), t.module("experiments/s19a-rows/links.py")
FIELDS = ["Tag", "TsTo", "Date", "TagOnTime", "Bout", "Whale", "Focal", "IDN", "nClicks", "Duration", "guy_coda_type", "codaNUM2018", "past_codas", "codas_history",
          "CI", "CB", *LINKS.KINDS, "pair_category", *(f"ICI{k}" for k in range(1, 41)), *(f"IPI{k}" for k in range(1, 41))]


def invented():
    """Eight codas on two tags, with the columns that point from one to the next"""
    rows = [dict.fromkeys(FIELDS, "0") | dict(Tag=tag, TsTo=f"{start:.7f}", Date=day, TagOnTime="10:00:00", Bout=bout, Whale=whale, Focal="1.0" if whale == "1" else "0.0",
                                             IDN="5" if whale == "1" else "0", nClicks="3", Duration="0.5", ICI1="0.2", ICI2="0.3", IPI1=f"{k}.5")
            for k, (tag, start, day, bout, whale) in enumerate((("sw078a", 10, "19-מרץ-2015", "1", "1"), ("sw078a", 12, "19-מרץ-2015", "1", "2"),
                                                               ("sw078a", 15, "19-מרץ-2015", "1", "1"), ("sw078a", 90, "19-03-2015", "2", "2"),
                                                               ("sw078a", 93, "19-03-2015", "2", "3"), ("sw061b", 5, "02-03-2015", "1", "1"),
                                                               ("sw061b", 8, "02-03-2015", "1", "2"), ("sw061b", 9, "02-03-2015", "1", "3")))]
    for r, new in zip(rows, LINKS.links(rows)):
        r.update({k: str(v) for k, v in new.items()})
    f = io.StringIO()
    w = csv.DictWriter(f, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode("utf-8")


def unread(rows):
    """a repair that changes only what no program here reads"""
    rows[0]["IPI40"] = "1"


def numbered(rows):
    return [dict(r) | {"#": n, "from": n} for n, r in enumerate(rows, 2)]


class Folder(unittest.TestCase):
    def setUp(self):
        hold = tempfile.TemporaryDirectory()
        self.addCleanup(hold.cleanup)
        self.home = Path(hold.name).resolve()
        self.table, self.work = self.home / "S19A.csv", self.home / "work"
        self.table.write_bytes(invented())
        self.work.mkdir()

    def program(self, text):
        path = self.home / "program.py"
        path.write_text("import csv, hashlib, os, sys\nfrom pathlib import Path\n" + text, encoding="utf-8")
        return str(path)

    def runs(self, text, *arguments, limit=30):
        return t.Runs([self.program(text), str(self.table), *map(str, arguments)], self.work, limit)


class TheCopy(Folder):
    def test_a_repair_that_leaves_the_table_as_it_is_is_none(self):
        """Without this a repair that finds none of its rows any more would settle its fault for every program"""
        with self.assertRaisesRegex(ValueError, "a fault of its own"):
            t.Table([str(self.table)]).write([lambda rows: None], self.work)

    def test_without_a_change_it_is_the_table(self):
        swap, hashes = t.Table([str(self.table)]).write([], self.work)
        self.assertEqual(Path(swap[str(self.table)]).read_bytes(), self.table.read_bytes())
        self.assertEqual(list(swap), [str(self.table)])
        self.assertTrue(all(a == b for a, b in hashes.items()))

    def test_only_the_changed_rows_have_another_text(self):
        swap, _ = t.Table([str(self.table)]).write([t.two_dates], self.work)
        old, new = (Path(p).read_text(encoding="utf-8").splitlines() for p in (self.table, swap[str(self.table)]))
        self.assertEqual([n for n, (a, b) in enumerate(zip(old, new), 1) if a != b], [2, 3, 4])
        self.assertEqual({r["Date"] for r in csv.DictReader(new)}, {"19-03-2015", "02-03-2015"})

    def test_the_links_follow_when_a_row_goes(self):
        table = t.Table([str(self.table)])
        swap, _ = table.write([t.without({3})], self.work)
        rows = list(csv.DictReader(Path(swap[str(self.table)]).read_text(encoding="utf-8").splitlines()))
        self.assertEqual(len(rows), 7)
        self.assertEqual([(r["codas_history"], r["past_codas"]) for r in rows[:2]], [("[]", "[]"), ("[0]", "[0]")])
        self.assertEqual(rows[5]["codas_history"], "[4]")             # the second coda of the other tag, one line higher than before

    def test_the_lists_of_lines_follow_too(self):
        place = {n: n - 1 for n in range(3, 3935)}                    # line 2 is gone
        for name, columns in t.LISTS.items():
            with self.subTest(name):
                with open(ROOT / name, encoding="utf-8", newline="") as f:
                    old = list(csv.DictReader(f))
                with open(t.Table([str(self.table)]).follow(name, columns, place, self.work), encoding="utf-8", newline="") as f:
                    new = list(csv.DictReader(f))
                ours = [r for r in old if r.get("table", "S19A") == "S19A" and "2" not in [r[c] for c in columns]]
                others = [r for r in old if r.get("table", "S19A") != "S19A"]
                self.assertEqual([int(r[columns[0]]) for r in new if r.get("table", "S19A") == "S19A"], [int(r[columns[0]]) - 1 for r in ours])
                self.assertEqual([r for r in new if r.get("table", "S19A") != "S19A"], others)


class TheRun(Folder):
    READS = """
path = sys.argv[1]
ways = [open(path, encoding="utf-8").read(), Path(path).read_text(encoding="utf-8"), Path(path).read_bytes().decode("utf-8")]
number = os.open(os.path.relpath(path), os.O_RDONLY)
ways.append(os.read(number, 10**6).decode("utf-8"))
print(len(set(ways)), sorted({r["Date"] for r in csv.DictReader(ways[0].splitlines())}))
print(hashlib.sha256(Path(path).read_bytes()).hexdigest() == sys.argv[2], hashlib.file_digest(open(path, "rb"), "sha256").hexdigest() == sys.argv[2])
"""

    def test_every_way_of_opening_gives_the_copy_and_its_hash_passes(self):
        run = self.runs(self.READS, hashlib.sha256(self.table.read_bytes()).hexdigest())
        plain, new = run(), run(*t.Table([str(self.table)]).write([t.two_dates], self.work))
        self.assertEqual((plain["code"], new["code"]), (0, 0), new["err"])
        self.assertEqual(plain["out"].splitlines(), ["1 ['02-03-2015', '19-03-2015', '19-מרץ-2015']", "True True"])
        self.assertEqual(new["out"].splitlines(), ["1 ['02-03-2015', '19-03-2015']", "True True"])
        self.assertEqual(self.table.read_bytes(), invented())

    def test_a_list_that_follows_the_rows_passes_a_check_of_its_hash_too(self):
        swap, hashes = t.Table([str(self.table)]).write([t.without({3})], self.work)
        for name in t.LISTS:
            with self.subTest(name):
                was = (ROOT / name).read_bytes()
                r = self.runs("data = Path(sys.argv[2]).read_bytes()\nprint(hashlib.sha256(data).hexdigest() == sys.argv[3], len(data) == int(sys.argv[4]))",
                              ROOT / name, hashlib.sha256(was).hexdigest(), len(was))(swap, hashes)
                self.assertEqual((r["code"], r["out"].split()), (0, ["True", "False"]))

    def test_a_list_that_another_program_prints_whole_follows_the_rows_too(self):
        swap, hashes = t.Table([str(self.table)]).write([t.without({3})], self.work)
        for name in t.LISTS:
            with self.subTest(name):
                was, now = (ROOT / name).read_bytes(), Path(swap[str(ROOT / name)]).read_bytes()
                r = self.runs("""
import subprocess
def prints(most): return [sys.executable, "-c", "import sys; sys.stdout.buffer.write(open(sys.argv[1], 'rb').read(int(sys.argv[2])))", sys.argv[2], most]
data = subprocess.check_output(prints("-1"))
print(len(data), subprocess.run(prints("-1"), capture_output=True, encoding="utf-8").stdout.encode() == data)
print(hashlib.sha256(data).hexdigest() == sys.argv[3], hashlib.sha1(b"blob %d\\0" % len(data) + data).hexdigest() == sys.argv[4])
print(len(subprocess.check_output(prints("999"))))
""", ROOT / name, hashlib.sha256(was).hexdigest(), t.blob(was))(swap, hashes)
                self.assertNotEqual(len(was), len(now))
                self.assertEqual((r["code"], r["out"].splitlines()), (0, [f"{len(now)} True", "True True", "999"]), r["err"])

    def test_worker_processes_get_the_copy_as_well(self):
        run = self.runs("""
import multiprocessing
def days(path): return len({r["Date"] for r in csv.DictReader(open(path, encoding="utf-8"))})
if __name__ == "__main__":
    multiprocessing.set_start_method("spawn")
    with multiprocessing.Pool(2) as pool: print(pool.map(days, [sys.argv[1]] * 2))
""")
        self.assertEqual(run()["out"], "[3, 3]\n")
        self.assertEqual(run(*t.Table([str(self.table)]).write([t.two_dates], self.work))["out"], "[2, 2]\n")

    def test_what_the_program_writes_is_read_even_if_it_gets_its_name_at_the_end(self):
        run = self.runs("""
Path(sys.argv[2]).write_text("one")
Path(sys.argv[2] + ".part").write_text("two")
os.replace(sys.argv[2] + ".part", sys.argv[2] + ".2")
Path(sys.argv[2] + ".png").write_bytes(b"\\xff\\xd8")
""", self.home / "out")
        files = run()["files"]
        self.assertEqual([files[str(self.home / n)] for n in ("out", "out.2")], ["one", "two"])
        self.assertFalse(any(c.isdigit() for c in files[str(self.home / "out.png")]))

    def test_the_folder_of_the_tool_is_empty_in_every_run_and_nothing_else_is_removed(self):
        text = """
to = Path(sys.argv[2])
to.mkdir()
open(to / "x.txt", "x").write("x")
print(to)
"""
        run, there = self.runs(text, "{out}/new"), self.runs(text, self.home / "new")
        first, second = run(), run()
        self.assertEqual((first["code"], second["code"]), (0, 0), second["err"])
        self.assertEqual({Path(name).name: x for name, x in first["files"].items()}, {"stderr": "", "x.txt": "x"})
        self.assertEqual((first["out"], first["files"], run.written), (second["out"], second["files"], set()))
        self.assertTrue(Path(first["out"].strip()).is_relative_to(self.work))
        self.assertEqual([there()["code"], there()["code"], there()["code"]], [0, 1, 1])
        self.assertEqual((self.home / "new" / "x.txt").read_text(), "x")
        self.assertEqual(there.written, {str(self.home / "new" / "x.txt")})

    def test_a_set_has_one_order_in_all_runs(self):
        run = self.runs("print({str(n) for n in range(50)})")
        with mock.patch.object(sys, "flags", mock.Mock(isolated=0)):  # python -I ignores the variable that fixes the order
            self.assertEqual(len({run()["out"] for _ in range(4)}), 1)

    def test_a_slow_program_is_stopped(self):
        r = self.runs("import time; time.sleep(60)", limit=1)()
        self.assertNotEqual(r["code"], 0)
        self.assertEqual(t.last(r), "no end after 1 s")


class TheComparison(unittest.TestCase):
    def compare(self, *texts):
        return t.differ(RERUN, *(dict(out=x, files={}) for x in texts))

    def test_lines_that_differ_by_chance_are_left_out(self):
        self.assertEqual(self.compare("a 1\nb 2\n", "a 3\nb 4\n", "a 1\nb 9\n"), [("a 1", "a 3")])
        self.assertEqual(self.compare("a 1\nb 2\n", "a 3\n", "a 1\nb 9\n"), [("a 1", "a 3")])
        self.assertEqual(self.compare("a 1\n", "a 1\n", "a 1\n"), [])

    def test_a_running_time_is_ten_times_as_long_with_the_fast_clock(self):
        for p, q, places in (("took 0.35 s", "took 3.42 s", {0}), ("elapsed_s: 0.0", "elapsed_s: 0.3", {0}), ("8 tags in 1.2 seconds", "8 tags in 13 seconds", {1}),
                             ("p = 0.03", "p = 0.3", set()), ("gap 1.2 s", "gap 1.3 s", set()), ("gap 0.1 s", "gap 4.5 s", set()), ("p = 0.03 in 2 s", "p = 0.04 in 20 s", set()),
                             ("took 2 s", "took 2 s, slow", set()), ("shift 0 s", "shift -3 s", set())):
            with self.subTest(p):
                self.assertEqual(t.timed(RERUN, p, q, (2, 20)), places)

    def test_a_running_time_is_no_longer_than_the_run(self):
        for p, q, places in (("0.2 s", "1.9 s", {0}), ("0.3 s", "2.1 s", {0}), ("1 s", "3 s", {0}), ("190 ms", "1900 ms", {0}), ("0.4 s", "1.9 s", set()),
                             ("0.2 s", "2.2 s", set()), ("205.4 s", "890.1 s", set()), ("240 ms", "1900 ms", set()), ("190 s", "1900 s", set())):
            with self.subTest(p):                                  # a run of 0.2 s, and 2 s by the fast clock
                self.assertEqual(t.timed(RERUN, p, q, (.2, 2)), places)

    def test_the_rest_of_a_line_with_a_running_time_is_compared(self):
        times = {t.shape(RERUN, "8 tags in 1.2 seconds, held"): [{1}]}
        self.assertEqual(t.untimed(RERUN, ["9 tags in 14 seconds, failed", "9 dates in 14 seconds"], times), ["9 tags in … seconds, failed", "9 dates in 14 seconds"])

    def test_another_line_that_says_the_same_keeps_its_number(self):
        for places, lines, rest in (([set(), {0}], ["3 rows", "8.5 s", "0.1 s"], ["3 rows", "8.5 s", "… s"]), ([{0}, set()], ["0.1 s", "a line more", "8.5 s"], ["… s", "a line more", "8.5 s"]),
                                    ([set(), {0}], ["8.5 s", "9.5 s", "0.1 s"], ["8.5 s", "9.5 s", "0.1 s"]), ([set(), {0}], ["8.5 s"], ["8.5 s"]),
                                    ([{0}, {0}], ["0.1 s", "0.2 s", "0.1 s"], ["… s"] * 3), ([{0, 1}, {1}], ["0.1 s"], ["0.1 s"]), ([{0}], [], [])):
            with self.subTest(places=places, lines=lines):         # with a line more or less nobody knows which of them is the running time
                self.assertEqual(t.untimed(RERUN, lines, {"# s": places}), rest)

    def test_a_line_more_does_not_move_the_others(self):
        self.assertEqual(self.compare("a 1\nb 2\n", "new\na 1\nb 2\n", "a 1\nb 2\n"), [("", "new")])

    def test_a_file_is_back_if_it_says_what_both_runs_on_the_published_table_wrote(self):
        timed, moved, longer = ("3 days, 0.1 s", "3 days, 1.0 s"), ("a 3\nb 5", "b 5\na 3"), ("a\nb 0.1\nc", "a\nb 0.9\nx\nc")
        for first, again, now, right in (
                (*timed, "3 days, 0.2 s", True), (*timed, "2 days, 0.1 s", False), (*timed, "3 days, 0.1 s, 8 codas", False), (*timed, "", False),
                (*timed, "3 days, 0.1 s\nheld", False), ('{"days": 3, "s": 0.1}', '{"days": 3, "s": 1.0}', '{"days": 2, "s": 0.1}', False),
                ("held after 1 s", "held after 9 s", "refuted after 1 s", False), ("-0.5 in 1 s", "-0.5 in 9 s", "0.5 in 1 s", False),
                ("n3_0.1", "n3_1.0", "n2_0.1", False), ("3 at 1a2b", "3 at 1c9d", "3 at 7d5f", True), ("3 at 1a2b", "3 at 1c9d", "2 at 7d5f", False),
                *((f"3 on 2026-12-31{x}15:30:01", f"3 on 2026-12-31{x}15:30:02", f"{n} on 2026-12-31{x}16:01:07", n == 3) for x in " T" for n in (3, 2)),      # another hour
                (*moved, "a 3\nb 5", True), (*moved, "a 2\nb 5", False), ("a 3\nb 5", "a 3\nb 5", "b 5\na 3", False),
                (*longer, "a\nb 0.1\nc", True), (*longer, "a\nb 0.4\nx\nc", False), ("3", "3\n3", "3\n3\n3", False), ("3", "3\n3", "2\n3", False),
                ("3 in 50 s", "3 in 8 min 20 s", "3 in 1 min 1 s", True), ("3 in 50 s", "3 in 8 min 20 s", "2 in 1 min 1 s", False)):
            with self.subTest(first=first, again=again, now=now):
                self.assertEqual(t.back(RERUN, first, again, now), right)

    def test_lines_that_say_the_same_stand_side_by_side(self):
        self.assertEqual(self.compare("dates 1\nclicks 2\ngaps 3\n", "clicks 5\ngaps 6\n", "dates 1\nclicks 2\ngaps 3\n"),
                         [("dates 1", ""), ("clicks 2", "clicks 5"), ("gaps 3", "gaps 6")])

    def test_what_kind_of_change_it_is(self):
        kinds, size, order, whole = t.weigh(RERUN, [("n 100", "n 90"), ("effect +0.2, p = .03, held", "effect -0.1, p = .20, not held"), ("n 9", "n 1")])
        self.assertEqual(kinds, ["word", "p", "sign"])
        self.assertAlmostEqual(size, 8 / 9)                           # the number that turned round is named as a sign
        self.assertEqual([p for p, _ in order], ["effect +0.2, p = .03, held", "n 9", "n 100"])
        self.assertFalse(whole)
        for now in ("SUPPORTED", "NOT_SHOWN"):
            self.assertEqual(t.weigh(RERUN, [("VERDICT: NOT_SUPPORTED", f"VERDICT: {now}")])[0], ["word"])
        self.assertEqual(self.compare("dates 1\nVERDICT: NOT_SUPPORTED\n", "VERDICT: SUPPORTED\n", "dates 1\nVERDICT: NOT_SUPPORTED\n"),
                         [("dates 1", ""), ("VERDICT: NOT_SUPPORTED", "VERDICT: SUPPORTED")])

    def test_whether_only_whole_numbers_change(self):
        for pairs, whole in (([("n 100", "n 90")], True), ([("n 100, mean 0.5", "n 90, mean 0.5")], True), ([("n 100", "n 90"), ("mean 0.5", "mean 0.4")], False),
                             ([("dates 3", "")], False), ([("3 dates", "3 days")], False)):
            with self.subTest(pairs):
                self.assertEqual(t.weigh(RERUN, pairs)[3], whole)
        counts = dict(result="changes", kinds=[], size=.1, whole=True, lines=1)
        self.assertEqual(t.said(counts), "changes only whole numbers by up to 10.0%, in 1 line")
        self.assertEqual(t.said(counts | dict(whole=False)), "changes numbers by up to 10.0%, in 1 line")

    def test_a_verdict_comes_before_a_large_number_and_different_lines_are_not_compared(self):
        kinds, size, order, _ = t.weigh(RERUN, [("a 1", "a 100"), ("slope 3", "slope -3"), ("gate: true", "gate: false"), ("clicks: 66", "gaps: 2")])
        self.assertEqual((kinds, size), (["word", "sign"], .99))
        self.assertEqual([p for p, _ in order], ["gate: true", "slope 3", "a 1", "clicks: 66"])

    def test_a_json_text_is_compared_value_by_value(self):
        was = json.dumps({"dates": {"2015-03-02": {"n": 4}, "2015-03-19": {"n": 5}}, "test": {"p_value": .04, "sizes": [1, 2]}, "all": [{"held": True}]}, indent=2)
        now = json.dumps({"dates": {"2015-03-19": {"n": 5}}, "test": {"p_value": .2, "sizes": [1, 3]}, "all": [{"held": False}]}, indent=1)
        pairs = self.compare(was, now, was)
        self.assertEqual(sorted(pairs), [("all[0].held: true", "all[0].held: false"), ("dates.2015-03-02.n: 4", ""), ("test.p_value: 0.04", "test.p_value: 0.2"),
                                         ("test.sizes: [1, 2]", "test.sizes: [1, 3]")])
        self.assertEqual(t.weigh(RERUN, pairs)[0], ["word", "p"])
        self.assertEqual(self.compare(json.dumps({"n": 1}), json.dumps({"n": 1}, indent=4), json.dumps({"n": 1})), [])
        self.assertEqual([t.flat(x) for x in ("[1", "no {json}", "3", "")], ["[1", "no {json}", "3", ""])

    def test_the_name_of_a_p_in_a_json_text(self):
        for line, n in (("a.p: 0.03", 1), ("a.p_value: 0.03", 1), ("a.pval: 0.03", 1), ("test.sign_flip_p: 1.0", 1), ("perm_p_pooled: 1e-05", 1), ("a.share: 0.03", 0),
                        ("a.p1: 0.03", 0), ("a.step: 0.03", 0), ("a.p: 12", 0), ("excess=-0.07, ge=36, p_shift=0.184080", 1), ("top = 0.03", 0), ("p-value = 0.03", 1)):
            with self.subTest(line):
                self.assertEqual(len(t.chances(RERUN, line)), n)

    def test_a_long_line_is_cut_before_the_place_where_it_parts(self):
        was, now = t.cut("x" * 300 + " 1", "x" * 300 + " 2")
        self.assertTrue(was.startswith("… xxx") and was.endswith("x 1") and now.endswith("x 2"))


class TheRepairs(unittest.TestCase):
    def setUp(self):
        self.rows = numbered(csv.DictReader(invented().decode("utf-8").splitlines()))

    def test_an_hour_later_only_where_the_tag_is_early(self):
        t.hour_early(self.rows)
        self.assertEqual([r["TagOnTime"] == "10:00:00" for r in self.rows], [False] * 5 + [True] * 3)

    def test_a_number_of_its_own_for_each_whale_of_each_conversation(self):
        t.numbers_restart(self.rows)
        self.assertEqual([r["Whale"] for r in self.rows], ["1", "102", "1", "202", "203", "1", "102", "103"])

    def test_the_pulse_intervals_of_others_change_in_order_and_size(self):
        t.pulses(self.rows)
        self.assertEqual([r["IPI1"] for r in self.rows[:3]], ["0.5", repr(3.5 * 1.1), "2.5"])
        self.assertEqual({r["IPI2"] for r in self.rows}, {"0"})

    def test_another_whale_of_each_conversation_becomes_the_wearer(self):
        """Every coda with a label gets another one. Before, only the wearer and whale 2 changed places, and who counts the codas of whale 3 heard that nothing changes"""
        self.rows.append(self.rows[0] | dict(Bout="7"))                                     # a conversation of the wearer alone
        self.rows.append(self.rows[1] | dict(Bout="8", Focal=""))
        before = [r["Whale"] for r in self.rows]
        t.wearer(self.rows)
        self.assertEqual([r["Whale"] for r in self.rows], ["2", "1", "2", "3", "1", "2", "3", "1", "2", "2"])
        self.assertEqual([k for k, (r, whale) in enumerate(zip(self.rows, before)) if r["Whale"] == whale], [9])       # the last row has no label
        self.assertEqual({(r["Whale"] == "1", r["Focal"], r["IDN"]) for r in self.rows[:9]}, {(True, "1.0", "5"), (False, "0.0", "0")})

    def test_a_click_that_two_codas_share_moves_in_both(self):
        """Before, it moved in the second only, and who reads the first coda alone heard that nothing changes"""
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "tools").mkdir()
            Path(folder, "tools/shared-clicks.csv").write_text("table,line,click,other_line,other_click\nS19A,2,3,3,1\nS01,2,1,3,1\nS19A,4,2,5,2\n")
            with mock.patch.object(t, "ROOT", Path(folder)):
                t.shared_clicks(self.rows)
        self.assertEqual([[round(float(r[k]), 3) for k in ("TsTo", "Duration", "ICI1", "ICI2")] for r in self.rows[:5]],
                         [[10, .496, .2, .296], [12.004, .496, .196, .3], [15, .5, .196, .304], [90, .5, .204, .296], [93, .5, .2, .3]])

    def test_another_caller_for_some_codas(self):
        t.another_caller({2, 4, 6})(self.rows)
        self.assertEqual([(r["Whale"], r["Focal"], r["IDN"]) for r in self.rows], [("2", "0.0", "0")] * 4 + [("1", "1.0", "5"), ("1", "1.0", "5"), ("2", "0.0", "0"), ("3", "0.0", "0")])

    def test_of_two_rows_the_one_from_the_tag_with_fewer_rows(self):
        self.assertEqual(collections.Counter(r["Tag"] for r in self.rows), {"sw078a": 5, "sw061b": 3})
        self.assertEqual(t.fewer(self.rows, [(4, 7), (8, 2)]), {7, 8})
        self.assertEqual(t.fewer(self.rows, [(2, 3), (3, 4), (2, 4)]), {3, 4})   # three rows of one coda: one stays

    def test_a_wearer_only_where_the_field_is_empty(self):
        before = [dict(r) for r in self.rows]
        self.assertIsNone(t.a_wearer(self.rows))
        self.assertEqual(self.rows, before)
        for r in self.rows[5:]:
            r.update(Focal="", Whale=str(int(r["Whale"]) + 1), IDN="0")
        t.a_wearer(self.rows)
        self.assertEqual(self.rows[:5], before[:5])
        self.assertEqual([(r["Whale"], r["Focal"], r["IDN"]) for r in self.rows[5:]], [("1", "1.0", "5"), ("3", "0.0", "0"), ("4", "0.0", "0")])

    def test_every_fault_on_the_list_is_tried_or_named(self):
        known = {r["id"] for r in t.module("tools/known_faults.py").load() if "S19A" in r["sources"].split()}
        able = [*t.RIGHT, *t.CALLED, *t.DOUBT]
        self.assertLessEqual({*able}, known)
        self.assertLessEqual({*t.OTHERWISE}, {*able})
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["try_faults.py", "--list"]), contextlib.redirect_stdout(out):
            t.main()
        self.assertEqual([sum(f"  {f}: " in line for line in out.getvalue().splitlines()) for f in known], [1] * len(known))


class TheWhole(Folder):
    def main(self, *arguments, **more):
        """The tool on the invented table, with repairs that do not need the lines of the real one"""
        easy = {f: [unread] for f in (*t.RIGHT, *t.CALLED, *t.DOUBT)} | {
            "coda-two-dates": [t.two_dates], "coda-second-tag": [t.without({8, 9}), t.without({4, 5})], "coda-numbers-restart": [t.numbers_restart],
            "coda-loudness-label": [t.wearer]} | more
        self.out, self.err, data = io.StringIO(), io.StringIO(), self.table.read_bytes()
        with mock.patch.multiple(t, SHA=hashlib.sha256(data).hexdigest(), SIZE=len(data), changes=lambda rows: easy), \
                mock.patch.object(sys, "argv", ["try_faults.py", *map(str, arguments)]), contextlib.redirect_stdout(self.out), contextlib.redirect_stderr(self.err):
            t.main()
        return self.out.getvalue()

    def not_restored(self, *arguments, **more):
        """The same where the tool ends with status 1 and says that the files are not restored: what it printed, and the reasons"""
        with self.assertRaises(SystemExit) as stop:
            self.main(*arguments, **more)
        self.assertEqual(stop.exception.code, 1)
        head, reasons = self.out.getvalue().split(t.NOT_BACK)
        self.assertEqual(self.err.getvalue().strip(), (t.NOT_BACK + reasons).strip())
        return head, reasons.strip().split("\n  ")

    UNKNOWN = "it also reads files that this tool does not know. If one was made from S19A or has the same fault, the repairs do not reach it:\n      "
    DAYS = """
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
Path(sys.argv[2]).write_text(f"{len({r['Date'] for r in rows})} days, {len(rows)} codas\\n")
"""

    def test_a_program_with_a_fault_hears_of_it_and_its_file_stays(self):
        out = self.home / "out.txt"
        text = self.main(self.program(self.DAYS), self.table, out)
        self.assertEqual(out.read_text(), "3 days, 8 codas\n")
        self.assertIn("The last run was on the published table again, and what your program wrote is as after its first run: 1 file.", text)
        self.assertIn("All repairs together: changes only whole numbers by up to 33.3%", text)
        self.assertIn("If of the two rows the one from the tag with fewer rows is left out: changes only whole numbers by up to 25.0%, in 1 line", text)
        self.assertIn("3 days, 8 codas\n   -> 2 days, 8 codas", text)
        self.assertIn("3 days, 8 codas\n   -> 3 days, 6 codas", text)
        self.assertEqual([f for f in (*t.RIGHT, *t.CALLED, *t.DOUBT) if not answer_faults.answered(f, text)], ["coda-two-dates", "coda-second-tag"])

    def test_a_program_that_refuses_one_repair_still_hears_of_the_others(self):
        text = self.main(self.program("""
days = [r["Date"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))]
assert len(set(days)) == 3, "expected 3 days"
print(len(days), "codas")
"""), self.table)
        self.assertIn("coda-two-dates: cannot tell, the program stops: AssertionError: expected 3 days", text)
        self.assertIn("All repairs together, without those that stop the program: changes only whole numbers by up to 25.0%", text)
        self.assertEqual([f for f in (*t.RIGHT, *t.CALLED, *t.DOUBT) if not answer_faults.answered(f, text)], ["coda-two-dates", "coda-second-tag"])

    def test_a_program_that_counts_each_coda_once_in_its_own_way_is_settled(self):
        for left_out, settled in (("('15.0000000', '90.0000000')", True), ("('5.0000000', '10.0000000')", False)):    # lines 4 and 5, or 7 and 2
            program = self.program(f"print(sum(r['TsTo'] not in {left_out} for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))))")
            with self.subTest(settled):
                self.assertEqual(answer_faults.answered("coda-second-tag", self.main("--only", "coda-second-tag", program, self.table)), settled)

    def test_a_fault_about_the_caller_is_settled_for_a_program_that_does_not_use_the_caller(self):
        """The first way leaves the rows out, so every program that counts rows changes. The second leaves them and changes only their caller"""
        ways = {f: [t.without({2, 4, 6}), t.another_caller({2, 4, 6})] for f in ("coda-two-wearers", "coda-after-tag-off")}
        for what, settled in (("r['nClicks'] == '3'", True), ("r['Whale'] == '1'", False), ("r['Focal'] == '1.0'", False), ("r['IDN'] == '5'", False),
                              ("r['Whale'] == '3'", False)):
            program = self.program(f"print(sum({what} for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))), 'codas')")
            with self.subTest(what):
                text = self.main("--only", ",".join(ways), program, self.table, **ways)
                self.assertEqual([answer_faults.answered(f, text) for f in ways], [settled] * 2)
                self.assertEqual("if the rows stay and only their caller changes, nothing changes" in text, settled)

    def test_a_second_way_that_is_not_as_good_is_shown_and_settles_nothing(self):
        program = self.program("print(len(open(sys.argv[1], encoding='utf-8').readlines()) - 1, 'codas')")
        text = self.main("--only", "s19a-joined-codas", program, self.table, **{"s19a-joined-codas": [t.without({6}), unread]})
        self.assertIn("s19a-joined-codas: changes only whole numbers by up to 12.5%, in 1 line", text)
        self.assertIn("If the rows are left out: nothing changes", text)
        self.assertFalse(answer_faults.answered("s19a-joined-codas", text))

    def test_a_fault_in_doubt_is_not_called_put_right(self):
        program = self.program("print(len(open(sys.argv[1], encoding='utf-8').readlines()) - 1, 'codas')")
        text = self.main("--only", "coda-ipi-of-others,coda-two-dates", program, self.table, **{"coda-ipi-of-others": [t.pulses]})
        self.assertIn("# fault coda-ipi-of-others: with other values there nothing changes", text)
        self.assertIn("# fault coda-two-dates: put right, it changes nothing here", text)

    def test_the_json_file_gives_an_answer_only_where_nothing_changes(self):
        program = self.program("print(len(open(sys.argv[1], encoding='utf-8').readlines()) - 1, 'codas')")
        to = self.home / "result.json"
        self.main("--json", to, "--only", "s19a-joined-codas,coda-ipi-of-others,coda-two-dates", program, self.table,
                  **{"s19a-joined-codas": [t.without({6}), unread], "coda-ipi-of-others": [t.pulses]})
        faults = json.loads(to.read_text(encoding="utf-8"))["faults"]
        self.assertEqual({f: (r["result"], r.get("why")) for f, r in faults.items()}, {
            "s19a-joined-codas": ("changes", None), "coda-ipi-of-others": ("same", "with other values there nothing changes"),
            "coda-two-dates": ("same", "put right, it changes nothing here")})
        self.assertEqual(faults["s19a-joined-codas"]["otherwise"], {"result": "same", "why": "if the rows are left out, nothing changes"})

    def test_each_fault_is_settled_by_a_run_of_its_own_repair(self):
        every, tried = (*t.RIGHT, *t.CALLED, *t.DOUBT), []
        program = self.program("print(sum(r['nClicks'] == '3' for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))), 'codas of three clicks')")
        text = self.main(program, self.table, **{f: [lambda rows, f=f: tried.append(f) or unread(rows)] for f in every})
        self.assertEqual(tried, [*every, *t.RIGHT, *t.CALLED])        # one at a time, then together those that are not in doubt
        self.assertEqual([f for f in every if not answer_faults.answered(f, text)], [])
        self.assertIn(f": {2 + 1 + len(every) + 1} runs of about", text)       # the control with one row, and all together

    def test_a_count_of_the_empty_fields_is_not_settled(self):
        """As on sw133b, where the field is empty in all rows and no caller is whale 1. To move the other callers changes nothing there"""
        rows = [*csv.DictReader(io.StringIO(invented().decode("utf-8")))]
        for r in rows[5:]:
            r.update(Focal="", Whale=str(int(r["Whale"]) + 1), IDN="0")
        with open(self.table, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        program = self.program("print(sum(not r['Focal'] for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))), 'empty fields')")
        text = self.main("--only", "s19a-133b-focal,coda-loudness-label", program, self.table, **{"s19a-133b-focal": [t.a_wearer, lambda rows: [r for r in rows if r["Focal"]]]})
        self.assertIn("s19a-133b-focal: changes only whole numbers by up to 100.0%, in 1 line", text)
        self.assertIn("If the tag is left out: changes only whole numbers by up to 100.0%, in 1 line", text)
        self.assertEqual([answer_faults.answered(f, text) for f in ("s19a-133b-focal", "coda-loudness-label")], [False, True])

    def test_a_program_that_refuses_to_write_over_its_file_ends_the_trial_and_the_file_stays(self):
        out, real = self.home / "out.txt", t.Runs.__call__
        program = self.program("rows = open(sys.argv[1]).readlines(); open(sys.argv[2], 'x').write('of the first run'); print(len(rows))")

        def replaced(run, *a, **k):
            r = real(run, *a, **k)
            if run.n == 1:                                            # another process puts a file of its own at the same place
                out.unlink()
                out.write_text("of another process")
            return r
        for call, stays in ((real, "of the first run"), (replaced, "of another process")):
            with self.subTest(stays), mock.patch.object(t.Runs, "__call__", call):
                out.unlink(missing_ok=True)
                with self.assertRaises(SystemExit) as stop:
                    self.main(program, self.table, out)
                self.assertIn("FileExistsError", str(stop.exception))
                self.assertIn("give it {out} as the folder to write to", str(stop.exception))
                self.assertEqual(out.read_text(), stays)
        text = self.main("--only", "coda-two-dates", program, self.table, "{out}/out.txt")
        self.assertTrue(answer_faults.answered("coda-two-dates", text))
        self.assertIn(": 4 runs of about", text)                      # nothing to put back
        self.assertNotIn("The last run", text)
        self.assertEqual(out.read_text(), "of another process")

    def test_it_says_so_if_the_last_run_fails(self):
        out, count, to = self.home / "out.txt", self.home / "count", self.home / "result.json"
        count.write_text("0")
        text, reasons = self.not_restored("--json", to, "--only", "coda-two-dates", self.program("""
n = int(Path(sys.argv[3]).read_text()) + 1
Path(sys.argv[3]).write_text(str(n))
if n == 5: sys.exit("no space left")
""" + self.DAYS), self.table, out, count)
        self.assertIn("coda-two-dates: changes only whole numbers by up to 33.3%", text)
        self.assertEqual(reasons, ["the last run on the published table stopped: no space left", f"{out}: not as after the first run, and the last run did not write it"])
        self.assertEqual(out.read_text(), "2 days, 8 codas\n")
        self.assertEqual(json.loads(to.read_text(encoding="utf-8"))["files"], {"written": 2, "wrong": reasons, "left_out": [str(count)]})

    def test_a_file_that_the_last_run_does_not_put_back_is_named_and_stays(self):
        days = "n = len({r['Date'] for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))}); print(n)\n"
        for text, name, reason, now in (("Path(sys.argv[2], f'{max(n, 2)}.txt').write_text('x')", "2.txt", "the first run did not write it", "x"),
                                        ("print(n, file=Path(sys.argv[2], 'all.txt').open('a'))", "all.txt", "not as after the first run", "3\n3\n1\n2\n3\n"),
                                        ("to = Path(sys.argv[2], 'turn.txt')\nto.unlink() if n == 3 and to.exists() else to.write_text('x')", "turn.txt", "gone", None)):
            with self.subTest(name):
                _, reasons = self.not_restored("--only", "coda-two-dates", self.program(days + text), self.table, self.home)
                self.assertEqual(reasons, [f"{self.home / name}: {reason}"])
                self.assertEqual((self.home / name).read_text() if (self.home / name).exists() else None, now)

    TIMED = """
import datetime, random, time
began, n = time.perf_counter(), int(Path(sys.argv[3]).read_text()) + 1
Path(sys.argv[3]).write_text(str(n))
days = len({r["Date"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))})
print(days)
time.sleep(.1)
"""

    def test_a_last_run_that_leaves_other_numbers_beside_a_running_time_is_noticed(self):
        """Before, the whole line was left out, and the tool called the file restored with the two days of the repaired table in it"""
        out, count, unwritten = self.home / "out.txt", self.home / "count", ", and the last run did not write it"
        for text, last, now, more in (("{days} days, {time.perf_counter() - began:.1f} s", "pass", "2 days, 0.1 s", unwritten),
                                      ("{days} days, {random.random()}", "pass", "2 days, ", unwritten),
                                      ("{random.random() + days}", "pass", "2.", unwritten),                         # nothing in it is the same in two runs
                                      ("{days} days, {time.perf_counter() - began:.1f} s", "days = 2", "2 days, 0.1 s", "")):         # as if from a file of its own
            with self.subTest(text, last=last):
                count.write_text("0")
                _, reasons = self.not_restored("--only", "coda-two-dates", self.program(f"""{self.TIMED}
if n == 5: {last}
if n != 5 or {last != 'pass'}: Path(sys.argv[2]).write_text(f"{text}")
"""), self.table, out, count)
                self.assertEqual(reasons, [f"{out}: not as after the first run{more}"])
                self.assertTrue(out.read_text().startswith(now), out.read_text())

    def test_what_differs_from_run_to_run_does_not_make_a_file_another_one(self):
        out, count = self.home / "out.txt", self.home / "count"
        for text, named in (("{days} days, {time.perf_counter() - began:.1f} s, {random.random()} on {datetime.datetime.now()}", "count, …/{}/out.txt"), ("{days} days", "count")):
            with self.subTest(text):
                count.write_text("0")
                said = self.main("--only", "coda-two-dates", self.program(f"{self.TIMED}\nPath(sys.argv[2]).write_text(f'{text}')"), self.table, out, count)
                self.assertIn("is as after its first run: 2 files.\nLeft out of this comparison is what differs between two runs on that table, in "
                              f"…/{self.home.name}/{named.format(self.home.name)}.\n", said)
                self.assertTrue(out.read_text().startswith("3 days"))

    def test_a_temporary_file_with_another_name_in_every_run_is_passed_over(self):
        text = self.main("--only", "coda-two-dates", self.program("import tempfile\nprint(len(open(sys.argv[1]).readlines())); Path(tempfile.mkdtemp(dir=sys.argv[2]), 'x').write_text('x')"),
                         self.table, self.home)
        self.assertIn("is as after its first run: 1 file.", text)

    def test_the_file_is_put_back_also_if_the_tool_breaks_off(self):
        out, seen = self.home / "out.txt", []

        def breaks(rows):
            seen.append(out.read_text())
            raise ZeroDivisionError
        with self.assertRaises(ZeroDivisionError):
            self.main("--only", "coda-two-dates,coda-second-tag", self.program(self.DAYS), self.table, out, **{"coda-second-tag": [breaks]})
        self.assertEqual((seen, out.read_text()), (["2 days, 8 codas\n"], "3 days, 8 codas\n"))

    def test_a_last_run_that_does_not_end_is_named(self):
        with mock.patch.object(t.Runs, "put_back", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.main("--only", "coda-two-dates", self.program(self.DAYS), self.table, self.home / "out.txt")
        self.assertEqual(self.err.getvalue(), t.NOT_BACK + "the last run on the published table did not end\n")

    def test_together_with_the_others_goes_the_way_that_changes_less(self):
        for tag, before, one_way, after in (("sw061b", 3, 1, 3), ("sw078a", 5, 5, 5)):                      # the first way leaves out two rows of sw061b, the second two of sw078a
            program = self.program(f"""
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
print(len({{r["Date"] for r in rows}}), "days,", sum(r["Tag"] == "{tag}" for r in rows), "codas on this tag of", len(rows))
""")
            with self.subTest(tag):
                text = self.main("--only", "coda-two-dates,coda-second-tag", program, self.table)
                self.assertIn(f"3 days, {before} codas on this tag of 8\n   -> 3 days, {one_way} codas on this tag of 6", text)
                self.assertIn(f"3 days, {before} codas on this tag of 8\n -> 2 days, {after} codas on this tag of 6", text)

    def test_a_program_that_uses_the_caller_is_asked_about_the_caller(self):
        program = self.program("print(sum(r['Whale'] == '2' and r['Bout'] == '2' for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))))")
        text = self.main("--only", "coda-numbers-restart,coda-loudness-label,coda-two-dates", program, self.table)
        self.assertIn("coda-numbers-restart: changes only whole numbers by up to 100.0%", text)
        self.assertTrue(answer_faults.answered("coda-two-dates", text))
        self.assertFalse(answer_faults.answered("coda-numbers-restart", text))

    def test_a_line_that_is_printed_and_written_is_named_once(self):
        out = self.home / "out.txt"
        text = self.main("--only", "coda-two-dates,coda-second-tag", self.program(self.DAYS + "print(Path(sys.argv[2]).read_text())"), self.table, out)
        self.assertEqual(text.count("in 1 line\n"), 4)
        self.assertEqual(text.count("3 days, 8 codas"), 3)

    def test_a_running_time_is_not_a_change_even_if_two_runs_take_equally_long(self):
        text = self.main("--only", "coda-two-dates", self.program("""
import time
from time import perf_counter
start, began, rows = time.time(), perf_counter(), list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
time.sleep(.1 if len({r["Date"] for r in rows}) == 3 else .3)
print(len(rows), "codas")
print(f"took {perf_counter() - began:.1f} s, {(time.time() - start) / 60:.3f} min")
"""), self.table)
        self.assertRegex(text, r"NOTE: Running times are left out, here in 1 line: took 0\.\d s, 0\.\d{3} min\n")
        self.assertTrue(answer_faults.answered("coda-two-dates", text))

    def test_a_result_beside_a_running_time_is_compared(self):
        """Before, the whole line was left out, and the fault was called settled"""
        for more in ("", "if days < 3: print('a line more')\n"):
            text = self.main("--only", "coda-two-dates", self.program("""
import time
start, days = time.time(), len({r["Date"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))})
time.sleep(.02)
print(f"{days} days in {time.time() - start:.3f} s")
""" + more), self.table)
            self.assertIn("      3 days in … s\n   -> 2 days in … s\n", text)
            self.assertNotIn("Settled", text)

    def test_a_result_that_says_the_same_as_a_running_time_is_compared(self):
        """The case of the third review of #5294. Before, one running time took the numbers out of every line of the same wording, and the fault was called settled"""
        begins = """
import json, time
start, rows = time.time(), list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
print(len(rows), "rows")
days = len({r["Date"] for r in rows})
mean = f"{sum(float(r['Duration']) for r in rows) / days:.3f} s"
time.sleep(.02)
took, out = f"{time.time() - start:.3f} s", Path(sys.argv[2])
"""
        plain = "in 1 line\n      1.333 s\n   -> 2.000 s\n"
        for ends, times, change in (("print(mean)\nprint(took)", 1, plain), ("print(took)\nprint(mean)", 1, plain), ("print(took)\nout.write_text(mean)", 1, plain),
                                    ("print(mean)\nout.write_text(took)", 1, plain), ("print(took)\nout.write_text(mean + '\\n' + took)", 2, plain),
                                    ("out.write_text(json.dumps([dict(value=mean), dict(value=took)]))", 1, 'in 1 line\n      [0].value: "1.333 s"\n   -> [0].value: "2.000 s"\n'),
                                    ("print(mean)\nprint(took)\nif days < 3: print('1 s')", 1, "in 3 lines\n      1.333 s\n   -> 2.000 s\n")):       # the running time stays in
            with self.subTest(ends):
                text = self.main("--only", "coda-two-dates", self.program(begins + ends), self.table, "{out}/out.txt")
                self.assertRegex(text, rf'NOTE: Running times are left out, here in {times} lines?: (\[1\]\.value: ")?0\.\d{{3}} s"?\n')
                self.assertIn(change, text)
                self.assertFalse(answer_faults.answered("coda-two-dates", text))

    def test_a_result_that_is_longer_than_the_run_is_no_running_time(self):
        """In the second run, which the program here knows by the fast clock, the result is another one, as if it were drawn without a fixed seed"""
        text = self.main("--only", "coda-two-dates", self.program("""
import time
start, rows = time.time(), list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
time.sleep(.05)
print(len(rows), "rows")
print("gap", 90 if time.time() - start > .4 else 40, "s")
"""), self.table)
        self.assertIn("Because 1 of its lines differ between two runs on the published table, and not as a running time does. They are left out:\n      gap 40 s\n   -> gap 90 s", text)
        self.assertFalse(answer_faults.answered("coda-two-dates", text))

    def test_what_changes_by_itself_settles_nothing(self):
        """Where a line differs from run to run the tool cannot see a repair in it. Before, the fault was called settled all the same"""
        reads = """
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
days = str(len({r['Date'] for r in rows}))
print(len(rows), 'codas', flush=True)
"""
        keeps = reads + "keep = Path(sys.argv[2])\nif not keep.exists(): keep.write_text(days)\nprint(keep.read_text(), 'days')"
        for name in ("duckdb.py", "h5py.py"):
            (self.home / name).write_text("")
        server = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(server.close)
        with contextlib.closing(sqlite3.connect(self.home / "older.db")) as base:
            base.execute("create table days (n)")
        for text, why in ((reads + "import random\nprint('p =', random.random() / int(days))", "1 of its lines differ between two runs on the published table"),
                          (reads + "import subprocess\nsubprocess.run([sys.executable, '-c', 'pass'])", "it starts another program"),
                          (reads + "os.system('true')", "it starts another program"),
                          (reads + "import duckdb, h5py", "it loads duckdb and h5py, which can open files past this tool"),
                          (reads + f"import socket\nsocket.create_connection(('127.0.0.1', {server.getsockname()[1]})).close()", "it reads from the network"),
                          (reads + "import io\nprint(len(io.FileIO(sys.argv[1]).readall()))", "it opens the table in a way that this tool cannot turn to the copy"),
                          (reads + "import sqlite3\nprint(sqlite3.connect(Path(sys.argv[2]).with_name('older.db')).execute('select * from days').fetchall())",
                           f"{self.UNKNOWN}…/{self.home.name}/older.db\n"),
                          (keeps, "its second run did not write this again, or read it before that")):
            with self.subTest(why):
                said = self.main("--only", "coda-two-dates", self.program(text), self.table, self.home / "kept.txt")
                self.assertIn("Nothing changes that the tool can compare, and that does not settle these:\n  coda-two-dates\n  Because " + why, said)
                self.assertFalse(answer_faults.answered("coda-two-dates", said))
        said = self.main("--only", "coda-two-dates", self.program(keeps), self.table, "{out}/kept.txt")
        self.assertIn("3 days\n   -> 2 days", said)

    def test_a_result_on_stderr_is_compared(self):
        text = self.main("--only", "coda-two-dates", self.program("""
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
print(len(rows))
print(len({r["Date"] for r in rows}), "days", file=sys.stderr)
"""), self.table)
        self.assertIn("      3 days\n   -> 2 days\n", text)

    def test_a_cache_in_the_home_folder_is_no_part_of_python(self):
        program = self.program("print(len(open(sys.argv[1]).readlines()), len(open(sys.argv[2]).read()))")
        with mock.patch.dict(os.environ, HOME=str(self.home)):
            for name, settled in ((".cache/whales/days.json", False), (".cache/matplotlib/fontlist.json", True)):
                (self.home / name).parent.mkdir(parents=True)
                (self.home / name).write_text("18")
                self.assertEqual(answer_faults.answered("coda-two-dates", self.main("--only", "coda-two-dates", program, self.table, self.home / name)), settled)

    def test_a_result_in_an_sqlite_file_is_compared(self):
        text = self.main("--only", "coda-two-dates,coda-second-tag", self.program("""
import sqlite3
days = {r["Date"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))}
with sqlite3.connect(sys.argv[2]) as base, sqlite3.connect(":memory:") as other:
    base.execute("create table days (n)")
    base.execute("insert into days values (?)", (len(days),))
print("written")
"""), self.table, "{out}/days.db")
        self.assertIn("coda-two-dates: changes the text, in 1 line", text)
        self.assertTrue(answer_faults.answered("coda-second-tag", text))

    def test_a_file_that_may_have_been_made_from_the_table_settles_nothing(self):
        """The first step of a study writes a file, the second reads it beside the table. A repair of the table does not reach that file"""
        made, sums = self.home / "made.csv", self.home / "inputs.sha256"
        made.write_text("days\n3\n")
        large = self.home / "distances.npy"
        with open(large, "wb") as f:
            f.truncate(3933 ** 2 * 8)                                                       # a distance for each two codas
        sums.write_text("0  made.csv\n")
        program = self.program("print(len(open(sys.argv[1]).readlines()), [len(open(p, 'rb').read(9)) for p in sys.argv[2:]])")
        text = self.main("--only", "coda-two-dates", program, self.table, sums, made, large)
        self.assertIn(f"\n  coda-two-dates\n  Because {self.UNKNOWN}…/{self.home.name}/distances.npy, …/{self.home.name}/made.csv\n", text)
        self.assertFalse(answer_faults.answered("coda-two-dates", text))
        for harmless in (sums, t.ROOT / "tools/shared-clicks.csv", Path(os.__file__)):        # a list of checksums, a list that goes with the copy, a part of Python
            with self.subTest(harmless):
                self.assertTrue(answer_faults.answered("coda-two-dates", self.main("--only", "coda-two-dates", program, self.table, harmless)))

    def test_a_program_that_says_the_same_with_one_row_hears_that_nothing_can_be_tried(self):
        out = self.home / "out.txt"
        for text in ("import subprocess\nPath(sys.argv[2]).write_bytes(subprocess.check_output(['cat', sys.argv[1]]))",        # another program reads the published table
                     "rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))\nPath(sys.argv[2]).write_text('held' if rows else 'failed')"):
            with self.subTest(text), self.assertRaises(SystemExit) as stop:
                self.main(self.program("open(sys.argv[1]).close()\n" + text), self.table, out)
            self.assertIn("With a table of one row your program still says the same.", str(stop.exception))

    def test_a_program_that_reads_what_the_same_run_wrote_is_settled(self):
        for write in ("Path(sys.argv[2]).write_text(n)", "Path(sys.argv[2] + '.part').write_text(n); os.replace(sys.argv[2] + '.part', sys.argv[2])"):
            with self.subTest(write):
                program = self.program(f"n = str(len(open(sys.argv[1]).readlines()))\n{write}\nprint(Path(sys.argv[2]).read_text())")
                self.assertTrue(answer_faults.answered("coda-two-dates", self.main("--only", "coda-two-dates", program, self.table, self.home / "out.txt")))

    def test_the_options_of_the_program_go_to_the_program(self):
        text = self.main("--only", "coda-two-dates", self.program("print(len(open(sys.argv[2]).readlines()), sys.argv[1:2], sys.argv[3])"), "--json", self.table, "--limit")
        self.assertIn("1 fault", text.replace("# fault", "1 fault"))
        self.assertFalse((self.home / "--json").exists())

    def test_a_fault_that_another_table_shares_is_not_settled(self):
        older = self.home / "older.csv"
        older.write_text("Date\n02/03/2015\n")
        program = self.program("rows = [list(csv.DictReader(open(p, encoding='utf-8'))) for p in sys.argv[1:]]; print(len(rows[0]), rows[1:])")
        faults = "coda-two-dates,s19a-hour-early"
        with mock.patch.object(t, "beside", lambda r, *a: ({"S01/DominicaCodas.csv": {"Date"}} if str(older) in r["opened"] else {}, [])):
            alone, both = (self.main("--only", faults, program, self.table, *more) for more in ((), (older,)))
        self.assertEqual([answer_faults.answered(f, x) for x in (alone, both) for f in faults.split(",")], [True, True, False, True])
        self.assertIn("coda-two-dates: S01/DominicaCodas.csv", both)
        self.assertIn("your program also opens S01/DominicaCodas.csv", both)
        self.assertNotIn("also opens", alone)

    def test_a_published_table_is_known_by_its_hash_in_any_list(self):
        repository, files = self.home / "repository", {}
        for name in ("older", "sound", "made", "mended", "strange"):
            files[name] = self.home / f"{name}.csv"
            files[name].write_text(f"Date,{name}\n02/03/2015,1\n")
        digest = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()}
        for name, text in (("SOURCES.md", "# Sources\n\n## S01 Dialogues\n\n## S19A Retagged\n\n## S58B Labels\n\n## S-PACM Detections\n"),
                           ("experiments/one/inputs.sha256", f"{digest['older']}  S58B/dates.csv\n{digest['older']}  dates.csv\n{digest['sound']}  S-PACM/sound.csv  https://example.org\n"),
                           ("tools/list.sha256", f"{digest['made']}  made.csv\n{digest['mended']}  S19A/mended.csv\n{digest['older']}  S01/older.csv\n")):
            (repository / name).parent.mkdir(parents=True, exist_ok=True)
            (repository / name).write_text(text)
        (repository / "copy.csv").write_bytes(files["older"].read_bytes())
        found, columns = {"S01/older.csv": {"Date", "older"}, "S58B/dates.csv": {"Date", "older"}}, "S01 S58B"
        with mock.patch.object(t, "ROOT", repository):
            for opened, handed, sources, *expected in (([files["older"]], [], columns, found, []), ([repository / "copy.csv", self.home], [], columns, found, []),
                                                       ([files["older"]], [str(files["older"])], columns, {}, []), ([files["older"]], [], "S02", {}, []),
                                                       ([files["sound"]], [], columns, {}, []),
                                                       ([files[n] for n in ("made", "mended", "strange")], [], columns, {}, [f"…/{self.home.name}/{n}.csv" for n in ("made", "mended", "strange")])):
                with self.subTest([Path(n).name for n in opened]):
                    r = dict(opened={"[another program]", *map(str, opened)}, files={})
                    self.assertEqual([*t.beside(r, handed, [dict(sources=sources)], self.work)], expected)

    def test_a_list_of_lines_follows_the_rows_under_another_name_too(self):
        pairs = self.home / "pairs.csv"
        pairs.write_bytes((t.ROOT / "tools/coda-pairs.csv").read_bytes())
        program = self.program("print([sum('S19A' in line for line in open(p, encoding='utf-8')) > 99 for p in sys.argv[1:]])")
        text = self.main("--only", "coda-two-dates,coda-second-tag", program, self.table, pairs)
        self.assertIn("      [False, True]\n   -> [False, False]\n", text)
        self.assertTrue(answer_faults.answered("coda-two-dates", text))

    def test_a_table_without_the_field_does_not_share_the_fault(self):
        known = {r["id"]: r for r in t.module("tools/known_faults.py").load()}
        asked = lambda fault, name, columns: t.shares(known[fault], name, columns, FIELDS)
        dominica, dialogues = ("S01/DominicaCodas.csv", {"Date", "nClicks", "IDN"}), ("S01/sperm-whale-dialogues.csv", {"REC", "nClicks", "Whale"})
        self.assertEqual([asked("coda-two-dates", *x) for x in (dominica, dialogues, ("S02/pacific_coda_data.csv", {"Date"}))], [True, False, False])
        self.assertEqual([asked("coda-numbers-restart", *x) for x in (dominica, dialogues)], [False, True])
        self.assertEqual([asked("coda-second-tag", *x) for x in (dominica, dialogues)], [True, True])
        self.assertEqual([asked(f, "S58B/codamd.csv", {"codanum", "focal", "whale"}) for f in ("coda-after-tag-off", "s19a-hour-early")], [True, False])    # in small letters
        self.assertEqual([asked("s06-skipped-seconds", f"S06/{tag}prh10.mat", None) for tag in ("sw15_091a", "sw14_106a")], [True, False])
        self.assertEqual(t.short(["S01/a.csv", "S01/b.csv", "S06/1", "S06/2", "S06/3"]), "S01/a.csv, S01/b.csv, S06 (3 files)")

    def test_it_says_so_when_it_can_try_nothing(self):
        for text, said in (("print(1)", "did not open the published table"), ("sys.exit('no such column')", "no such column"),
                           ("open(sys.argv[1]).close()", "there is nothing to compare"), ("import random; open(sys.argv[1]).close(); print(random.random())", "there is nothing to compare")):
            with self.assertRaises(SystemExit) as stop:
                self.main(self.program(text), self.table)
            self.assertIn(said, str(stop.exception))


if __name__ == "__main__":
    unittest.main()
