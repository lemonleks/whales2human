"""Offline tests of lean.py on made-up records. No table of the repository is scored here.

    python3 -I experiments/onset-lean/test_lean.py
"""
import random
import sys
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lean
from lean import ob


def recording(name, seconds, listeners, bouts, seed):
    """A made-up recording: listeners with random clicks in runs, so that the minute before says something of the next"""
    rng = random.Random(seed)
    rec = ob.Recording(name, "2022", seconds, 0.0)
    n = -(-seconds // ob.BIN)
    for k in range(listeners):
        steps, on = [], rng.random() < 0.5
        for _ in range(n):
            if rng.random() < 0.15:
                on = not on
            steps.append(rng.choice((2, 3, 5)) if on else rng.choice((0, 0, 1)))
        rec.bearings.append(40.0 * k)
        rec.steps.append(steps)
    rec.bouts = [(float(b), b + 20.0, 1.0) for b in bouts]
    return rec


def study_of(*recs):
    by_name = ob.prepared({r.name: r for r in recs})
    return ob.make_study(by_name, random.Random(0), "fixed", own=True)


def by_hand(rec):
    """B, Q and C of every whole second, straight from the clicks, and both least squares in fractions"""
    active = [[c >= 2 for c in s] for s in rec.steps]
    rows = []
    for u in range(ob.EDGE, rec.seconds - ob.EDGE + 1):
        j = round(u / ob.BIN)
        b = sum(sum(a[j - 12:j]) for a in active)
        q = sum(sum(a[j - 3:j]) for a in active)
        c = sum(sum(a[j:j + 12]) for a in active) - b
        rows.append((j, b, q, c))
    n = len(rows)
    mean = lambda k: Fraction(sum(r[k] for r in rows), n)
    mb, mq, mc = mean(1), mean(2), mean(3)
    sbb = sum((r[1] - mb) ** 2 for r in rows)
    sqq = sum((r[2] - mq) ** 2 for r in rows)
    sbq = sum((r[1] - mb) * (r[2] - mq) for r in rows)
    sbc = sum((r[1] - mb) * (r[3] - mc) for r in rows)
    sqc = sum((r[2] - mq) * (r[3] - mc) for r in rows)
    slope = sbc / sbb if sbb else Fraction(0)
    det = sbb * sqq - sbq ** 2
    if det:
        b2, q2 = (sbc * sqq - sqc * sbq) / det, (sqc * sbb - sbc * sbq) / det
    else:
        b2, q2 = slope, Fraction(0)
    one = {j: c - mc - slope * (b - mb) for j, b, q, c in rows}
    two = {j: c - mc - b2 * (b - mb) - q2 * (q - mq) for j, b, q, c in rows}
    return rows, one, two


class Forecast(unittest.TestCase):
    def setUp(self):
        self.rec = recording("x_20220103T000000", 533, 3, [100, 300], 1)
        self.study = study_of(self.rec)

    def test_residuals_are_those_of_least_squares_by_hand(self):
        rows, one, two = by_hand(self.rec)
        ln = lean.line(self.rec.table)
        for j in sorted(one):
            r1, r2 = ln.residuals(j)
            self.assertAlmostEqual(r1, float(one[j]), places=9)
            self.assertAlmostEqual(r2, float(two[j]), places=9)

    def test_the_seconds_are_those_of_the_plan(self):
        rows, _, _ = by_hand(self.rec)
        self.assertEqual(len(rows), 533 - 119)
        self.assertEqual(lean.line(self.rec.table).n, 414)
        short = recording("x_20220104T000000", 293, 1, [], 2)
        study_of(short)
        self.assertEqual(lean.line(short.table).n, 174)

    def test_residuals_sum_to_zero_and_know_nothing_of_the_level_before(self):
        t, ln = self.rec.table, lean.line(self.rec.table)
        sums = [0.0] * 5
        for j in t.onsets():
            r1, r2 = ln.residuals(j)
            for k, v in enumerate((r1, r1 * t.busy(j), r2, r2 * t.busy(j), r2 * t.busy(j, 3))):
                sums[k] += v
        for s in sums:
            self.assertAlmostEqual(s, 0.0, places=6)

    def test_score_is_the_sum_of_residuals_over_twelve_times_the_cases(self):
        _, one, two = by_hand(self.rec)
        got = lean.forecast(self.study)
        at = [round(b / ob.BIN) for b in (100, 300)]
        self.assertAlmostEqual(got["score H"], float(sum(one[i] for i in at)) / (12 * 2 * 3), places=9)
        self.assertAlmostEqual(got["score H2"], float(sum(two[i] for i in at)) / (12 * 2 * 3), places=9)

    def test_a_listener_that_never_changes_has_no_line(self):
        rec = recording("x_20220105T000000", 293, 1, [100], 3)
        rec.steps[0] = [3] * len(rec.steps[0])
        study = study_of(rec)
        ln = lean.line(rec.table)
        self.assertEqual((ln.bb, ln.det), (0, 0))
        self.assertEqual(ln.residuals(20), (0.0, 0.0))
        got = lean.forecast(study)
        self.assertEqual((got["H"], got["H2"]), (1.0, 1.0))        # one week with a sum of zero is on both sides

    def test_without_the_15_s_h2_is_h(self):
        """A recording where the 15 s before is always the minute before over four has no plane, and H2 falls back"""
        ln = lean.line(self.rec.table)
        kept = (ln.qq, ln.bq, ln.qc, ln.det)
        ln.det = 0
        try:
            for j in (20, 40, 60):
                self.assertEqual(ln.residuals(j)[0], ln.residuals(j)[1])
        finally:
            ln.qq, ln.bq, ln.qc, ln.det = kept

    def test_a_sum_at_zero_counts_on_both_sides(self):
        self.assertEqual(lean.range0([0.0, 0.0, 0.0]), 1.0)
        self.assertEqual(lean.range0([1e-12, -1e-12]), 1.0)
        self.assertEqual(lean.range0([1.0, 2.0, 3.0]), 0.0)

    def test_the_forecast_takes_no_random_number(self):
        state = random.getstate()
        lean.forecast(self.study)
        self.assertEqual(random.getstate(), state)


class Counting:
    """A source of random numbers that writes down what it was asked"""

    def __init__(self):
        self.asked = []

    def randrange(self, n):
        self.asked.append(n)
        return 0


class Matched(unittest.TestCase):
    def setUp(self):
        # a name of its own: onset_bench keeps the beginnings of a name and a length. Seed: 24 or 26 steps give other moments.
        self.long = recording("x_20220106T000000", 533, 2, [70, 250], 318)
        self.short = recording("x_20220110T000000", 293, 2, [150], 5)
        self.study = study_of(self.long, self.short)

    def candidates(self, rec, i, at):
        """The onset steps that G2 and G3 may draw for the beginning at step i, straight from the clicks"""
        rows = by_hand(rec)[0]
        level = {j: (b, q) for j, b, q, _ in rows}
        away = [j for j, b, _, _ in rows if b == level[i][0] and all(abs(j - k) >= 25 for k in at)]
        both = [j for j, b, q, _ in rows if (b, q) == level[i]]
        return away, both

    def bands(self, seed):
        """The score and the 200 sets of G2 and of G3 as lean.matched hands them to the band, and the same by hand"""
        with mock.patch.object(ob, "band_one", lambda score, sets: (score, sets)):
            got = lean.matched(self.study, random.Random(seed))
        away, near = [], []
        kept, every = [0, 0], [0, 0]
        for u in self.study.units:
            change = {j: c for j, _, _, c in by_hand(u.rec)[0]}
            for i in u.marks.at:
                a, b = self.candidates(u.rec, i, u.marks.at)
                near.append([change[j] for j in b])
                every = [every[0] + change[i], every[1] + 2]
                if a:
                    away.append([change[j] for j in a])
                    kept = [kept[0] + change[i], kept[1] + 2]
        rng = random.Random(seed)
        hand = {}
        for key, lists, (score, cases) in (("G2", away, kept), ("G3", near, every)):
            hand[key] = ((score, cases), [(sum(v[rng.randrange(len(v))] for v in lists), cases) for _ in range(ob.SETS)])
        return got, hand

    def test_draws_are_g2_first_then_g3_by_recording_and_beginning(self):
        rng = Counting()
        got = lean.matched(self.study, rng)
        away, near, left = [], [], 0
        for u in self.study.units:
            for i in u.marks.at:
                a, b = self.candidates(u.rec, i, u.marks.at)
                near.append(len(b))
                if a:
                    away.append(len(a))
                    left += 2
        self.assertEqual(rng.asked, away * ob.SETS + near * ob.SETS)
        self.assertEqual(got["left G2"], left / 6)

    def test_g2_is_the_beginnings_it_keeps_against_moments_25_steps_from_every_beginning(self):
        self.assertEqual([u.marks.at for u in self.study.units], [[14, 50], [30]])
        got, hand = self.bands(7)
        self.assertEqual(got["G2"], hand["G2"])
        self.assertNotEqual(hand["G2"][0], hand["G3"][0])          # a beginning is left out, and the score shows it
        self.assertGreater(len(set(hand["G2"][1])), 1)
        self.assertEqual(lean.matched(self.study, random.Random(7))["G2"], ob.band_one(*hand["G2"]))
        for u in self.study.units:
            for i in u.marks.at:
                away, _ = self.candidates(u.rec, i, u.marks.at)
                for j in away:
                    for k in u.marks.at:
                        self.assertGreaterEqual(abs(j - k), 25)
                        # neither minute of the moment holds a step of a response of 13 steps from floor(begin / 5)
                        self.assertTrue(j + 11 < k - 1 or j - 12 > k + 12)

    def test_the_middle_of_a_short_recording_has_no_moment_and_is_left_out(self):
        short = [u for u in self.study.units if u.rec is self.short][0]
        self.assertEqual(short.marks.at, [30])
        self.assertEqual(self.candidates(self.short, 30, [30])[0], [])
        only = study_of(recording("x_20220110T000000", 293, 2, [150], 5))
        got = lean.matched(only, random.Random(1))
        self.assertEqual((got["left G2"], got["G2"]), (0.0, 1.0))

    def test_g3_is_every_beginning_against_moments_of_both_levels_its_own_second_among_them(self):
        got, hand = self.bands(7)
        self.assertEqual(got["G3"], hand["G3"])
        self.assertGreater(len(set(hand["G3"][1])), 1)
        self.assertEqual(lean.matched(self.study, random.Random(7))["G3"], ob.band_one(*hand["G3"]))
        for u in self.study.units:
            t = u.table
            for i in u.marks.at:
                moments = lean.both(t)[t.busy(i), t.busy(i, 3)]
                self.assertIn(i, moments)
                self.assertEqual(moments, self.candidates(u.rec, i, u.marks.at)[1])

    def test_a_planted_silence_is_read_by_the_line(self):
        """The comparisons read the records with the response in them: a new table gets a new line"""
        study = study_of(self.long, self.short)
        before = lean.forecast(study)["score H"]
        ob.plant(study, "silence", random.Random(3), 1.0)
        for u in study.units:
            self.assertIsNone(getattr(u.table, "line", None))
        self.assertLess(lean.forecast(study)["score H"], before)


class Verdicts(unittest.TestCase):
    def test_what_is_not_judged_is_not_said_to_come_out(self):
        self.assertIs(lean.verdict([True, True]), True)
        self.assertIs(lean.verdict([True, None]), None)
        self.assertIs(lean.verdict([None, None]), None)
        self.assertIs(lean.verdict([None, False, True]), False)
        self.assertIs(lean.verdict(c for c in (None, False)), False)

    def test_a_cell_that_is_not_the_kept_one_stops_the_program_and_is_named(self):
        res = [{k: p <= 0.05 if k.startswith("rule") else p for k in lean.planted.JUDGED} for p in (0.01, 0.05, 0.2)]
        for label in (None, "silence at 5%"):
            kept = {("M-", label, k): 2 for k in lean.planted.JUDGED}
            self.assertIsNone(lean.stop_if_off(res, kept, "M-", label))
            kept["M-", label, "G+"] = 3
            self.assertEqual(lean.off_kept(res, kept, "M-", label), ["G+ here 2, kept 3"])
            with self.assertRaises(SystemExit) as stop:
                lean.stop_if_off(res, kept, "M-", label)
            for part in (label or "nothing there", "world M-", "G+ here 2, kept 3"):
                self.assertIn(part, stop.exception.code)


if __name__ == "__main__":
    unittest.main()
