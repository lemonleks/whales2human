"""Synthetic tests for the 2015 transfer, without reading the source releases."""

from datetime import date, timedelta
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
# Load the local followup before check puts five-dives (also with followup.py) first.
import followup
import check
from check import match


class Transfer(unittest.TestCase):
    def test_workbook_day_and_boat_clock(self):
        day = check.MARCH31
        serial = (day - date(1899, 12, 30)).days
        self.assertTrue(check.same_day(str(serial + 0.6), day))
        self.assertFalse(check.same_day(serial + 1, day))
        self.assertFalse(check.same_day(None, day))
        self.assertEqual(check.camera_start(match.start("test_20150331_121820")),
                         check.ORIGIN["090b"])

    def test_duplicate_window(self):
        a = np.arange(24) * 2
        trains = {1: match.train(a), 2: match.train(a[4:] + 3)}
        self.assertEqual(check.repeated(trains), {(1, 2)})
        trains[2] = match.train([*a[5:], 49])
        self.assertFalse(check.repeated(trains))

    def test_wear_and_opening_are_separate(self):
        wear = {t: (1000, 2000) for t in ("090a", "090b", "090c")}
        ends = {("090c", 1200): 1800}
        def cover(t):
            return check.coverage(check.ORIGIN["090c"] + timedelta(seconds=t), ends, wear)
        self.assertEqual(cover(1000), (["090c"], []))
        self.assertEqual(cover(1080)[1], list(ends))
        self.assertEqual(cover(1920)[1], list(ends))
        self.assertFalse(cover(1921)[1])
        self.assertFalse(cover(2000)[0])

    @staticmethod
    def result(first, tag="090b", rival=8, rev=8):
        key = tag, 2000
        other = "090a", 2000
        return check.decide(first, 20, {key: (12, 0, 1), other: (rival, 0, 0)},
                            {key: (rev, 0, 0), other: (1, 0, 0)})

    def test_thresholds_and_clock_boundary(self):
        expected = check.ORIGIN["090b"] + timedelta(seconds=2000, milliseconds=5)
        for sign in (-1, 1):
            self.assertTrue(self.result(expected + timedelta(seconds=sign * 120)).linked())
            self.assertFalse(self.result(expected + timedelta(seconds=sign * 120.005)).linked())
        self.assertFalse(self.result(expected, rival=9).timing)
        self.assertFalse(self.result(expected, rev=9).timing)
        self.assertFalse(self.result(expected, rival=12).timing)
        self.assertFalse(self.result(expected).linked(150))

    def test_date_and_unknown_origin_never_rescue_a_match(self):
        wrong = self.result(check.ORIGIN["090b"] + timedelta(days=1))
        self.assertTrue(wrong.timing)
        self.assertFalse(wrong.same_date)
        self.assertFalse(wrong.linked())
        unknown = self.result(check.ORIGIN["078a"], tag="078c")
        self.assertTrue(unknown.timing and unknown.same_date)
        self.assertFalse(unknown.linked())

    def test_restricting_the_panel_changes_the_competition(self):
        a = match.train(np.cumsum(np.random.default_rng(21).uniform(0.35, 1.4, 48)))
        b = match.train(np.arange(22) * 3)
        dives = {("090a", 0): a, ("090b", 0): b, ("085a", 0): a}
        result = {mode: r for mode, r, _, _ in check.search(check.ORIGIN["090a"], a, dives)}
        self.assertFalse(result["main"].timing)
        self.assertTrue(result["090"].linked())

    def test_later_windows_are_half_open_and_clipped(self):
        times = np.array([599.8, 600, 620, 1199.8, 1200, 1201])
        np.testing.assert_array_equal(check.window(times, 600, 1400)[1], [600, 620, 1199.8])
        np.testing.assert_array_equal(check.window(times, 600, 620)[1], [600])

    def test_later_clock_and_competing_window_from_the_same_dive(self):
        marks = np.cumsum(np.random.default_rng(42).uniform(0.35, 1.4, 48))
        marks -= marks[0]
        boat = match.train(marks)
        first = check.ORIGIN["090c"] + timedelta(seconds=1312)
        groups = {delay: {("090c", 100 + delay): match.train(marks + 112 + delay),
                          ("090a", 100 + delay): match.train(np.arange(22) * 3 + 100 + delay)}
                  for delay in (600, 1200)}
        rows = followup.compare((1, first, boat), groups)
        main = {d: r for d, mode, r, _, _ in rows if mode == "main"}
        self.assertTrue(main[1200].linked())
        self.assertFalse(main[600].linked())
        self.assertEqual(main["all"].next_dive, 48)
        self.assertFalse(main["all"].timing)

    def test_original_seconds_respect_inclusive_boundaries(self):
        b = np.array([0., 1.])
        for shift in (0., 600.):
            t = np.array([0.030, 0.970]) + shift
            self.assertEqual(followup.unrounded_fit(b, t)["fixed"], (2, 0, int(shift * 200)))
            t[1] -= 0.00001
            self.assertEqual(followup.unrounded_fit(b, t)["fixed"][0], 1)

    def test_decision(self):
        days = {1, 2}
        self.assertEqual(check.verdict(days, [], days), "transfer on this panel")
        self.assertEqual(check.verdict(days, [7], days), "wrong-day pass")
        self.assertEqual(check.verdict({1}, [], days), "target missed")
        self.assertEqual(check.verdict({1}, [], {1}), "coverage inconclusive")


if __name__ == "__main__":
    unittest.main()
