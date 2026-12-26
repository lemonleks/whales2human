"""count.py on small made-up tables whose right answer is known: python3 -m unittest test_count.py. Most of them come from an adviser (GPT-6.3 Astra) who broke the first version with them"""

import pathlib
import tempfile
import unittest

import count
import numpy as np
import pandas as pd

A, B = "AEON4-504", "AEON2-507"  # Jordan Basin and 85 km inside, both there in 2022


def sea(lines):
    """recorder, day, hour, weight, why, minutes of near whales: as table() gives them"""
    s = pd.DataFrame(lines, columns=["recorder", "date", "hour", "weight", "why", "near"])
    s["recording"] = s.date + "T" + s.hour.astype(str).str.zfill(2) + "0000Z"
    s["day"], s["seconds"], s["noise"] = pd.to_datetime(s.date), 600, -60.0
    s["place"], s["month"], s["year"], s["season"] = s.recorder.map(count.PLACE), s.day.dt.month, s.day.dt.year, count.season(s.recording)
    s["week"], s["time"], s["block"] = (s.day - pd.Timestamp("2022-01-01")).dt.days // 7, s.weight * 10.0, count.block(s)
    return s.assign(near=s.near.astype(float), surely=s.near * 1.0, maybe=s.near * 1.0, pulsed=s.near * 1.0)


def days(first, n):
    return [d.strftime("%Y%m%d") for d in pd.date_range(first, periods=n)]


class Count(unittest.TestCase):
    def setUp(self):
        self.rng, self.map = np.random.default_rng(0), count.chart()

    def test_a_lot_with_eight_whales_could_have_had_four_or_fifteen(self):
        """Each week has one whale in four draws, so weeks drawn again never differ. The limits are those of a gamma distribution of 8 1/2 all the same"""
        s = sea([(B, d, h, 9, "drawn", 7 * (h == 0)) for d in days("2022-01-08", 56)[::7] for h in (0, 6, 12, 18)])
        low, high = count.limits(count.draws(s, self.rng)) / count.rate(s)
        self.assertAlmostEqual(low, 3.78 / 8, delta=0.04)
        self.assertAlmostEqual(high, 15.1 / 8, delta=0.08)

    def test_a_lot_without_a_whale_leaves_room_for_some(self):
        s = sea([(B, d, 0, 18, "drawn", 0) for d in days("2022-01-08", 56)] + [(B, "20220301", 0, 1, "before", 7)])
        v = count.draws(s, self.rng)
        self.assertGreater(count.limits(v)[1], 10 * count.rate(s))

    def test_what_was_heard_before_is_known(self):
        """Without a lot only the weeks matter: weeks that are all alike leave no doubt"""
        s = sea([(B, d, 0, 1, "before", 7) for d in days("2022-01-08", 56)])
        low, high = count.limits(count.draws(s, self.rng))
        self.assertAlmostEqual(low, high)

    def test_each_season_is_put_right_by_its_own_share(self):
        """Five whales in summer where all are found, one in winter where one of five is: as many here as there"""
        x = sea([(A, d, 0, 1, "before", 0) for d in days("2022-02-01", 28)] + [(A, d, 0, 1, "before", 5) for d in days("2022-07-01", 28)])
        y = sea([(B, d, 0, 1, "before", 1) for d in days("2022-02-01", 28)] + [(B, d, 0, 1, "before", 0) for d in days("2022-07-01", 28)])
        share = {(p, q): np.full(count.DRAWS, 0.2 if q == count.WINTER else 1.0) for p in count.PLACES for q in count.SEASONS}
        self.assertAlmostEqual(count.ratio(x, y), 5)
        self.assertAlmostEqual(np.median(count.righted(x, share, self.rng)) / np.median(count.righted(y, share, self.rng)), 1)

    def test_the_lot_is_drawn_from_six_hours_as_it_was(self):
        """A whale in 6 of 18 recordings, of which 4 are drawn: none is hit in 16% of lots, 1 1/3 in the mean"""
        s = sea([(B, "20220110", h, 4.5, "drawn", 0) for h in (0, 1, 2, 3)])
        hits = [(count.made(s, s, 42, 6, self.rng).near > 0).sum() for _ in range(4000)]
        self.assertAlmostEqual(np.mean(np.equal(hits, 0)), 0.162, delta=0.02)
        self.assertAlmostEqual(np.mean(hits), 4 / 3, delta=0.05)

    def test_each_year_meets_the_map_of_its_own_months(self):
        s = sea(
            [(r, d, 0, 1, "before", n) for r, n in ((A, 0), (B, 10)) for d in days("2022-09-05", 14)]
            + [(r, d, 0, 1, "before", n) for r, n in (("AEON4JOB-929", 9), ("AE22023-705", 3)) for d in days("2023-04-03", 14)]
        )
        alone = count.compare(s, self.map, self.rng, only=2)[0][4]
        want = self.map.density.loc["Jordan Basin", 4] / self.map.density.loc["85 km inside", 4]
        self.assertAlmostEqual(alone[2023][0], 3)
        self.assertAlmostEqual(alone[2023][1], want)

    def test_a_week_is_left_out_at_both_places_and_on_the_map(self):
        """One week in September and one in November, Jordan Basin with 7 and then 3 minutes of whales in each recording, 85 km inside with 8. Without September the count is 0.375. That is
        outside the map of both months together (up to 0.15) and inside that of November (up to 1.06)"""
        s = sea([(r, d, h, 1, "before", n) for first, jordan in (("2022-09-03", 7), ("2022-11-05", 3)) for d in days(first, 7) for h in range(24) for r, n in ((A, jordan), (B, 8))])
        good = {(p, q): np.ones(count.DRAWS) for p in count.PLACES for q in count.SEASONS}
        met = count.compare(s, self.map, self.rng, share=good, only=2)[0][-1]
        self.assertTrue(met["outside the span of the map"])
        self.assertFalse(met["without the strongest week"])

    def test_no_verdict_without_all_that_it_needs(self):
        s = sea([(r, d, 0, 1, "before", n) for r, n in ((A, 60), (B, 1)) for d in days("2022-06-05", 150)])
        by = lambda **k: count.verdict(count.compare(s.assign(**k.pop("change", {})), self.map, self.rng, only=2, **k)[0][-1])
        good = {(p, q): np.ones(count.DRAWS) for p in count.PLACES for q in count.SEASONS}
        self.assertEqual(by(share=good), "THE MAP DOES NOT FIT")
        self.assertIn("CANNOT BE JUDGED", by(share={}))
        self.assertIn("CANNOT BE JUDGED", by(share={k: 0 * v for k, v in good.items()}))
        self.assertIn("CANNOT BE JUDGED", by(share=good, change={"pulsed": 0.0}))
        # put right so that the count lands on the other side of the map: that is no support
        turned = {k: v if k[0] == "Jordan Basin" else 1e-5 * v for k, v in good.items()}
        self.assertEqual(by(share=turned), "no contradiction shown")

    def test_a_lost_file_is_stood_for_by_the_rest_of_its_six_hours(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            names = [f"20220110T{h:02d}0000Z" for h in (0, 1, 6, 7)]
            pd.DataFrame([(B, n, 9, "drawn") for n in names], columns=["recorder", "recording", "weight", "why"]).to_csv(t / "sample.csv", index=False)
            w = pd.DataFrame([(B, n, 0, *[3.0] * 4) for n in names[:2]], columns=["recorder", "recording", "whale", *count.KINDS])
            for lost, empty in ((0, 0), (1, 0), (2, 1)):
                pd.DataFrame([(B, n, 600, -60) for n in names[lost:]], columns=["recorder", "recording", "seconds", "noise"]).to_csv(
                    t / "heard.csv.gz", index=False
                )
                s, gone, none = count.table(t, w, t / "sample.csv")
                self.assertEqual((gone, none), (lost, empty))
                if lost < 2:
                    self.assertAlmostEqual(count.rate(s), 54 / 360 / count.area(5000))

    def test_a_noisy_day_is_neither_time_nor_a_sea_without_whales(self):
        """At AE22023-705 all tracks of 22 February 2023 are dropped because of mechanical pulses. The day after has a whale for 3 of 10 minutes"""
        with tempfile.TemporaryDirectory() as t:
            t, inside, jordan = pathlib.Path(t), "AE22023-705", "AEON4JOB-929"
            names = ["20230222T000000Z", "20230223T000000Z"]
            pd.DataFrame([(r, n, 1, "before") for r in (inside, jordan) for n in names], columns=["recorder", "recording", "weight", "why"]).to_csv(t / "sample.csv", index=False)
            pd.DataFrame([(r, n, 600, -60) for r in (inside, jordan) for n in names], columns=["recorder", "recording", "seconds", "noise"]).to_csv(t / "heard.csv.gz", index=False)
            w = pd.DataFrame([(inside, names[1], 0, *[3.0] * 4)], columns=["recorder", "recording", "whale", *count.KINDS])
            s = count.table(t, w, t / "sample.csv")[0]
            self.assertAlmostEqual(count.rate(s[s.recorder == inside]), 0.3 / count.area(5000))
            both = count.together(s, "Jordan Basin", "85 km inside")
            self.assertEqual(sorted(both.recording), [names[1]] * 2)  # the day counts at neither place
            self.assertAlmostEqual(count.rate(count.table(t, w, t / "sample.csv", noise_too=True)[0].query("recorder == @inside")), 0.15 / count.area(5000))

    def test_draws_without_bound_are_not_forgotten(self):
        """4 of 40 whales found again: in 1.5% of the draws none is. Then nobody knows how many there are at most"""
        v = np.r_[np.linspace(1, 2, 3940), np.full(60, np.inf)]
        self.assertEqual(count.limits(v, count.WIDE)[1], np.inf)
        self.assertLess(count.limits(v)[1], 2.001)
        self.assertEqual(tuple(count.limits(np.r_[np.ones(3940), np.full(60, np.nan)], count.WIDE)), (0.0, np.inf))

    def test_one_whale_found_twice_at_once_counts_once(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            head = ["recorder", "host", "season", "giver", "whale", "bearing", "from", "to", "distance", "low", "high"]
            pd.DataFrame([(B, "20220110T000000Z", count.WINTER, "x", 0, 179.0, 1.0, 4.0, 2000, 1500, 2500)], columns=head).to_csv(t / "mixed.csv", index=False)
            found = [(B, "20220110T000000Z", i, b, 1.0, 4.0, 2200) for i, b in enumerate((-178.0, 174.0, 90.0))]
            pd.DataFrame(found, columns=["recorder", "recording", "whale", "bearing", "from", "to", "distance"]).to_csv(t / "mixed-whales.csv.gz", index=False)
            pd.DataFrame([(B, "20220110T000000Z", 600)], columns=["recorder", "recording", "seconds"]).to_csv(t / "mixed-heard.csv.gz", index=False)
            r = count.mixtures(t).iloc[0]
            self.assertEqual((r.there, r.followed, r.near), (4.0, 4.0, 4.0))
            self.assertAlmostEqual(r.times, 1.1)

    def test_a_whale_of_the_same_day_is_no_chance(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            here, count.HERE = count.HERE, t
            self.addCleanup(setattr, count, "HERE", here)
            names = ["20220110T000000Z", "20220110T002000Z", "20220201T000000Z"]
            pd.DataFrame([(B, names[0], 0, 20, names[1])], columns=["recorder", "recording", "whale", "lag", "other"]).to_csv(t / "again.csv", index=False)
            pd.DataFrame([(B, n, 600) for n in names], columns=["recorder", "recording", "seconds"]).to_csv(t / "heard.csv.gz", index=False)
            w = pd.DataFrame([(B, n, 0, 10.0, 2000.0) for n in names[:2]], columns=["recorder", "recording", "whale", "bearing", "distance"])
            r = count.returns(t, w, sea([(B, "20220110", 0, 9, "drawn", 7), (B, "20220201", 0, 9, "drawn", 0)]), self.rng).iloc[0]
            self.assertEqual((r.seen, r.chance), (True, 0.0))


if __name__ == "__main__":
    unittest.main()
