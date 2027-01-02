"""Tests of audio_overlap.py on invented rows. No sound, no network.

    python3 -I tools/test_audio_overlap.py
"""
import contextlib
from fractions import Fraction
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_overlap as ao  # noqa: E402

USED = "stream,start,end,purpose,evidence,endpoint,source"
WINDOWS = "stream,start,end,encounter,date,block,role"
DAY = "2018-06-04T"


class Overlap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def save(self, name, *lines):
        (self.dir / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
        return str(self.dir / name)

    def run_it(self, used, windows, *more, head=USED, whead=WINDOWS):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ao.main([self.save("used.csv", head, *used), self.save("windows.csv", whead, *windows), *more])
        return code, out.getvalue(), err.getvalue()

    def text(self, *args, **more):
        code, out, err = self.run_it(*args, **more)
        self.assertEqual((code, err), (0, ""))
        return out

    def test_exact_grid_across_the_epoch_and_zone_changes(self):
        # The integer-ratio oracle shares no decimal parsing or datetime arithmetic.
        cases = [
            (0, "1970-01-01T00:00:00", "Z"),
            (-1, "1969-12-31T23:59:59", "+00:00"),
            (0, "1970-01-01T05:30:00", "+05:30"),
            (-1, "1969-12-31T19:59:59", "-04:00"),
        ]
        for sec, clock, zone in cases:
            for fraction in [*range(200), *range(9999800, 10000000)]:
                units = sec * 10000000 + fraction
                expected = round(Fraction(units, 10))
                stamp = f"{clock}.{fraction:07d}{zone}"
                decimal = ("-" if units < 0 else "") + f"{abs(units) // 10000000}.{abs(units) % 10000000:07d}"
                self.assertEqual(ao.ticks(stamp, "ISO"), expected)
                self.assertEqual(ao.ticks(decimal, "decimal"), expected)

    def test_invalid_zone_fields_cannot_move_a_boundary(self):
        for suffix in ("", ".0", ".0000009"):
            stamp = "1970-01-01T00:00:00" + suffix
            for sign in ("+", "-"):
                for bad in ("00:60", "00:00:60", "0061", "000099", "24:00"):
                    with self.subTest(stamp=stamp, offset=sign + bad), self.assertRaises(ao.Fault):
                        ao.ticks(stamp + sign + bad, "offset")
                expected = (1 if sign == "-" else -1) * 3599 * ao.TICKS
                self.assertEqual(ao.ticks(stamp + sign + "00:59:59", "offset"),
                                 expected + int(suffix == ".0000009"))

    def test_clock_error_is_a_duration_before_rounding(self):
        for value in ("-0.0000001", "-0.0000005", "-1", "NaN", "Infinity",
                      "1970-01-01T00:00:01Z", "one"):
            for side in ("used", "windows"):
                u = value if side == "used" else ""
                w = value if side == "windows" else ""
                code, out, err = self.run_it(
                    [f"A,0,1,search,read,,x,{u}"], [f"A,1,2,X,d,b,target,{w}"],
                    head=USED + ",clock_s", whead=WINDOWS + ",clock_s")
                self.assertNotEqual(code, 0)
                self.assertIn(f"{side}.csv line 2: clock_s", err)
                self.assertEqual(out, "")
        for value, uncertain in (("", False), ("0", False), ("-0", False),
                                 ("5e-7", False), ("0.00000051", True)):
            output = self.text([f"A,0,1,search,read,,x,{value}"],
                               ["A,1,2,X,d,b,target"], "--all", head=USED + ",clock_s")
            self.assertEqual("clock or name decides" in output, uncertain)

    def test_a_short_look_inside_the_target(self):
        out = self.text([f"A,{DAY}15:20:09.058Z,{DAY}15:21:09.058Z,search,planned,,x"],
                        [f"A,{DAY}15:16:36.807Z,{DAY}15:21:36.807Z,6,2018-06-04,B+1,target"])
        self.assertIn("6  B+1  target  2018-06-04  used 60.000 of 300.000 s", out)
        self.assertIn("target: 1 encounters on 1 dates", out)

    def test_a_look_inside_a_longer_read_adds_nothing(self):
        out = self.text(["A,1000,1300,search,read,,whole file", "A,1200,1246.266,search,planned,,short look"],
                        ["A,1000,1300,29,2017-01-17,B+1,target"])
        self.assertIn("used 300.000 of 300.000 s", out)
        self.assertIn("300.000 s  search, read  (used.csv line 2)", out)
        self.assertIn("46.266 s  search, planned  (used.csv line 3)", out)

    def test_the_recording_counts_and_not_the_name_of_the_file(self):
        out = self.text(["A,0,2250,search,read,,file one"], ["A,2000,2300,30,2017-02-01,B-6,history", "A,2600,2900,30,2017-02-01,B-5,history"])
        self.assertIn("30  B-6  history  2017-02-01  used 250.000 of 300.000 s", out)
        self.assertNotIn("B-5", out)
        self.assertIn("no record for B", self.text(["A,0,2250,search,read,,x"], ["B,0,300,1,d,b,target"]))

    def test_ends_that_touch_and_pauses_count_nothing(self):
        out = self.text(["A,0,100,search,read,,x", "A,400,500,search,read,,x", "A,200,300,training,read,,in the pause"],
                        ["A,100,200,1,d,b,target", "A,300,400,1,d,b,target"], "--all")
        self.assertIn("used 0.000 of 200.000 s", out)
        self.assertIn("target: 0 encounters on 0 dates", out)

        # A microsecond is invisible in a duration printed to three decimal places.
        # Check the selection itself for all four pairs of end and start formats.
        for digits, expected in (("0000004", 0), ("0000009", 1), ("9999999", 1000000), ("000001", 1)):
            times = ("0." + digits, "1970-01-01T00:00:00." + digits + "Z")
            for end in times:
                self.assertEqual(ao.ticks(end, "test"), expected, end)
                for start in times:
                    with self.subTest(end=end, start=start):
                        out = self.text([f"A,-1,{end},search,read,,x"], [f"A,{start},2,1,d,b,target"],
                                        "--exclude", "target:search")
                        self.assertIn("without target:search: 1 encounters on 1 dates, 0 encounters go", out)

    def test_thirds_of_a_second_do_not_add_up_to_an_overlap(self):
        self.assertIn("used 0.000 of 0.200 s", self.text(["A,0.1,0.3,search,read,,x"], ["A,0.3,0.5,1,d,b,target"], "--all"))

        # Check ties, a carry and a long decimal just past a tie, also before the epoch.
        for digits, ticks in (("0000005", 0), ("0000015", 2), ("0000025", 2), ("9999995", 1000000),
                              ("00000050000000000000000000000000000001", 1)):
            for form in ("0." + digits, "1970-01-01T01:00:00." + digits + "+01:00"):
                self.assertEqual(ao.ticks(form, "test"), ticks, form)
            before = "1969-12-31T23:59:59." + digits + "Z"
            self.assertEqual(ao.ticks(before, "test"), ticks - 1000000, before)

    def test_an_encounter_counts_once(self):
        out = self.text(["A,0,9999,search,read,,x"], [f"A,{i * 600},{i * 600 + 300},{e},{d},B{i},{r}" for e, d in (("1", "d1"), ("2", "d1"))
                                                      for i, r in ((1, "target"), (2, "control"), (3, "control"))])
        for role in ("target", "control", "any"):
            self.assertIn(f"  {role}: 2 encounters on 1 dates", out)

    def test_rules_apart_and_together(self):
        used = ["A,0,100,search,read,,x", "A,1000,1100,score,scored,departures,x", "A,2000,2100,search,read,,x", "A,2000,2100,score,scored,turns,x"]
        windows = [f"A,{i * 1000},{i * 1000 + 100},{i},d{i},b,target" for i in range(4)]
        out = self.text(used, windows, "--exclude", "target:search", "--exclude", "any:score")
        self.assertIn("without target:search: 2 encounters on 2 dates, 2 encounters go", out)
        self.assertIn("without any:score: 2 encounters on 2 dates, 2 encounters go", out)
        self.assertIn("without all of them: 1 encounters on 1 dates, 3 encounters go", out)
        self.assertIn("score of turns, scored", out)
        self.assertNotIn("left under", self.text(used, windows))

    def test_a_use_that_nobody_wrote_down_stays_open(self):
        out = self.text(["A,,,search,unknown,,no log", "B,0,10,search,read,,x"], ["A,0,300,1,d,b,target"])
        self.assertIn("? use not written down (used.csv line 2)", out)
        self.assertIn("with an open question: 1 encounters on 1 dates. No overlap found there does not mean unused.", out)
        self.assertIn("target: 0 encounters", out)

    def test_a_name_that_may_mean_two_recordings(self):
        names = self.save("alias.csv", "alias,stream", "one,A", "both,A", "both,B")
        self.assertIn("used 50.000 of 300.000 s", self.text(["one,0,50,search,read,,x"], ["A,0,300,1,d,b,target"], "--alias", names))
        out = self.text(["both,0,50,search,read,,x"], ["A,0,300,1,d,b,target", "A,600,900,2,d,b,target"], "--alias", names)
        self.assertIn("1  b  target  d  used 0.000 of 300.000 s\n      ? clock or name decides (used.csv line 2)", out)
        self.assertNotIn("  2  b", out)
        self.assertIn("? both may be A or B", self.text(["A,0,50,search,read,,x"], ["both,0,300,1,d,b,target"], "--alias", names))

    def test_a_clock_that_may_be_off(self):
        """The question is whether they overlap at all, not how long. A short read deep inside a window stays inside."""
        clock = dict(head=USED + ",clock_s", whead=WINDOWS + ",clock_s")
        for start, end, open_ in ((301, 400, True), (299, 400, True), (303, 400, False), (290, 400, False),        # partly
                                  (300, 400, True), (298, 400, True), (302, 400, False),                            # ends that touch
                                  (100, 101, False), (298, 299, True), (0, 1, True), (3, 4, False), (0, 900, False)):  # one inside the other
            out = self.text([f"A,{start},{end},search,read,,x,1"], ["A,0,300,1,d,b,target,1"], "--all", **clock)
            self.assertEqual("clock or name decides" in out, open_, start)

    def test_faults_in_the_tables_stop_the_comparison(self):
        good_u, good_w = ["A,0,10,search,read,,x"], ["A,0,300,1,d,b,target"]
        for used, windows, word in (
                (["A,10,0,search,read,,x"], good_w, "the end is not after the start"),
                (["A,0,,search,read,,x"], good_w, "start or end is missing"),
                (["A,0,10,search,maybe,,x"], good_w, "evidence is 'maybe'"),
                (["A,0,10,,read,,x"], good_w, "no purpose"),
                ([f"A,{DAY}10:00:00,{DAY}11:00:00,search,read,,x"], good_w, "has no zone"),
                (["A,nan,10,search,read,,x"], good_w, "cannot read the time"),
                (["A,0,10,search,read"], good_w, "not as many fields"),
                ([",0,10,search,read,,x"], good_w, "no stream"),
                (good_u, ["A,,,1,d,b,target"], "start or end is missing"),
                (good_u, good_w + ["A,300,400,1,d,b,control"], "two dates or two roles"),
                (good_u, good_w + ["A,300,400,1,e,c,control"], "has the dates d, e")):
            code, out, err = self.run_it(used, windows)
            self.assertEqual((code, out), (2, ""), word)
            self.assertIn(word, err)
        for bad in ("NaN", "bad", DAY + "10:00:00.0000009", DAY + "10:00:00.2+01:00:00.1",
                    DAY + "10:00.2Z", DAY + "10:00:00.0xZ"):
            code, out, err = self.run_it(good_u + [f"A,{bad},2000000000,search,read,,x"], good_w)
            self.assertEqual((code, out), (2, ""), bad)
            self.assertIn("used.csv line 3:", err)
        self.assertIn("no column stream", self.run_it(good_u, good_w, head="recording," + USED[7:])[2])
        self.assertIn("write role:purpose", self.run_it(good_u, good_w, "--exclude", "target")[2])
        self.assertEqual(ao.main([str(self.dir / "used.csv"), str(self.dir / "absent.csv")]), 2)

    def test_the_tables_stay_as_they_are(self):
        self.text(["A,0,10,search,read,,x"], ["A,0,300,1,d,b,target"], "--exclude", "any:any")
        self.assertEqual((self.dir / "windows.csv").read_text(), WINDOWS + "\nA,0,300,1,d,b,target\n")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["used.csv", "windows.csv"])


if __name__ == "__main__":
    unittest.main()
