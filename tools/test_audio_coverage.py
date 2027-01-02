"""Synthetic checks for T-5528. Run with python3 -IB tools/test_audio_coverage.py."""
import contextlib
import io
import itertools
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_coverage as ac  # noqa: E402


def period(a, b, clock=0, stream="A"):
    return dict(stream=stream, a=a, b=b, clock=clock, purpose="search", source="test",
                coverage_status="complete")


def event(a, b, clock=0, stream="A"):
    return dict(stream=stream, a=a, b=b, clock=clock, purpose="search", source="test",
                evidence="planned", endpoint="")


def target(a=0, b=10, clock=0, stream="A"):
    return dict(stream=stream, a=a, b=b, clock=clock, encounter="e", date="d", block="b", role="target")


def classify(used, periods=(), windows=None, reference=None):
    manifest = ac.freeze(used if reference is None else reference, periods)
    result, = ac.check(used, windows if windows is not None else [target()], manifest)
    return result[2]


class Coverage(unittest.TestCase):
    def test_declared_quiet_and_absent_log(self):
        self.assertEqual(classify([]), "missing_search_log")
        self.assertEqual(classify([], [period(0, 10)]), "covered_no_match")
        self.assertEqual(classify([dict(event(1, 3), purpose="score")]), "missing_search_log")
        self.assertEqual(classify([event(20, 30)]), "incomplete")
        self.assertEqual(classify([event(20, 30)], [period(20, 30)]), "incomplete")

    def test_drop_one_search_same_stream_elsewhere(self):
        rows = [event(2, 3), event(15, 18)]
        self.assertEqual(classify(rows, [period(0, 20)]), "overlap")
        self.assertEqual(classify(rows[1:], [period(0, 20)], reference=rows), "incomplete")
        self.assertEqual(classify([], [period(0, 20)], reference=rows), "missing_search_log")

    def test_multiset_and_scope(self):
        p = period(0, 30)
        x, y = event(11, 12), event(20, 21)
        r = [x, y, x]
        for received in ([y, x], [y, x, y], [x, y, dict(x, source="altered")], [x, y, event(13, 14)]):
            self.assertEqual(classify(received, [p], reference=r), "incomplete")
        self.assertEqual(classify([y, x, x, event(31, 32)], [p], reference=r), "covered_no_match")
        record, = ac.freeze([], [period(50, 60)])
        moved = dict(record, a=0, b=10)
        self.assertEqual(ac.check([], [target()], [moved])[0][2], "missing_search_log")

    def test_touch_and_clock(self):
        p = [period(0, 20)]
        self.assertEqual(classify([event(10, 15)], p), "covered_no_match")
        self.assertEqual(classify([event(10, 15, 1)], p), "incomplete")
        self.assertEqual(classify([event(9, 11, 1)], p), "incomplete")
        self.assertEqual(classify([event(9, 11)]), "overlap")
        self.assertEqual(classify([event(3, 4, 2)]), "overlap")

    def test_search_that_can_shift_in_is_part_of_inventory(self):
        self.assertEqual(classify([], [period(0, 10)], reference=[event(10, 12, 1)]),
                         "missing_search_log")

    def test_unknown_time_is_local_to_stream_and_purpose(self):
        u = dict(purpose="search", evidence="unknown", stream="A", source="usage", endpoint="", clock=0)
        p = [period(0, 10)]
        self.assertEqual(classify([u], p), "incomplete")
        self.assertEqual(classify([dict(u, stream="B"), dict(u, purpose="score")], p), "covered_no_match")
        self.assertEqual(classify([u, event(0, 1)], p), "overlap")

    def test_union_never_hides_a_one_tick_gap(self):
        p = [period(0, 5)] * 2
        self.assertEqual(classify([], p + [period(6, 10)]), "incomplete")
        self.assertEqual(classify([], p + [period(5, 10)]), "covered_no_match")
        self.assertEqual(classify([], [period(-1, 5, 1), period(5, 11, 1)]), "incomplete")

    def test_deleted_search_cannot_be_a_verified_miss(self):
        spans = [(i, j, c) for i, j in itertools.combinations(range(6), 2) for c in (0, 1)]
        for (i, j, c), (u, v, k) in itertools.product(spans, repeat=2):
            trials = [max(i+x, u+y) < min(j+x, v+y)
                      for x in range(-c, c+1) for y in range(-k, k+1)]
            w, rows, p = [target(i, j, c)], [event(u, v, k)], [period(-1, 6)]
            expected = "overlap" if all(trials) else "incomplete" if any(trials) else "covered_no_match"
            self.assertEqual(classify(rows, p, w), expected)
            self.assertNotEqual(classify([], p, w, reference=rows), "covered_no_match")

    def test_all_small_independent_clock_shifts(self):
        # Each tick is one microsecond. Directly test inclusion of occupied ticks.
        spans = [(i, j, c) for i, j in itertools.combinations(range(6), 2) for c in (0, 1)]

        def shifted(i, j, c):
            return [set(range(i+k, j+k)) for k in range(-c, c+1)]

        checked = 0
        for w in spans:
            for x, y in itertools.combinations_with_replacement(spans, 2):
                fits = all(t <= a | b for t, a, b in itertools.product(shifted(*w), shifted(*x), shifted(*y)))
                actual = classify([], [period(*x), period(*y)], [target(*w)])
                self.assertEqual(actual == "covered_no_match", fits, (w, x, y))
                checked += 1
        self.assertEqual(checked, 13950)

    def test_piecewise_coverage_and_hit_priority(self):
        pieces = [target(), target(30, 40, stream="B")]
        p = [period(0, 10), period(30, 40, stream="B")]
        self.assertEqual(classify([], p, pieces * 2), "covered_no_match")
        self.assertEqual(classify([], p[:1], pieces), "missing_search_log")
        self.assertEqual(classify([event(1, 3)], [], pieces[::-1]), "overlap")
        self.assertEqual(classify([], p, [dict(target(), role="control")]), "incomplete")

    def test_overlap_does_not_hide_changed_inventory(self):
        ref = [event(1, 3), event(2, 5)]
        m = ac.freeze(ref, [period(0, 10)])
        result, = ac.check(ref[:1], [target()], m)
        self.assertEqual(result[2], "overlap")
        self.assertIn("changed_export", result[3])


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.u = self.root / "used.csv"
        self.w = self.root / "windows.csv"
        self.p = self.root / "periods.csv"
        self.m = self.root / "manifest.csv"
        self.u.write_text("stream,start,end,purpose,evidence,endpoint,source\nA,2,3,search,read,,log\n")
        self.w.write_text("stream,start,end,encounter,date,block,role\nA,0,10,X,d,b,target\nA,10,20,Y,d,b,target\n")
        self.p.write_text("stream,start,end,purpose,source,coverage_status\nA,0,20,search,server,complete\n")

    def cli(self, *args, code=0):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(ac.main(list(map(str, args))), code, err.getvalue())
        return out.getvalue()

    def test_csv_round_trip_and_no_clobber(self):
        self.cli("freeze", self.u, self.p, self.m)
        self.cli("freeze", self.u, self.p, self.m, code=2)
        self.u.write_text(self.u.read_text().replace(",2,3,", ",1970-01-01T00:00:02Z,3.0,"))
        args = ("check", self.u, self.w, "--manifest", self.m)
        text = self.cli(*args)
        self.assertIn("overlap: 1/2", text)
        self.assertIn("covered_no_match: 1/2", text)
        self.u.write_text(self.u.read_text().replace(",3.0,", ",3.1,"))
        self.assertIn("incomplete: 1/2", self.cli(*args))
        self.assertIn("incomplete: 1/2", self.cli("check", self.u, self.w))

    def test_report_ignored_purposes_even_when_reference_agrees(self):
        self.u.write_text(self.u.read_text().replace(",search,", ",scan,")
                          + "A,3,4,score,scored,,log\nA,6,7,scan,read,,log\n")
        self.cli("freeze", self.u, self.p, self.m)
        text = self.cli("check", self.u, self.w, "--manifest", self.m)
        self.assertIn("covered_no_match: 2/2", text)
        self.assertIn("Not counted as searches: scan 2, score 1", text)
        self.assertIn("Declared complete, no search logged, check the spelling: A", text)

    def test_report_declared_streams_without_exact_search_names_once(self):
        self.u.write_text(self.u.read_text().replace("A,2,3", "a,2,3"))
        self.p.write_text(self.p.read_text() + "A,20,30,search,server,complete\n")
        self.cli("freeze", self.u, self.p, self.m)
        text = self.cli("check", self.u, self.w, "--manifest", self.m)
        self.assertIn("covered_no_match: 2/2", text)
        self.assertNotIn("Not counted as searches", text)
        warning = "Declared complete, no search logged, check the spelling:"
        self.assertEqual([line for line in text.splitlines() if line.startswith(warning)], [warning + " A"])
        self.assertNotIn(warning, self.cli("check", self.u, self.w))

    def test_declared_stream_has_a_search_outside_the_period(self):
        self.u.write_text(self.u.read_text().replace("A,2,3", "A,21,22"))
        self.cli("freeze", self.u, self.p, self.m)
        text = self.cli("check", self.u, self.w, "--manifest", self.m)
        self.assertIn("covered_no_match: 2/2", text)
        self.assertNotIn("Not counted as searches", text)
        self.assertNotIn("check the spelling", text)

    def test_require_explicit_timed_coverage(self):
        original = self.p.read_text()
        for data in (original.replace("complete", "partial"), original.replace("server", ""),
                     original.replace("0,20", ","), original.replace("search", "score"),
                     original.replace("0,20", "0.0000001,20"),
                     original.replace("source", "source,source"),
                     original.replace("source", "source,clock_s ").replace("server", "server,2")):
            self.p.write_text(data)
            self.cli("freeze", self.u, self.p, self.m, code=2)
            self.assertFalse(self.m.exists())

    def test_bad_identifiers_and_ambiguous_columns(self):
        original = self.w.read_text()
        for data in (original.replace("X,d", ",d"), original.replace("Y,d", "X,e"),
                     original.replace("target", "Target"), original.replace("block", "block,role")):
            self.w.write_text(data)
            self.cli("check", self.u, self.w, code=2)
        self.w.write_text(original)
        self.u.write_text(self.u.read_text().replace("search", "Search"))
        self.cli("check", self.u, self.w, code=2)


if __name__ == "__main__":
    unittest.main()
