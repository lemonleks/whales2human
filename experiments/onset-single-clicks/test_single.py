"""Made-up numbers for the single-click onset reading. Standard library and numpy."""
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import single


class Weeks(unittest.TestCase):
    def test_two_clocks_agree(self):
        for stamp in (
            "20171126T013956Z",
            "20191028T151956Z",
            "20220107T024110Z",
            "20230601T000000Z",
            "20250412T042124Z",
        ):
            self.assertEqual(single.week_of(stamp), single.week_datetime(stamp))


class Geometry(unittest.TestCase):
    def test_turn_matches_the_lambda(self):
        self.assertEqual(single.wrap180(180), -180.0)
        self.assertEqual(single.wrap180(-180), -180.0)
        self.assertEqual(single.wrap180(-190), 170.0)
        self.assertEqual(single.wrap180(10), 10.0)


class Screens(unittest.TestCase):
    def ok(self, **kw):
        base = dict(dep="BLE2018-384", stamp="20180101T000000Z",
                    water_from="20170101T000000Z", water_until="20190101T000000Z",
                    noise=-50.0, fit=80.0, kind="sperm")
        base.update(kw)
        return single.first_failure(**base)

    def test_bounds_and_order(self):
        self.assertIsNone(self.ok())
        self.assertEqual(self.ok(stamp="20161231T000000Z"), "out_of_water")
        self.assertIsNone(self.ok(stamp="20190101T000000Z"))
        self.assertEqual(self.ok(stamp="20190101T000001Z"), "out_of_water")
        self.assertEqual(self.ok(stamp="not-a-stamp"), "bad_stamp")
        self.assertEqual(self.ok(water_from=None), "no_lays")
        self.assertIsNone(self.ok(noise=-40.0))
        self.assertEqual(self.ok(noise=-39.9), "noise")
        self.assertIsNone(self.ok(fit=70.0))
        self.assertEqual(self.ok(fit=69.9), "fit")
        self.assertEqual(self.ok(fit=-1.0), "fit")
        self.assertEqual(self.ok(kind="other"), "day_kind")
        self.assertIsNone(self.ok(kind=""))
        self.assertEqual(self.ok(noise=None), "no_length")

    def test_virginia_cuts_keep_their_order(self):
        late = "20210101T000000Z"
        self.assertEqual(self.ok(dep="VAC2019-510", stamp="20200630T164700Z", water_until=late), "named_lift")
        self.assertEqual(self.ok(dep="VAC2019-510", stamp="20200607T124700Z", water_until=late), "moved_hydrophone")
        self.assertIsNone(self.ok(dep="VAC2019-510", stamp="20200607T124659Z", water_until=late))
        # The examined-case screen does not use the moved-hydrophone cut.
        self.assertTrue(single.design_rec_ok("VAC2019-510", "20200607T124700Z", -50.0, 80.0, "sperm"))
        self.assertFalse(single.design_rec_ok("VAC2019-510", "20200630T164700Z", -50.0, 80.0, "sperm"))

    def test_mins_kept(self):
        self.assertEqual(single.mins_kept(293), 5)
        self.assertEqual(single.mins_kept(299), 5)
        self.assertEqual(single.mins_kept(292), 4)
        self.assertEqual(single.mins_kept(533), 8)
        self.assertEqual(single.mins_kept(1139), 19)
        self.assertEqual(single.mins_kept(1140), 19)


class Beginnings(unittest.TestCase):
    def test_window_and_quiet(self):
        length = 400
        self.assertEqual(len(single.beginnings_of([(60.0, 80.0, 5.0)], length)), 1)
        self.assertEqual(len(single.beginnings_of([(59.9, 80.0, 5.0)], length)), 0)
        self.assertEqual(len(single.beginnings_of([(340.0, 360.0, 5.0)], length)), 1)
        self.assertEqual(len(single.beginnings_of([(340.1, 360.0, 5.0)], length)), 0)
        both = [(100.0, 120.0, 5.0), (190.0, 210.0, 5.0)]
        self.assertEqual(len(single.beginnings_of(both, length)), 1)
        later = [(100.0, 120.0, 5.0), (190.1, 210.0, 5.0)]
        self.assertEqual(len(single.beginnings_of(later, length)), 2)
        # A row that is not itself a beginning still moves the quiet clock.
        self.assertEqual(len(single.beginnings_of([(30.0, 40.0, 5.0), (100.0, 120.0, 5.0)], length)), 0)
        same = [(100.0, 140.0, 6.0), (100.0, 130.0, 5.0)]
        got = single.beginnings_of(same, length)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0][1], 130.0)

    def test_examined_filter_and_recompute(self):
        rows = [(100.0, 120.0, 5.0, 0.01, 0.0), (150.0, 170.0, 5.0, 0.01, 0.0)]
        deciding = single.reading_beginnings(rows, 400, [100.0], False)
        self.assertEqual(deciding, [])
        again = single.recomputed_beginnings(rows, 400, [100.0])
        self.assertEqual([row[0] for row in again], [150.0])
        self.assertEqual(single.reading_beginnings(rows, 400, [], True), [])
        self.assertFalse(single.is_near(102.01, [100.0]))
        self.assertTrue(single.is_near(102.0, [100.0]))


class Steps(unittest.TestCase):
    def test_bins_and_no_half_second_deletion(self):
        counts = single.step_counts([0.0, 1.0, 4.999, 5.0], 10)
        self.assertTrue(np.array_equal(counts, [3, 1]))
        self.assertTrue(np.array_equal(single.active_steps(counts), [True, False]))
        near = single.step_counts([100.0, 100.1], 200)
        self.assertEqual(int(near[20]), 2)
        self.assertEqual(single.onset_step(2.5), 0)
        self.assertEqual(single.onset_step(7.5), 2)


class Whales(unittest.TestCase):
    def test_propeller_needs_both(self):
        whales = [
            {"recording": "a", "whale": "1", "uneven": "8"},
            {"recording": "a", "whale": "2", "uneven": "8"},
            {"recording": "a", "whale": "3", "uneven": "7.9"},
            {"recording": "a", "whale": "4", "uneven": ""},
        ]
        beats = [
            {"recording": "a", "whale": "1", "power": "6"},
            {"recording": "a", "whale": "2", "power": "5.99"},
            {"recording": "a", "whale": "3", "power": "9"},
        ]
        self.assertEqual(single.propeller_ids(whales, beats), {("a", 1)})
        beats.append({"recording": "a", "whale": "1", "power": "9"})
        self.assertEqual(single.propeller_ids(whales, beats), {("a", 1)})

    def test_double_click_scope(self):
        whales = [{"recording": "a", "whale": "1", "interval": "1.4", "low": "0.9"}]
        self.assertEqual(single.double_ids("VAC2018-510", whales, True), {("a", 1)})
        self.assertEqual(single.double_ids("VAC2018-506", whales, True), set())
        self.assertEqual(single.double_ids("VAC2018-506", whales, False), {("a", 1)})
        self.assertEqual(single.double_ids("BLE2018-384", whales, False), set())
        empty = [{"recording": "a", "whale": "1", "interval": "", "low": "0.95"}]
        self.assertEqual(single.double_ids("VAC2018-510", empty, False), set())

    def test_examined_case(self):
        recordings = [{
            "stamp": "20180101T000000Z", "length": 300, "noise": -50.0, "fit": 80.0,
            "kind": "sperm", "failure": None, "week": 1,
        }]
        slow = [{"recording": "20180101T000000Z", "begin": "90", "bearing": "0"}]
        whale = {"recording": "20180101T000000Z", "whale": "1", "bearing": "40", "interval": "", "low": ""}
        cases, begins, _place = single.examined_from_rows("BLE2018-384", "Blake", recordings, slow, [whale])
        self.assertEqual(cases, 1)
        self.assertEqual(begins["20180101T000000Z"], {90.0})
        close = dict(whale, bearing="10")
        cases, begins, _place = single.examined_from_rows("BLE2018-384", "Blake", recordings, slow, [close])
        self.assertEqual(cases, 0)
        doubled = dict(whale, interval="1.5", low="0.95")
        cases, _b, _p = single.examined_from_rows("VAC2018-510", "Virginia Canyons", recordings, slow, [doubled])
        self.assertEqual(cases, 0)
        cases, _b, _p = single.examined_from_rows("VAC2018-506", "Virginia Canyons", recordings, slow, [doubled])
        self.assertEqual(cases, 1)


class Match(unittest.TestCase):
    def test_circular_median(self):
        self.assertAlmostEqual(single.circular_median([10, 11, 12]), 11.0)
        self.assertAlmostEqual(single.circular_median([170, -170]), -180.0)
        self.assertIsNone(single.circular_median([0, 90, 180, -90]))

    def test_greedy_is_one_to_one(self):
        published = [("a", 0.0, 10.0), ("a", 5.0, 20.0)]
        rebuilt = [("a", 0.5, 12.0), ("a", 5.2, 0.0)]
        deltas = single.greedy_deltas(published, rebuilt)
        self.assertEqual(sorted(round(v, 6) for v in deltas), [-2.0, 20.0])
        crowded = [("a", 0.1, 1.0), ("a", 0.2, 5.0)]
        self.assertEqual(single.greedy_deltas([("a", 0.0, 0.0)], crowded), [-1.0])


class Decision(unittest.TestCase):
    def test_rule1(self):
        fine = {"R": 400, "U": 400}
        self.assertEqual(single.rule1_reasons(True, 8, fine, 1000), [])
        self.assertIn("pipeline check failed", single.rule1_reasons(False, 8, fine, 1000))
        self.assertTrue(any("generous" in r for r in single.rule1_reasons(True, 8, {"R": 455, "U": 400}, 1000)))
        self.assertEqual(single.rule1_reasons(True, 8, {"R": 345, "U": 345}, 1000), [])
        self.assertIn("fewer than 8 weeks", single.rule1_reasons(True, 7, fine, 1000))
        self.assertTrue(any("silence" in r for r in single.rule1_reasons(True, 8, fine, 999)))
        self.assertIn("no study", single.rule1_reasons(True, 0, None, None))

    def test_rule2(self):
        self.assertEqual(single.rule2(0.05, 0), "found")
        self.assertEqual(single.rule2(0.05 + 1e-12, 0), "found")
        speech = "nothing found, and the test speaks against a net silence of one listener in ten"
        self.assertEqual(single.rule2(0.2, 1600), speech)
        self.assertEqual(single.rule2(0.2, 1599), "open")


class Scores(unittest.TestCase):
    def test_hand_worked_h2(self):
        class Duck:
            change = [1, 0, 2]

            def onsets(self):
                return [0, 1, 2]

            def busy(self, j, before=12):
                if before == 3:
                    return [0, 0, 2][j]
                return [0, 1, 3][j]

        _ob, lean, flip = single.scores()
        one, two = lean.Line(Duck()).residuals(2)
        self.assertAlmostEqual(one, 2.0 / 7.0)
        self.assertAlmostEqual(two, 0.0)
        num = [0.2, -0.5, 0.1, 0.4, -0.3]
        self.assertEqual(single.f_p(num), flip.p_flipped(num))
        self.assertEqual(single.f_p([1.0]), 1.0)
        self.assertFalse(flip.found_flipped([0.0]))

    def test_zero_recording_scores_zero(self):
        steps = [[0] * 40]
        got = single.h2_score([(1, steps, 200, [60.0])])
        self.assertEqual(got["points"], 0.0)
        self.assertEqual(got["p"], 1.0)
        self.assertEqual(got["cases"], 1)
        self.assertEqual(got["dropped"], 0)

    def test_ring_of_one_keeps_nothing(self):
        ob, _lean, _flip = single.scores()
        recs = {"a": ob.Recording("20200101T000000Z", "DEP", 500)}
        recs["a"].bouts = [(100.0, 140.0, 5.0)]
        recs["a"].steps = [[0] * 120]
        recs["a"].bearings = [0.0]
        rings = ob.Rings(recs, random.Random(0))
        self.assertIsNone(rings.get("a", 1))


class ReleaseRules(unittest.TestCase):
    def test_listener_limits(self):
        listeners = single.slow_mod().listeners

        def train(gaps, bearing):
            times = np.cumsum(np.r_[0.0, gaps])
            return times, np.full(len(times), bearing)

        def good(n_good, n_bad):
            return [0.5] * n_good + [3.0] * n_bad

        times, az = train(good(20, 9), 0.0)
        self.assertEqual(len(listeners(times, az, [])), 1)
        times, az = train(good(19, 10), 0.0)
        self.assertEqual(len(listeners(times, az, [])), 0)
        times, az = train(good(20, 8), 0.0)
        self.assertEqual(len(times), 29)
        self.assertEqual(len(listeners(times, az, [])), 0)
        times, az = train([0.1] * 29, 0.0)
        self.assertEqual(len(listeners(times, az, [])), 0)
        times, az = train(good(20, 9), 15.0)
        self.assertEqual(len(listeners(times, az, [0.0])), 0)
        times, az = train(good(20, 9), 16.0)
        self.assertEqual(len(listeners(times, az, [0.0])), 1)
        t0, a0 = train(good(20, 9), 0.0)
        t1, a1 = train(good(20, 9), 30.0)
        heard = listeners(np.r_[t0, t1], np.r_[a0, a1], [])
        self.assertEqual(len(heard), 2)

    def test_bout_gap_is_the_fourth_field(self):
        times = np.arange(6) * 5.0
        rows = single.slow_mod().bouts(times, np.zeros(6), np.full(6, 20.0), np.full(6, 0.8))
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0][3], 5.0)
        self.assertEqual(rows[0][0], 0.0)

    def test_admission(self):
        def row(loud=20.0, alike=0.5, scale=1.0, bearing=0.0):
            return {
                "loud": np.array([loud]),
                "alike": np.array([alike]),
                "x": np.array([scale]),
                "y": np.array([0.0]),
                "up": np.array([0.0]),
                "bearing": np.array([bearing]),
            }
        self.assertTrue(bool(single.admit_mask(row())[0]))
        self.assertFalse(bool(single.admit_mask(row(loud=11.8))[0]))
        self.assertFalse(bool(single.admit_mask(row(alike=0.4))[0]))
        self.assertFalse(bool(single.admit_mask(row(scale=1.12))[0]))
        self.assertFalse(bool(single.admit_mask(row(bearing=np.nan))[0]))


class Files(unittest.TestCase):
    def test_plan_hash_list(self):
        parquet, csvs = single.listed_hashes()
        self.assertEqual(len(parquet), 32)
        self.assertEqual(len(csvs), 9)
        self.assertNotIn("noise.parquet", parquet)
        self.assertTrue(parquet["2022.parquet"].startswith("cab02a3e"))

    def test_npz_roundtrip_without_pickle(self):
        handle = tempfile.NamedTemporaryFile(suffix=".npz", delete=False)
        path = Path(handle.name)
        handle.close()
        try:
            np.savez(path, schema=np.int64(1), sha256=np.array("abc"), name=np.array(["20180101T000000Z"], dtype="U32"), counts=np.array([2, 0, 3], dtype=np.int32))
            got = np.load(path, allow_pickle=False)
            self.assertEqual(int(got["schema"]), 1)
            self.assertEqual(str(got["sha256"].item()), "abc")
            self.assertEqual(int(got["counts"][0]), 2)
            got.close()
        finally:
            path.unlink(missing_ok=True)

    def test_score_guard(self):
        added = subprocess.check_output(
            ["git", "log", "--diff-filter=A", "--format=%H", "--", "experiments/onset-single-clicks/plan.md"],
            cwd=single.repo(), text=True,
        ).strip().splitlines()
        commit = added[-1]
        parent = subprocess.check_output(["git", "rev-parse", commit + "^"], cwd=single.repo(), text=True).strip()
        with self.assertRaises(SystemExit) as bad:
            single.command_score("/no/such/data", "/no/such/derived", 1, "deadbeef", "no")
        self.assertIn("confirmation", str(bad.exception))
        with self.assertRaises(SystemExit) as missing:
            single.require_plan(parent, single.CONFIRM)
        self.assertIn("frozen rule", str(missing.exception))
        single.require_plan(commit, single.CONFIRM)

    def test_worker_unknown_kind_writes_error(self):
        folder = Path(tempfile.mkdtemp())
        job = folder / "job.json"
        out = folder / "out.json"
        job.write_text("{}")
        try:
            single._worker_entry("nope", str(job), str(out))
            got = json.loads(out.read_text())
            self.assertIn("unknown worker", got["error"])
            mapped = single._subprocess_map("nope", [{"k": 1}, {"k": 2}], 2)
            self.assertEqual([row["error"] for row in mapped], ["unknown worker nope", "unknown worker nope"])
        finally:
            for path in folder.iterdir():
                path.unlink()
            folder.rmdir()


class Callers(unittest.TestCase):
    def test_frame_share_caps_at_one(self):
        self.assertEqual(single.frame_share(10, 4), 1.0)
        self.assertEqual(single.frame_share(1, 4), 0.25)
        self.assertEqual(single.frame_share(0, 4), 0.0)
        self.assertEqual(single.frame_share(3, 0), 0.0)

    def test_sounder_limits(self):
        self.assertTrue(single.is_sounder(0.009, 6.0))
        self.assertFalse(single.is_sounder(0.01, 6.0))
        self.assertTrue(single.is_sounder(0.0, float("6.02")))
        self.assertTrue(single.is_sounder(0.0, float("5.98")))
        self.assertFalse(single.is_sounder(0.0, 6.03))

    def test_marked_majority(self):
        self.assertFalse(single.marked_majority(1, 2))
        self.assertTrue(single.marked_majority(2, 3))
        self.assertFalse(single.marked_majority(0, 0))
        self.assertTrue(single.marked_majority(1, 1))

    def test_screens_at_their_limits(self):
        # Sounder wins over a marked majority and over a Virginia steady failure.
        self.assertEqual(single.classify_row("VAC2018-510", 0.001, 6.0, 3, 3, True), (1, 0, 1))
        # Exactly half of the window stays. Two of three is screen 2 and still excludes.
        self.assertEqual(single.classify_row("BLE2018-384", 0.05, 5.0, 2, 4, True), (0, 1, 1))
        self.assertEqual(single.classify_row("VAC2018-510", 0.2, 5.0, 2, 3, True), (2, 0, 1))
        # No click in the window is not a majority.
        self.assertEqual(single.classify_row("BLE2018-384", 0.05, 5.0, 0, 0, True), (0, 1, 1))
        # Version 1 keeps a Virginia row only when scatter is strictly under 0.06.
        self.assertEqual(single.classify_row("VAC2018-510", 0.06, 5.0, 0, 4, True), (3, 0, 0))
        under = float(np.nextafter(0.06, 0.0))
        self.assertEqual(single.classify_row("VAC2018-510", under, 5.0, 0, 4, True), (0, 1, 1))
        # The primary set does not use 0.06. A spent deployment names the screen and keeps the row.
        self.assertEqual(single.classify_row("BLE2018-384", 0.2, 5.0, 0, 4, True), (0, 1, 1))
        self.assertEqual(single.classify_row("2023", 0.001, 6.0, 5, 5, False), (1, 1, 1))
        self.assertEqual(single.classify_row("2022", 0.05, 5.0, 3, 4, False), (2, 1, 1))

    def test_window_is_closed_and_wraps(self):
        second = np.array([9.7, 10.0, 10.3, 10.3000001])
        bearing = np.array([0.0, 6.0, -6.0, 0.0])
        whale = np.array([-1, -1, -1, 1], dtype=np.int16)
        admitted = np.array([True, True, True, True])
        found, marked = single.window_counts(
            second, bearing, whale, admitted, 10.0, 10.0, 0.0, np.array([], dtype=np.int16))
        self.assertEqual((found, marked), (3, 0))
        second2 = np.array([10.0, 10.0])
        bearing2 = np.array([6.0, 6.01])
        whale2 = np.array([1, 1], dtype=np.int16)
        found, marked = single.window_counts(
            second2, bearing2, whale2, np.array([True, True]), 10.0, 10.0, 0.0, np.array([1], dtype=np.int16))
        self.assertEqual((found, marked), (1, 1))
        found, _marked = single.window_counts(
            np.array([10.0]), np.array([179.0]), whale2[:1], np.array([True]),
            10.0, 10.0, -179.0, np.array([], dtype=np.int16))
        self.assertEqual(found, 1)

    def test_centre_with_no_whale_row(self):
        heard = [(0.0, []), (20.0, [])]
        self.assertEqual(single.centres_without(heard, [6.0]), 1)
        self.assertEqual(single.centres_without(heard, [6.01]), 2)
        self.assertEqual(single.whale_bearings([
            {"recording": "a", "bearing": "1.5"},
            {"recording": "a", "bearing": "-2"},
        ]), {"a": [1.5, -2.0]})

    def test_dropped_row_blocks_the_next_beginning(self):
        dropped = (100.0, 120.0, 5.0, 0)
        blocked = (150.0, 170.0, 5.0, 1)
        self.assertEqual(single.caller_beginnings([dropped, blocked], 400), [])
        later = (190.1, 210.0, 5.0, 1)
        got = single.caller_beginnings([dropped, later], 400)
        self.assertEqual([row[0] for row in got], [190.1])


class Transform(unittest.TestCase):
    def test_rotation_reflection_or_neither(self):
        committed = [0.0, 40.0, 80.0, -40.0]
        published = [single.wrap180(c + 25.0) for c in committed]
        kind, value = single.choose_transform(published, committed)
        self.assertEqual(kind, "rotation")
        self.assertAlmostEqual(value, 25.0)
        # Both a rotation and a reflection would fit. Differences are tried first.
        kind, value = single.choose_transform([25.0, 25.0, 25.0], [0.0, 0.0, 0.0])
        self.assertEqual(kind, "rotation")
        self.assertAlmostEqual(value, 25.0)
        committed = [single.wrap180(i * 20 - 180) for i in range(18)]
        centre = 15.0
        published = [single.wrap180(centre - c) for c in committed]
        kind, value = single.choose_transform(published, committed)
        self.assertEqual(kind, "reflection")
        self.assertAlmostEqual(value, centre)
        for pub, com in zip(published, committed):
            self.assertAlmostEqual(single.apply_transform(kind, value, com), single.wrap180(pub))
        kind, value = single.choose_transform([0.0, 90.0, 180.0, -90.0], [0.0, 0.0, 0.0, 0.0])
        self.assertEqual((kind, value), (None, None))
        self.assertEqual(single.fitted_transform([(25.0, 0.0)] * 49), (None, None))
        kind, value = single.fitted_transform([(25.0, 0.0)] * 50)
        self.assertEqual(kind, "rotation")
        self.assertAlmostEqual(value, 25.0)


class Version2(unittest.TestCase):
    def test_rates_seeds_and_schema(self):
        single.check_rates()
        slow = single.slow_table_hashes()
        self.assertEqual(len(slow), 32)
        self.assertEqual(set(single.PRIMARY_16) | set(single.PRIMARY_8), set(single.PRIMARY))
        self.assertFalse(set(single.PRIMARY_16) & set(single.PRIMARY_8))
        self.assertTrue(all(start >= 30_000_000 for start in single.SEED_START.values()))
        self.assertNotIn(34_200_000, single.SEED_START.values())
        drawn = {(which, kind, world) for which, kind, _share, _count, worlds in single.SIGHT_CELLS for world in worlds}
        self.assertTrue(drawn <= set(single.SEED_START))
        side = {key for key in drawn if key[0] == "primary16"}
        self.assertEqual(side, {
            ("primary16", "nothing", "R"),
            ("primary16", "nothing", "U"),
            ("primary16", "silence10", "U"),
        })
        handle = tempfile.NamedTemporaryFile(suffix=".npz", delete=False)
        path = Path(handle.name)
        handle.close()
        try:
            np.savez(path, schema=np.int64(1))
            with self.assertRaises(SystemExit) as caught:
                single.load_npz(path, full=False)
            self.assertIn("schema", str(caught.exception))
        finally:
            path.unlink(missing_ok=True)

    def test_count_and_callers_name_no_outcome(self):
        banned = ("h2_score", "residuals", "p_flipped")
        for fn in (
            single.command_count,
            single.command_callers,
            single.command_sight,
            single._process_deployment,
        ):
            for name in banned:
                self.assertNotIn(name, fn.__code__.co_names, fn.__name__)


if __name__ == "__main__":
    unittest.main()
