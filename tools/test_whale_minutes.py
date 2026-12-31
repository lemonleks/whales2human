"""Offline, needs pandas: python3 -I tools/test_whale_minutes.py"""

import re
import sys
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import whale_minutes as wm

PLACE = ["depth", "range"]


class WhaleMinutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.m, cls.p, cls.h = wm.whales(), wm.minutes(), wm.pairs(), wm.hours()

    def test_same_rows_as_by_hand(self):
        page = (ROOT / "tools/whale-minutes.md").read_text(encoding="utf-8").split("<b>The same by hand,", 1)[1].split("</details>", 1)[0]
        by_hand = {}
        with chdir(ROOT):
            for block in re.findall(r"```python\n(.*?)\n```", page, re.S):
                exec(block, by_hand)
        old, w = by_hand["whales"].reset_index(drop=True), self.w
        pd.testing.assert_frame_equal(w[old.columns.drop(["kind", *PLACE])], old.drop(columns=["kind", *PLACE]))
        same = w.recorder.ne(wm.DEEPER)
        pd.testing.assert_frame_equal(w.loc[same, PLACE], old.loc[same, PLACE])
        pd.testing.assert_series_equal(w.kind[~w.double], old.kind[~w.double])
        self.assertEqual([w.likely.sum(), w.paced.sum()], [len(by_hand["likely"]), len(by_hand["paced"])])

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

    def test_a_table_with_a_gap_is_refused(self):
        for file in ("lays.csv", "days.csv"):
            with tempfile.TemporaryDirectory() as t:
                for part in wm.DATA.iterdir():
                    if part.name in (file, "whales", "minutes", "recordings") or part.suffix == ".csv":
                        (Path(t) / part.name).symlink_to(part)
                (Path(t) / file).unlink()
                lines = (wm.DATA / file).read_text(encoding="utf-8").splitlines(keepends=True)
                (Path(t) / file).write_text("".join(lines[:-1]), encoding="utf-8")
                with mock.patch.object(wm, "DATA", Path(t)), self.assertRaisesRegex(ValueError, file):
                    wm.whales()


if __name__ == "__main__":
    unittest.main()
