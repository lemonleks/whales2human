"""Offline tests of tools/tag_onset_bench.py. Made-up numbers only. No extract is read.

    python3 -I tools/test_tag_onset_bench.py
"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tag_onset_bench as tb


def tag(name, g0, length, hunts, buzz=None, click=None, events=None):
    buzz = np.zeros(length) if buzz is None else np.asarray(buzz, dtype=np.float64)
    click = np.zeros(length) if click is None else np.asarray(click, dtype=np.float64)
    made = tb.Tag(name, g0, buzz, click, hunts, t0=g0)
    made.events = [] if events is None else events
    return made


def row(made, cues, stranger="s", kind="buzz", alts=None, alt_mean=None, buzz=None, click=None):
    return tb.Row(
        made, cues,
        made.buzz if buzz is None else buzz,
        made.click if click is None else click,
        [] if alts is None else alts,
        alt_mean, kind, stranger,
    )


class BandAndLimits(unittest.TestCase):
    def test_one_more_set(self):
        sets = [0.0] * 191 + [1.0] * 9
        self.assertEqual(tb.band_p(1.0, sets), 10 / 201)
        self.assertNotEqual(tb.band_p(1.0, sets), 9 / 200)
        # p <= .05 exactly when 9 or fewer of 200 are at least as far.
        self.assertLessEqual(tb.band_p(1.0, [0.0] * 191 + [1.0] * 9), 0.05)
        self.assertGreater(tb.band_p(1.0, [0.0] * 190 + [1.0] * 10), 0.05)

    def test_ties_and_missing_count_as_far(self):
        self.assertEqual(tb.band_p(1.0, [1.0, 0.0]), 2 / 3)
        self.assertEqual(tb.band_p(1.0, [float("nan"), 0.0]), 2 / 3)
        self.assertEqual(tb.band_p(None, [0.0, 0.0]), 1.0)
        self.assertEqual(tb.band_p(float("nan"), [5.0]), 1.0)

    def test_wilson_known_value(self):
        lo, hi = tb.wilson(100, 2000)
        self.assertAlmostEqual(lo, 0.041281, places=5)
        self.assertAlmostEqual(hi, 0.060444, places=5)
        self.assertLess(lo, 0.05)
        self.assertGreater(hi, 0.05)

    def test_honest_cut_matches_the_five_percent_rule(self):
        null = [0.01, 0.04, 0.06, 0.20, 0.50, 0.80, 0.90, 0.95, 0.99, 1.0]
        # At 0.04, 2/10 = 0.20 are found, which is more than 5%. No cut qualifies
        # except a p so small that at most 5% of these ten are at or under it.
        # Only an empty side: nothing is <= a cut below 0.01. So no cut.
        self.assertEqual(tb.honest_cut(null, [0.01, 0.5]), (None, None))
        null = [0.2, 0.4, 0.6, 0.8]
        # 0 of 4 are <= 0.1, and 0.2 finds 1/4 = 0.25. The largest cut with <= 5%
        # does not exist among the observed p's if the smallest already exceeds 5%.
        share, cut = tb.honest_cut([0.0, 0.2, 0.4, 0.6, 0.8] * 4, [0.0, 0.5])
        # 4/20 = 0.20 at the smallest p 0.0? Four copies of 0.0, so p<=0.0 finds 4/20=0.20.
        self.assertIsNone(share)
        wide = [0.01] + [0.5] * 19
        share, cut = tb.honest_cut(wide, [0.01, 0.01, 0.6])
        self.assertEqual(cut, 0.01)
        self.assertAlmostEqual(share, 2 / 3)


class AgainstZero(unittest.TestCase):
    def test_sign_test(self):
        self.assertEqual(tb.sign_p([1, 1, 1, 1, 1, 1]), 2 / 64)
        self.assertEqual(tb.sign_p([1] * 7), 2 / 128)
        self.assertEqual(tb.sign_p([1, -1, 0, 0]), 1.0)
        self.assertEqual(tb.sign_p([0, 0]), 1.0)

    def test_sign_flips_enumerate_the_observed_pattern(self):
        self.assertEqual(tb.flip_p([1, 1, 1]), 2 / 8)
        self.assertEqual(tb.flip_p([1] * 7), 2 / 128)

    def test_sign_flips_above_twelve_use_one_more_than_999(self):
        means = [1.0] * 13
        p = tb.flip_p(means)
        patterns = np.asarray(tb.flip_index(13), dtype=np.float64)
        observed = abs(sum(means))
        k = int(np.count_nonzero(np.abs(patterns @ np.asarray(means)) >= observed - 1e-12))
        self.assertEqual(p, (1 + k) / 1000)

    def test_bootstrap_of_a_positive_mean_is_zero(self):
        self.assertEqual(tb.boot_p([1, 1, 1]), 0.0)

    def test_bootstrap_counts_a_zero_draw_on_both_sides(self):
        means = [1.0, 0.0]
        p = tb.boot_p(means)
        values = np.asarray(means)
        draws = values[np.asarray(tb.boot_index(2), dtype=np.int64)].mean(axis=1)
        below = int(np.count_nonzero(draws <= 0))
        above = int(np.count_nonzero(draws >= 0))
        self.assertEqual(p, min(1.0, 2 * min(below, above) / 1000))
        self.assertGreater(below, int(np.count_nonzero(draws < 0)))


class Mappings(unittest.TestCase):
    def test_clock_picks_the_closer_candidate_and_the_earlier_tie(self):
        # Two candidates, 5,000 and 91,400, equidistant about the middle. The earlier one wins.
        made = tag("L", 200, 96001, [])
        self.assertEqual(tb.place_clock(5000, made), 5000 - 200)

    def test_clock_uses_time_of_day(self):
        made = tag("L", 100000, 20000, [])
        # 105,000 and the listener share the time of day. Index 5,000.
        self.assertEqual(tb.place_clock(105000, made), 5000)

    def test_hunt_mapping_keeps_the_fraction_and_does_not_cycle(self):
        stranger = tag("S", 1000, 5000, [(1000, 1100), (2000, 2500)], events=[(1025, 1025, 0)])
        listener = tag("L", 0, 10000, [(5000, 5400)])
        # rel = 0.25, image = 5100, index 5100. Hunt 1 has no partner.
        self.assertEqual(tb.place_hunt(1025, 0, stranger, listener), 5100)
        self.assertIsNone(tb.place_hunt(2100, 1, stranger, listener))

    def test_time_since_start_is_an_index_on_the_listener(self):
        stranger = tag("S", 1000, 5000, [])
        listener = tag("L", 0, 1000, [])
        self.assertEqual(tb._place("W0s", 1300, 1300, 0, stranger, listener), 300)
        self.assertIsNone(tb._place("W0s", 1000 + 900, 1900, 0, stranger, listener))

    def test_prefix_keeps_hunt_numbers(self):
        made = tag("L", 0, 5000, [(0, 1000), (2000, 3000)])
        short = tb.prefix_tag(made, 1500)
        self.assertEqual(len(short.hunts), 2)
        self.assertLess(short.length, 2000)
        self.assertIsNone(tb.place_hunt(2500, 1, made, short))


class ScoresAndPlants(unittest.TestCase):
    def test_after_minus_before_skips_the_cue_second(self):
        buzz = np.zeros(400)
        buzz[100] = 2
        buzz[200] = 5
        buzz[250] = 3
        click = np.zeros(400)
        click[80:100] = 1
        delta_b, delta_c = tb.score_arrays(buzz, click)
        # At 200: after is 201..320 (the 3), before is 80..199 (the 2). Click before is 20.
        self.assertEqual(delta_b[200], 3 - 2)
        self.assertEqual(delta_c[200], 0 - 20)

    def test_click_coverage_is_a_union(self):
        covered = tb.coverage([(0.0, 0.5), (0.25, 0.75)], 0, 1)
        self.assertAlmostEqual(covered[0], 0.75)

    def test_hunts_follow_the_gap_and_the_length(self):
        self.assertEqual(tb._hunts_of([(0, 400, "RC"), (1000, 1600, "RC")]), [(1000, 1600)])
        self.assertEqual(tb._hunts_of([(0, 100, "RC"), (200, 300, "RC")]), [])
        self.assertEqual(tb._hunts_of([(0, 700, "BUZZ")]), [(0, 700)])
        # A point at 700 joins 0..400 to 1000..1600. Without it the gap is 600 s and the short run is dropped.
        self.assertEqual(
            tb._hunts_of([(0, 400, "RC"), (700, 700, "BUZZ"), (1000, 1600, "RC")]),
            [(0, 1600)],
        )

    def test_silence_removes_buzzes_and_leaves_clicks(self):
        buzz = np.zeros(1000)
        buzz[250] = 1
        click = np.ones(1000)
        made = tag("L", 0, 1000, [(100, 900)], buzz=buzz, click=click)
        before = made.click.copy()
        rng = np.random.Generator(np.random.PCG64(1))
        new_b, new_c = tb.plant_counts(made, [200], rng, "silence", 1.0)
        # The buzz at 250 sat in (200, 320], so the after window of 200 loses it.
        self.assertEqual(made.buzz_count[250], 1)  # the tag itself is not edited
        self.assertLess(new_b[200], made.buzz[200])
        self.assertTrue(np.allclose(new_c, before))

    def test_hunt_end_plant_stops_at_the_hunt_and_ignores_a_gap(self):
        buzz = np.ones(1000)
        click = np.ones(1000)
        made = tag("L", 0, 1000, [(100, 900)], buzz=buzz, click=click)
        rng = np.random.Generator(np.random.PCG64(2))
        tb.plant_counts(made, [10], rng, "end", 1.0)
        # Recompute from a fresh generator and inspect the counts through a second call's effect
        # on a cue inside the hunt: scores from 500 through the hunt end are cleared.
        rng = np.random.Generator(np.random.PCG64(3))
        cleared_b, cleared_c = tb.plant_counts(made, [500], rng, "end", 1.0)
        untouched_b, untouched_c = tb.plant_counts(made, [10], np.random.Generator(np.random.PCG64(3)), "end", 1.0)
        self.assertTrue(np.allclose(untouched_b, made.buzz))
        self.assertTrue(np.allclose(untouched_c, made.click))
        self.assertLess(cleared_b[400], made.buzz[400])  # 500..900 was full of buzzes and is now in the before window of 400? 
        # Cue 400's after window is 401..520, which lost 500..520. So the after side fell.
        self.assertLess(cleared_c[400], made.click[400])


class ControlsAndComparisons(unittest.TestCase):
    def _spike_tag(self):
        # Two hunts. A spike at 500. The same fraction of the other hunt is 1300.
        length = 2000
        buzz = np.zeros(length)
        # Store the spike in the delta by putting buzzes only in the after window of 500
        # and nowhere in a control's windows. Easier: set the delta arrays on the row.
        made = tag("L", 0, length, [(200, 800), (1000, 1600)])
        return made

    def test_shift_mean_and_the_band(self):
        arr = np.zeros(1000)
        arr[200] = 4
        sets = tb.shift_means(arr, [200], [0, 10, 0], True)
        self.assertEqual(list(sets), [4, 0, 4])
        self.assertEqual(tb.band_p(4, sets), 3 / 4)

    def test_matched_seconds_stay_in_the_intervals_and_off_the_cue(self):
        made = tag("L", 0, 2000, [(200, 800), (1000, 1600)])
        rng = np.random.Generator(np.random.PCG64(7))
        kept, idx = tb.sample_controls(made, [500], rng, 300)
        self.assertEqual(list(kept), [500])
        a1, b1, a2, b2 = tb._control_bounds(made, [500])
        allowed = set(range(int(a1[0]), int(b1[0]))) | set(range(int(a2[0]), int(b2[0])))
        self.assertTrue(allowed)
        self.assertTrue(set(idx.ravel().tolist()) <= allowed)
        self.assertTrue(np.all(np.abs(idx - 500) >= tb.WINDOW))

    def test_other_hunts_use_the_same_fraction(self):
        made = self._spike_tag()
        arr = np.zeros(made.length)
        arr[500] = 5
        sets, kept = tb.other_means(arr, [500], made, np.random.Generator(np.random.PCG64(1)), 10)
        self.assertEqual(list(kept), [500])
        self.assertTrue(np.all(sets == 0))
        # Hunt-end cues sit on the other hunt's end, which is index 1600.
        arr[1600] = 7
        sets, kept = tb.other_means(arr, [800], made, np.random.Generator(np.random.PCG64(1)), 5, ends=True)
        self.assertEqual(list(kept), [800])
        self.assertTrue(np.all(sets == 7))

    def test_each_comparison_on_a_hand_made_study(self):
        made = self._spike_tag()
        arr = np.zeros(made.length)
        arr[500] = 5
        # One alternative stranger with the same cue, so every fresh draw ties the observed score.
        same = np.array([500], dtype=np.int32)
        means = {"buzz": np.array([5.0]), "click": np.array([0.0])}
        one = row(made, [500], alts=[same], alt_mean=means, buzz=arr, click=np.zeros(made.length))
        n_sets = 4
        seed = 11
        first = tb.evaluate([one], seed, n_sets)
        second = tb.evaluate([one], seed, n_sets)
        self.assertEqual(first, second)
        buzz = first["buzz"]
        self.assertEqual(buzz["Zb"]["p"], 0.0)
        self.assertEqual(buzz["Zs"]["p"], 1.0)  # one encounter cannot reach a two-sided .05, and the p is 1
        self.assertEqual(buzz["Rf"]["p"], 1.0)
        # Me drops the spike: every control is off the cue, so the sets are 0 and the observed score is 5.
        self.assertEqual(buzz["Me"]["p"], 1 / (n_sets + 1))
        self.assertEqual(buzz["Mp"]["p"], 1 / (n_sets + 1))
        self.assertEqual(buzz["Oh"]["p"], 1 / (n_sets + 1))
        # Replay the circular shifts from the same stream and demand the same p.
        rng = tb.generator(seed, 4)
        offsets = tb.draw_circular(rng, made.length, n_sets, 0)
        replay = tb.band_p(5.0, tb.shift_means(arr, [500], offsets, True))
        self.assertEqual(buzz["Ta"]["p"], replay)

    def test_constant_record_makes_every_move_a_tie_and_the_sign_a_finding(self):
        made = tag("L", 0, 2000, [(200, 800), (1000, 1600)])
        arr = np.ones(made.length)
        means = {"buzz": np.array([1.0]), "click": np.array([1.0])}
        one = row(made, [500, 600], alts=[np.array([400, 700])], alt_mean=means, buzz=arr, click=arr)
        out = tb.evaluate([one], 3, 5)["buzz"]
        self.assertEqual(out["Zb"]["p"], 0.0)
        for name in ("Ta", "Tn", "S2", "Ck", "In", "Me", "Mp", "Oh", "Rf"):
            self.assertEqual(out[name]["p"], 1.0, name)
        # S20 has no legal offset on a grid this short, so every set is missing and counts as far.
        self.assertEqual(out["S20"]["p"], 1.0)

    def test_sign_flips_and_the_sign_test_on_several_encounters(self):
        made = tag("L", 0, 2000, [(200, 800), (1000, 1600)])
        arr = np.ones(made.length)
        means = {"buzz": np.array([1.0]), "click": np.array([1.0])}
        rows = [
            row(made, [500], stranger=str(i), alts=[np.array([500])], alt_mean=means, buzz=arr, click=arr)
            for i in range(6)
        ]
        out = tb.evaluate(rows, 5, 3)["buzz"]
        self.assertEqual(out["Zs"]["p"], 2 / 64)
        self.assertEqual(out["Zf"]["p"], tb.flip_p([1, 1, 1, 1, 1, 1]))
        self.assertEqual(out["Zb"]["p"], 0.0)

    def test_pooled_controls_are_the_same_draw_as_the_encounter_means(self):
        made = tag("L", 0, 2000, [(200, 800)])
        arr = np.arange(made.length, dtype=np.float64)
        one = row(made, [500, 700], buzz=arr, click=arr)
        seed, n_sets = 9, 6
        out = tb.evaluate([one], seed, n_sets)["buzz"]
        rng = tb.generator(seed, 10)
        kept, idx = tb.sample_controls(made, [500, 700], rng, n_sets)
        pooled = float(arr[kept].mean())
        sets = arr[idx].mean(axis=1)
        self.assertEqual(out["Mp"]["p"], tb.band_p(pooled, sets))
        self.assertEqual(out["Me"]["p"], tb.band_p(float(arr[kept].mean()), sets))


class Studies(unittest.TestCase):
    def _world(self):
        # Three encounters, two strangers each. Grids are long enough for a window.
        tags = {}
        encounters = []
        pool = {}
        cache = {}
        means = {}
        for i, name in enumerate(("a", "b", "c")):
            made = tag(name, 0, 2000, [(200, 800), (1000, 1600)])
            made.buzz[:] = 1
            made.click[:] = 1
            made.buzz, made.click = tb.score_arrays(made.buzz_count, made.click_count)
            # The score arrays were built in Tag.__init__ from zeros. Rebuild from the counts above.
            made.buzz_count[:] = 0
            made.buzz_count[400] = 1
            made.buzz, made.click = tb.score_arrays(made.buzz_count, np.zeros(2000))
            tags[name] = made
            others = [n for n in ("a", "b", "c", "d") if n != name]
            # "d" is a stranger with no encounter of its own in this toy.
        stranger = tag("d", 0, 2000, [(200, 800)])
        stranger.events = [(250, 250, 0), (300, 300, 0)]
        tags["d"] = stranger
        for name in ("a", "b", "c"):
            made = tags[name]
            made.events = [(250, 250, 0)]
            encounters.append((name, name, (name,)))
            pool[name] = ["d", "a", "b", "c"]
            pool[name] = [n for n in ("a", "b", "c", "d") if n != name]
        for listener, strangers in pool.items():
            for other in strangers:
                for mapping in ("W0", "W1"):
                    cues = tb.cue_indices(tags[other], tags[listener], mapping, "buzz")
                    cache[(listener, other, mapping, "buzz", False)] = cues
            for mapping in ("W0", "W1"):
                buzz_m = np.array([
                    tb._mean_or_nan(tags[listener].buzz, cache[(listener, other, mapping, "buzz", False)])
                    for other in pool[listener]
                ])
                click_m = np.array([
                    tb._mean_or_nan(tags[listener].click, cache[(listener, other, mapping, "buzz", False)])
                    for other in pool[listener]
                ])
                means[(listener, mapping, "buzz", False)] = {"buzz": buzz_m, "click": click_m}
        return {
            "tags": tags, "encounters": encounters, "pool": pool, "prefix": {},
            "cache": cache, "means": means,
        }

    def test_the_same_seed_builds_the_same_study_twice(self):
        data = self._world()
        spec = {"seed": 4, "size": 7, "world": "W0", "cue": "buzz", "how": None, "share": None, "exposure": False}
        one = [(row.name, row.stranger, list(row.cues)) for row in tb.build_study(data, spec)]
        two = [(row.name, row.stranger, list(row.cues)) for row in tb.build_study(data, spec)]
        self.assertEqual(one, two)
        self.assertEqual(len(one), 7)

    def test_size_all_does_not_draw_encounters(self):
        data = self._world()
        spec = {"seed": 8, "size": 3, "world": "W1", "cue": "buzz", "how": None, "share": None, "exposure": False}
        rows = tb.build_study(data, spec)
        self.assertEqual([row.name for row in rows], ["a", "b", "c"])
        rng = tb.generator(8, 0)
        expect = []
        for name in ("a", "b", "c"):
            expect.append(data["pool"][name][int(rng.integers(0, len(data["pool"][name])))])
        self.assertEqual([row.stranger for row in rows], expect)

    def test_a_repeated_encounter_gets_its_own_planted_copy(self):
        data = self._world()
        # Force every draw onto listener "a" by using a world of one encounter and size 7.
        only = dict(data)
        only["encounters"] = [data["encounters"][0]]
        spec = {"seed": 2, "size": 7, "world": "W1", "cue": "buzz", "how": "silence", "share": 1.0, "exposure": False}
        rows = tb.build_study(only, spec)
        self.assertTrue(all(row.name == "a" for row in rows))
        self.assertGreater(sum(len(row.cues) for row in rows), 0)
        self.assertTrue(all(row.buzz is not rows[0].buzz for row in rows[1:]))
        rows[0].buzz[rows[0].cues[0]] = 12345.0
        self.assertNotEqual(rows[1].buzz[rows[0].cues[0]], 12345.0)

    def test_encounters_do_not_join_across_a_day(self):
        # c starts 13 h after a, past the 12 h rule and with no overlap. d is a day later.
        spans = {"a": (0.0, 10.0), "b": (5.0, 15.0), "c": (13 * 3600, 14 * 3600), "d": (40 * 3600, 41 * 3600)}
        groups, pairs = tb.components(["a", "b", "c", "d"], spans)
        self.assertEqual(pairs, 1)
        sizes = sorted(len(g) for g in groups)
        self.assertEqual(sizes, [1, 1, 2])

    def test_listener_tie_breaks_by_name(self):
        self.assertEqual(tb.choose_listener(["m", "a", "z"], {"m": 80, "a": 80, "z": 10}), "a")
        self.assertIsNone(tb.choose_listener(["m"], {"m": 10}))

    def test_seed_table(self):
        cells = { (c["name"], c["world"], c["size"], c["how"], c["share"]): c["base"] for c in tb.cell_list("full") }
        self.assertEqual(cells[("null", "W0", 7, None, None)], 0)
        self.assertEqual(cells[("null", "W0", 29, None, None)], 2000)
        self.assertEqual(cells[("null", "W1", 7, None, None)], 4000)
        self.assertEqual(cells[("null", "W1", 29, None, None)], 6000)
        self.assertEqual(cells[("null", "W0s", 7, None, None)], 8000)
        self.assertEqual(cells[("null", "W0s", 29, None, None)], 10000)
        self.assertEqual(cells[("exposure", "W0", 29, None, None)], 12000)
        self.assertEqual(cells[("exposure", "W1", 29, None, None)], 14000)
        self.assertEqual(cells[("hunt-end", "W0", 7, None, None)], 16000)
        self.assertEqual(cells[("hunt-end", "W1", 29, None, None)], 22000)
        self.assertEqual(cells[("busy", "-", 7, None, None)], 24000)
        self.assertEqual(cells[("busy", "-", 29, None, None)], 26000)
        self.assertEqual(cells[("plant", "W0", 7, "silence", 0.2)], 100000)
        self.assertEqual(cells[("plant", "W1", 7, "silence", 0.5)], 112000)
        self.assertEqual(cells[("plant", "W1", 29, "end", 0.5)], 100000 + 2000 * 15)
        self.assertEqual(tb.mix(3, 4), (3 * 1000003 + 4 * 9176) % 2**32)


class RulesThatDefineAComparison(unittest.TestCase):
    """Each chance comparison is told from its neighbour by one rule. These pin the rules."""

    def test_circular_offsets_keep_their_distance_from_the_true_alignment(self):
        length = 20000
        for min_dist in (tb.NEAR, tb.SLIDE_2, tb.SLIDE_20):
            off = tb.draw_circular(np.random.Generator(np.random.PCG64(min_dist)), length, 2000, min_dist)
            around = np.minimum(off, length - off)
            self.assertGreaterEqual(int(around.min()), min_dist)
            self.assertLess(int(around.min()), min_dist + 200)  # the floor is reached, not overshot
            self.assertTrue(((off >= 0) & (off < length)).all())
        self.assertEqual((tb.NEAR, tb.SLIDE_2, tb.SLIDE_20), (60, 120, 1200))
        # Every shift: nothing is refused, so some offsets lie inside the 60 s that Tn leaves out.
        off = tb.draw_circular(np.random.Generator(np.random.PCG64(7)), length, 2000, 0)
        self.assertLess(int(np.minimum(off, length - off).min()), tb.NEAR)

    def test_clock_errors_are_two_to_twenty_minutes_either_way(self):
        off = tb.draw_clock(np.random.Generator(np.random.PCG64(8)), 5000)
        self.assertEqual(int(np.abs(off).min()), 120)
        self.assertEqual(int(np.abs(off).max()), 1200)
        self.assertTrue((off > 0).any() and (off < 0).any())

    def test_a_turn_inside_the_hunt_never_leaves_the_segment(self):
        made = tag("L", 0, 2000, [(200, 800), (1000, 1600)])
        outside = np.ones(made.length)
        outside[200:801] = 0.0
        sets = tb.within_means(outside, [500, 260, 790], made, np.random.Generator(np.random.PCG64(9)), 300)
        self.assertTrue(np.all(sets == 0.0))
        inside = 1.0 - outside
        sets = tb.within_means(inside, [500, 260, 790], made, np.random.Generator(np.random.PCG64(9)), 300)
        self.assertTrue(np.all(sets == 1.0))

    def test_matched_seconds_stay_in_the_cues_own_third(self):
        # Hunt 200..1400 holds 1,201 seconds, so its thirds are cut at 600 and 1000. A cue at 700
        # is in the middle third, and a control 120 s or more away can only lie in 820..999.
        made = tag("L", 0, 2000, [(200, 1400)])
        kept, idx = tb.sample_controls(made, [700], np.random.Generator(np.random.PCG64(10)), 2000)
        self.assertEqual(list(kept), [700])
        self.assertEqual(int(idx.min()), 820)
        self.assertEqual(int(idx.max()), 999)

    def test_an_early_hunt_end_stops_at_the_end_of_that_hunt(self):
        # A ramp makes the score 120 * 121 at every second, and 0 where both windows were cleared.
        length = 3000
        ramp = np.arange(length, dtype=np.float64)
        made = tag("L", 0, length, [(100, 900), (1500, 2500)], buzz=ramp, click=ramp)
        new_b, new_c = tb.plant_counts(made, [500], np.random.Generator(np.random.PCG64(11)), "end", 1.0)
        self.assertEqual(made.buzz[700], 120 * 121)
        self.assertEqual(new_b[700], 0.0)          # both windows lie in the cleared 500..900
        self.assertEqual(new_c[700], 0.0)
        for later in (1100, 1600, 2000, 2400):     # windows wholly after second 900
            self.assertEqual(new_b[later], made.buzz[later], later)
            self.assertEqual(new_c[later], made.click[later], later)
        self.assertEqual(new_b[300], made.buzz[300])  # and wholly before the cue


class FalseAlarmContract(unittest.TestCase):
    """false_alarm on a made-up record of one encounter. No extract is read."""

    def setUp(self):
        self.saved = tb.DATA
        ramp = np.arange(2000, dtype=np.float64)
        made = tag("L", 0, 2000, [(200, 800)], buzz=ramp, click=2 * ramp)
        cues = np.array([500, 600], dtype=np.int64)
        zeros = {"buzz": np.zeros(1), "click": np.zeros(1)}
        data = {
            "encounters": [(0.0, "L", ["L"])], "pool": {"L": ["S"]}, "tags": {"L": made}, "prefix": {},
            "cache": {("L", "S", "W0", "buzz", False): cues}, "means": {("L", "W0", "buzz", False): zeros},
        }
        for arr in (made.buzz, made.click, made.buzz_count, made.click_count, cues):
            arr.flags.writeable = False
        tb.DATA = data

    def tearDown(self):
        tb.DATA = self.saved

    def test_returns_shares_with_their_limits(self):
        out = tb.false_alarm(lambda study, rng: 0.01, world="W0", size=1, studies=4)
        share, low, high = out["p05"]
        self.assertEqual(share, 1.0)
        self.assertLess(low, 1.0)
        self.assertEqual(out["p10"][0], 1.0)
        self.assertEqual(out["entered"], 1.0)

    def test_score_is_what_the_study_hands_over(self):
        seen = {}

        def test(study, rng):
            seen[study.score] = study.means()
            return 0.5

        tb.false_alarm(test, world="W0", size=1, studies=1, score="buzz")
        tb.false_alarm(test, world="W0", size=1, studies=1, score="click")
        self.assertEqual(seen["buzz"], [120 * 121])
        self.assertEqual(seen["click"], [2 * 120 * 121])
        with self.assertRaises(ValueError):
            tb.false_alarm(test, world="W0", size=1, studies=1, score="depth")

    def test_how_and_share_go_together(self):
        test = lambda study, rng: 0.5
        with self.assertRaises(ValueError):
            tb.false_alarm(test, world="W0", size=1, studies=1, share=0.5)
        with self.assertRaises(ValueError):
            tb.false_alarm(test, world="W0", size=1, studies=1, how="silence")
        with self.assertRaises(ValueError):
            tb.false_alarm(test, world="W0", size=1, studies=1, how="louder", share=0.5)
        with self.assertRaises(ValueError):
            tb.false_alarm(test, world="W0", size=1, studies=1, how="end", share=1.5)
        out = tb.false_alarm(test, world="W0", size=1, studies=2, how="silence", share=1.0)
        self.assertEqual(out["p05"][0], 0.0)

    def test_a_p_that_is_no_p_is_refused(self):
        for bad in (float("nan"), -1.0, 1.5, float("inf")):
            with self.assertRaises(ValueError):
                tb.false_alarm(lambda study, rng: bad, world="W0", size=1, studies=1)

    def test_a_test_cannot_edit_the_shared_record(self):
        def edits(study, rng):
            study.rows[0].buzz *= -1
            return 0.5

        with self.assertRaises(ValueError):
            tb.false_alarm(edits, world="W0", size=1, studies=1)


if __name__ == "__main__":
    unittest.main()
