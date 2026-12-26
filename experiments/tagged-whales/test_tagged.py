import csv
import gzip
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import timedelta
from pathlib import Path

from tagged import (
    Fix,
    Match,
    Track,
    Window,
    angle,
    assess,
    compass,
    day_score,
    donor_lot,
    load_tracks,
    make_tracks,
    passes,
    profile_randomization,
    profile_score,
    randomization,
    score,
    stamp,
    utc,
    window,
)

T = utc("2020-05-01T10:00:00Z")
RECORDER = "VAC2018-510"


def write_csv(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        path.write_bytes(gzip.compress(text.encode()))
    else:
        path.write_text(text, encoding="utf-8")


class TaggedTest(unittest.TestCase):
    def test_allowed_angles(self):
        self.assertAlmostEqual(angle(500, 0, 1000), 35)
        self.assertAlmostEqual(angle(100, -200, 800), 35)
        self.assertEqual(angle(250, 0, 100), 95)
        fix = Fix("f", 358, 100, 250)
        self.assertEqual(assess(fix, T, [Track(T, 2)]), Match(4, None, ()))

    def test_chance_penalizes_adding_an_informative_track(self):
        fix = Fix("f", 0, 1000, 500)
        first = Track(T, 0)
        second = Track(T + timedelta(seconds=40), 90)
        wide = Track(T + timedelta(seconds=600), 0)
        m = assess(fix, T, [first, second, wide])
        expected = 1 - (1 - 35 / 180) * (1 - angle(500, 40, 1000) / 180)
        self.assertEqual(m.hits, (first,))
        self.assertAlmostEqual(m.expected, expected)
        self.assertLess(day_score([[m]]), day_score([[assess(fix, T, [first])]]))

    def test_finds_whale_but_not_its_mirror_or_bad_north(self):
        def measure(convert):
            blocks, days = [], []
            recs = ["r1"] * 4 + ["r2"] * 2
            for i, bearing in enumerate((58, 103, 120, 157, 231, 278)):
                north = -148.8 if i % 2 else 138
                true_raw = bearing + north
                fix = Fix(str(i), bearing, 10_000, 250)
                tracks = [Track(T, convert(true_raw, north)), *(Track(T, (bearing + j * 40) % 360) for j in range(1, 9))]
                blocks.append([day_score([[assess(fix, T, [tr])]]) for tr in tracks])
                days.append([Window(T, tracks[:1], [fix])])
            actual, chance, p = randomization(blocks)
            orders, count = donor_lot(recs)
            self.assertEqual(count, 48)
            _, profile_p = profile_randomization(recs, days, orders)
            return actual, chance, p, profile_p

        actual, chance, p, profile_p = measure(compass)
        self.assertAlmostEqual(actual - chance, 1)
        self.assertTrue(passes(6, p, profile_p))
        for bad in (lambda raw, north: (north - raw) % 360, lambda raw, north: compass(raw, north + 30)):
            _, _, p, profile_p = measure(bad)
            self.assertFalse(passes(6, p, profile_p))

    def test_persistent_direction_is_not_evidence(self):
        blocks, days = [], []
        for b in (15, 25, 30, 60, 120, 250):
            fix = Fix("f", b, 10_000, 250)
            tracks = [Track(T, 30)] * 4
            match = assess(fix, T, tracks)
            days.append([Window(T, tracks, [fix])])
            blocks.append([day_score([[match]])] * 9)
        actual, chance, p = randomization(blocks)
        self.assertEqual(actual, chance)
        self.assertEqual(p, 1)
        recs = ["r"] * len(days)
        orders, _ = donor_lot(recs)
        self.assertEqual(profile_randomization(recs, days, orders)[1], 1)

    def test_profile_transfer_keeps_unequal_time_counts_and_stays_within_recorder(self):
        good, bad = Fix("g", 30, 10_000, 250), Fix("b", 90, 10_000, 250)
        receiver = [Window(T, [Track(T, 30)], [bad])]
        donor = [Window(T, [], [good]), Window(T + timedelta(hours=2), [], [bad])]
        self.assertAlmostEqual(profile_score(receiver, donor), 0.5 - angle(250, 0, 10_000) / 180)
        recs = ["a", "b", "a", "b", "a"]
        orders, count = donor_lot(recs, draws=40)
        self.assertEqual(count, 12)
        for order in orders:
            assigned = [j % len(recs) for j in order]
            self.assertCountEqual(assigned, range(len(recs)))
            self.assertEqual([recs[j] for j in assigned], recs)

    def test_quiet_not_a_miss_and_simultaneous_rows_share_weight(self):
        fix = Fix("f", 2, 10_000, 250)
        hit = assess(fix, T, [Track(T, 359)])
        miss = assess(fix, T, [Track(T, 300)])
        quiet = assess(fix, T, [Track(T + timedelta(seconds=2401), 2)])
        self.assertEqual(quiet, Match(None, None, ()))
        self.assertIsNone(day_score([[quiet]]))
        self.assertAlmostEqual(day_score([[hit, hit, hit], [miss], [quiet]]), 0.5 - hit.expected)

    def test_recording_overlap(self):
        starts = [T + timedelta(minutes=m) for m in (-48, -42, -20, 40, 41)]
        ends = {starts[0]: T - timedelta(minutes=40), starts[1]: T - timedelta(minutes=37)}
        self.assertEqual(window(starts, ends, T), starts[1:4])

    def test_tables_to_score_reports_silent_unavailable_and_ranges(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            names = ("20200501T100000Z", "20200501T120000Z", "20200501T140000Z", "20200501T160000Z", "20200506T100000Z")
            times = [stamp(n).isoformat() for n in names]
            write_csv(root / "recorders.csv", f"recorder,north,north_until\n{RECORDER},-148.8,\n")
            write_csv(root / "days.csv", f"recorder,day,kind\n{RECORDER},20200506,other\n")
            fits = ["90,1,-50", ",0,-60", "90,0,-39", "60,1,-50", "90,1,-50"]
            write_csv(root / "recordings" / f"{RECORDER}.csv.gz", "recording,fit,whales,noise\n" + "\n".join(f"{n},{f}" for n, f in zip(names, fits)))
            write_csv(
                root / "whales" / f"{RECORDER}.csv.gz",
                "recording,first,last,bearing,range\n" + "\n".join(f"{names[i]},10,110,-88.8,8700" for i in (0, 3, 4)),
            )
            manifest = {
                "take": [[RECORDER, f"AMAR510.{n}.flac", []] for n in names],
                "dates": [{
                    "recorder": RECORDER,
                    "day": "2020-05-01",
                    "fixes": [[t, [f"f{i}"]] for i, t in enumerate(times[:4])],
                    "windows": {"2020-05-01": [[n] for n in names[:4]], "2020-05-06": [[names[4]], [], [], []]},
                }],
            }
            synthetic = root / "synthetic-truth.csv"
            with synthetic.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["id", "kind", "accuracy", "truth_bearing_deg", "distance_km"])
                for i in range(4):
                    writer.writerow([f"f{i}", "satellite fix", "Argos class 3; estimated range, not a hard bound", "60", "10"])
            output = io.StringIO()
            path = root / "tracks.json"
            with redirect_stdout(output):
                make_tracks(manifest, root, path)
                score(manifest, load_tracks(manifest, path), synthetic)
            [(when, bearing, metres)] = json.loads(path.read_text())[RECORDER][names[0]]
            self.assertEqual((when, metres), ("2020-05-01T10:01:00+00:00", 8700))
            self.assertAlmostEqual(bearing, 60)
            self.assertIn("hit 1, miss 0, uninformative 0, silent 1, unavailable 2", output.getvalue())
            self.assertIn("track 8700 m, tag 10000 m", output.getvalue())
            self.assertIn("No verdict", output.getvalue())


if __name__ == "__main__":
    unittest.main()
