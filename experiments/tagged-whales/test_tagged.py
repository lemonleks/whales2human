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
    Effect,
    Fix,
    Match,
    Track,
    angle,
    assess,
    average,
    compass,
    load_tracks,
    make_tracks,
    randomization,
    score,
    shift_lot,
    stamp,
    supports_agreement,
    utc,
    visit_groups,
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

    def test_track_average_not_any_hit_probability(self):
        fix = Fix("f", 0, 1000, 500)
        first = Track(T, 0)
        second = Track(T + timedelta(seconds=40), 90)
        wide = Track(T + timedelta(seconds=600), 0)
        match = assess(fix, T, [first, second, wide])
        self.assertEqual(match.hits, (first,))
        self.assertEqual(match.effect.raw, 0.5)
        expected = 0.5 - (35 + angle(500, 40, 1000)) / 360
        self.assertAlmostEqual(match.effect.excess, expected)
        self.assertEqual(assess(fix, T, [first]).effect, assess(fix, T, [first] * 4).effect)

    def test_finds_whale_but_not_its_mirror_or_bad_north(self):
        def measure(convert):
            blocks = []
            for i, bearing in enumerate((58, 103, 157)):
                north = -148.8 if i % 2 else 138
                true_raw = bearing + north
                fix = Fix(str(i), bearing, 10_000, 250)
                tracks = [Track(T, convert(true_raw, north)), *(Track(T, (bearing + j * 40) % 360) for j in range(1, 9))]
                blocks.append([assess(fix, T, [tr]).effect for tr in tracks])
            p, combinations = randomization(blocks)
            self.assertEqual(combinations, 9**3)
            return supports_agreement(blocks, p)

        self.assertTrue(measure(compass))
        self.assertFalse(measure(lambda raw, north: (north - raw) % 360))
        self.assertFalse(measure(lambda raw, north: compass(raw, north + 30)))

    def test_no_hits_and_all_hits_never_pass_even_with_low_p(self):
        for raw in (0, 1):
            blocks = [[Effect(raw - 0.04, raw), *([Effect(raw - 0.2, raw)] * 8)] for _ in range(3)]
            p, _ = randomization(blocks)
            self.assertAlmostEqual(p, 2 / (9**3 + 1))
            self.assertFalse(supports_agreement(blocks, p))

    def test_support_cannot_come_from_only_one_visit(self):
        b = [[Effect(0.9, 0.9), Effect(0, 0)], [Effect(0, 0), Effect(0, 0.2)], [Effect(0, 0), Effect(0, 0.2)]]
        self.assertFalse(supports_agreement(b, 0.001))
        self.assertFalse(supports_agreement(b[:2], 0.001))

    def test_silence_not_a_miss_and_simultaneous_rows_share_weight(self):
        fix = Fix("f", 2, 10_000, 250)
        hit = assess(fix, T, [Track(T, 359)]).effect
        miss = assess(fix, T, [Track(T, 300)]).effect
        quiet = assess(fix, T, [Track(T + timedelta(seconds=2401), 2)])
        self.assertEqual(quiet, Match(None, None, ()))
        self.assertIsNone(average([quiet.effect]))
        self.assertAlmostEqual(average([average([hit] * 3), miss, quiet.effect]).raw, 0.5)

    def test_recording_overlap(self):
        starts = [T + timedelta(minutes=m) for m in (-48, -42, -20, 40, 41)]
        ends = {starts[0]: T - timedelta(minutes=40), starts[1]: T - timedelta(minutes=37)}
        self.assertEqual(window(starts, ends, T), starts[1:4])

    def test_visit_bridge_and_controls_checked_at_every_shifted_date(self):
        d = T.date()
        days = [d + timedelta(days=n) for n in (0, 2, 4, 7, 9)]
        visits = visit_groups({("a", day): None for day in days} | {("b", d): None})
        self.assertEqual(visits, [("a", days[:3]), ("a", days[3:]), ("b", [d])])
        bad = days[2] + timedelta(days=11)
        shifts = shift_lot({bad}, days[:3])
        self.assertNotIn(10, shifts)
        self.assertNotIn(12, shifts)
        self.assertIn(8, shifts)
        self.assertIn(-28, shifts)
        self.assertIn(28, shifts)
        self.assertNotIn(3, shifts)

    def test_tables_keep_clock_pulses_uneven_and_score_silence(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            names = ("20200501T100000Z", "20200501T120000Z", "20200501T140000Z", "20200501T160000Z", "20200506T100000Z")
            times = [stamp(n).isoformat() for n in names]
            write_csv(root / "recorders.csv", f"recorder,north,north_until\n{RECORDER},-148.8,\n")
            write_csv(root / "ships.csv", f"recorder,clock\n{RECORDER},15\n")
            write_csv(root / "days.csv", f"recorder,day,kind\n{RECORDER},20200506,other\n")
            fits = ["90,1,-50", ",0,-60", "90,0,-39", "60,1,-50", "90,1,-50"]
            write_csv(root / "recordings" / f"{RECORDER}.csv.gz", "recording,fit,whales,noise\n" + "\n".join(f"{n},{f}" for n, f in zip(names, fits)))
            write_csv(
                root / "whales" / f"{RECORDER}.csv.gz",
                "recording,first,last,bearing,range,pulses,uneven\n" + "\n".join(f"{names[i]},10,110,-88.8,8700,3.54,8.0" for i in (0, 3, 4)),
            )
            manifest = {
                "take": [[RECORDER, f"AMAR510.{n}.flac", []] for n in names],
                "visits": [{
                    "recorder": RECORDER,
                    "days": ["2020-05-01"],
                    "fixes": [[[t, [f"f{i}"]] for i, t in enumerate(times[:4])]],
                    "windows": {"0": [[[n] for n in names[:4]]], "5": [[[names[4]], [], [], []]]},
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
            [(when, bearing, metres, pulses, uneven)] = json.loads(path.read_text())[RECORDER][names[0]]
            self.assertEqual((when, metres, pulses, uneven), ("2020-05-01T10:00:45+00:00", 8700, 3.54, 8.0))
            self.assertAlmostEqual(bearing, 60)
            self.assertIn("Focal times: counted 1, uninformative 0, silent 1, unavailable 2", output.getvalue())
            self.assertIn("track 8700 m, tag 10000 m", output.getvalue())
            self.assertIn("This test did not establish agreement.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
