"""Offline, needs pandas: python3 -I tools/test_whale_minutes.py"""

import re
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import whale_minutes as wm

PLACE = ["depth", "range"]


def by_hand():
    """The first joins once more, without the program and without the text of the guide"""

    def table(kind):
        files = sorted((wm.DATA / kind).glob("*.csv.gz"))
        return pd.concat([pd.read_csv(f).assign(recorder=f.name.removesuffix(".csv.gz")) for f in files])

    days = pd.read_csv(wm.DATA / "days.csv", dtype=str, keep_default_na=False)
    whales = table("whales")
    whales["day"] = whales.recording.str[:8]
    whales = whales.merge(days[["recorder", "day", "kind"]], how="left", on=["recorder", "day"], validate="many_to_one")
    whales = whales.merge(table("recordings")[["recorder", "recording", "fit"]], how="left", on=["recorder", "recording"], validate="many_to_one")
    double = whales.recorder.isin(["VAC2018-510", "VAC2019-510"]) & (whales.interval >= 1.4) & (whales.low >= 0.9)
    share = whales[~double].groupby(["recorder", "day"]).pulses.transform(lambda x: x.notna().mean())
    whales.loc[share.index[(whales.kind[share.index] == "sperm") & (share < 0.15)], "kind"] = ""
    likely = (whales.kind != "other") & (whales.fit >= 70) & ~double
    return whales, likely, likely & (whales.uneven >= 0.5) & (whales.uneven < 10) & (whales.steady >= 60)


@contextmanager
def damaged(file, change=None):
    """The tables in another place, as links, but for one file: changed, or gone"""
    with tempfile.TemporaryDirectory() as t:
        for part in [*wm.DATA.glob("*.csv"), *(f for folder in ("hours", "whales", "minutes", "recordings", "known", "known-minutes") for f in (wm.DATA / folder).iterdir())]:
            copy = Path(t) / part.relative_to(wm.DATA)
            copy.parent.mkdir(exist_ok=True)
            if part != wm.DATA / file:
                copy.symlink_to(part)
            elif change:
                copy.write_text(change(part.read_text(encoding="utf-8")), encoding="utf-8")
        with mock.patch.object(wm, "DATA", Path(t)):
            yield


class WhaleMinutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.m, cls.p, cls.h = wm.whales(), wm.minutes(), wm.pairs(), wm.hours()

    def test_same_rows_as_by_hand(self):
        (old, likely, paced), w = by_hand(), self.w
        pd.testing.assert_frame_equal(w[old.columns.drop(["kind", *PLACE])], old.drop(columns=["kind", *PLACE]))
        same = w.recorder.ne(wm.DEEPER)
        pd.testing.assert_frame_equal(w.loc[same, PLACE], old.loc[same, PLACE])
        pd.testing.assert_series_equal(w.kind[~w.double], old.kind[~w.double])
        self.assertTrue(w.likely.eq(likely).all() and w.paced.eq(paced).all())
        self.assertEqual([len(w), w.likely.sum(), w.paced.sum()], [15832, 15527, 13341])

    def test_the_19_days_of_the_double_click(self):
        listed = re.findall(r"^(VAC\S+) (\d{8}): loses the mark", (ROOT / "experiments/virginia-ticks/results/later.txt").read_text(encoding="utf-8"), re.M)
        days = pd.read_csv(wm.DATA / "days.csv", dtype=str, keep_default_na=False).set_index(["recorder", "day"]).kind
        now = self.w.groupby(["recorder", "day"]).kind.first()
        self.assertEqual(set(now.index[now.eq("") & days.reindex(now.index).eq("sperm")]), set(listed))

    def test_compass(self):
        some = self.m.groupby("recorder").first()
        self.assertAlmostEqual(some.compass["BLE2019-705"], (some.bearing["BLE2019-705"] - 111.6) % 360)
        self.assertAlmostEqual(some.compass["2023"], (326.8 - some.bearing["2023"]) % 360)
        blake = self.m[self.m.recorder.eq("BLE2018-384")]
        self.assertTrue((blake.compass.notna() == blake.day.lt("20191003")).all())

    def test_pairs_are_those_of_the_program(self):
        maker = wm.import_module("experiments.whale-minutes.pairs")
        for recorder in ("BLE2018-384", "2024"):
            old = pd.DataFrame(maker.pairs(maker.rows(wm.DATA / f"minutes/{recorder}.csv.gz")))
            new = self.p[self.p.recorder.eq(recorder)].iloc[:, : old.shape[1]]
            self.assertTrue((old.iloc[:, 1:].apply(pd.to_numeric).fillna(-1e9).to_numpy() == new.iloc[:, 1:].fillna(-1e9).to_numpy()).all())
        both = self.p.merge(self.w, left_on="track_a", right_on="track", validate="many_to_one")
        self.assertEqual(len(both), len(self.p))

    def test_every_likely_whale_is_in_a_usable_recording(self):
        heard = self.w[self.w.likely].assign(hour=lambda x: x.recording.str[:11]).groupby(["recorder", "hour"]).recording.nunique()
        h = self.h.set_index(["recorder", "hour"])
        self.assertTrue((h.fits.reindex(heard.index) >= heard).all())
        self.assertTrue(((h.fits <= h.usable) & (h.usable <= h.listened)).all())
        self.assertFalse((h.usable.gt(0) & ~h.in_water).any())
        moved = h.loc["VAC2019-510"].loc["20200607T12":]
        self.assertEqual((int(moved.usable.sum()), bool(moved.listened.gt(0).any())), (0, True))
        self.assertEqual([h.in_water["VAC2019-510", x] for x in ("20200630T17", "20200630T18")], [True, False])

    def test_a_forecast_sees_nothing_from_later(self):
        k, n = wm.known(), wm.came_next()
        self.assertTrue((k.minute <= k.known).all())
        self.assertTrue((k["first"] + 30 <= 60 * (k.known + 1)).all())
        self.assertNotIn("later", k)
        self.assertTrue(n.issue.is_unique)
        self.assertEqual(set(k.issue), set(n.issue))
        self.assertTrue(n.clicks[n.why.eq("")].gt(0).all())
        self.assertTrue(n.interval[n.why.isin(["the recording ends", "in no finished track"])].isna().all())

    def test_a_table_without_its_last_row_is_refused(self):
        for file in ("lays.csv", "days.csv"):
            with damaged(file, lambda text: text[: text.rstrip().rindex("\n") + 1]), self.assertRaisesRegex(ValueError, file):
                wm.whales()

    def test_a_missing_recorder_is_refused(self):
        without = lambda text: "".join(x for x in text.splitlines(keepends=True) if not x.startswith("2024,"))
        for file, change, load in (
            ("recorders.csv", without, wm.whales),
            ("recorders.csv", without, wm.hours),
            ("lays.csv", without, wm.hours),
            ("whales/2024.csv.gz", None, wm.minutes),
            ("minutes/2024.csv.gz", None, wm.pairs),
            ("recordings/2024.csv.gz", None, wm.hours),
            ("hours/2024.csv.gz", None, wm.hours),
            ("known/2024.csv.gz", None, wm.came_next),
            ("known-minutes/2024.csv.gz", None, wm.known),
        ):
            with self.subTest(file), damaged(file, change), self.assertRaisesRegex(ValueError, ": 2024$"):
                load()


if __name__ == "__main__":
    unittest.main()
