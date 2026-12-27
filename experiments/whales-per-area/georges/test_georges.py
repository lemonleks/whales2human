"""python3 test_georges.py: made-up tables of Georges Basin, for which the answer is known"""

import pathlib
import tempfile
import unittest

import georges
import numpy as np
import pandas as pd
from georges import HERE, LATE, SPRING, c


def sea(folder, days):
    """days(date) says how many of the recordings drawn on this day have one whale of seven minutes"""
    s = pd.read_csv(HERE / "sample.csv.gz")
    s["day"] = pd.to_datetime(s.recording.str[:8])
    hit = s.groupby(["recorder", "day"]).cumcount() < s.day.map(days)
    w = s[hit].assign(whale=0, **{"from": 0.5, "to": 6.5})
    key = [*c.KEY, "whale"]
    w[[*key, "from", "to"]].to_csv(folder / "bearings.csv", index=False)
    w[key].assign(pulses=5.0).to_csv(folder / "pulses.csv.gz", index=False)
    s[c.KEY].assign(seconds=540, noise=-70.0, clicks=0, whales=hit.astype(int)).to_csv(folder / "heard.csv.gz", index=False)


class Georges(unittest.TestCase):
    def said(self, days):
        with tempfile.TemporaryDirectory() as t:
            sea(pathlib.Path(t), days)
            return georges.judge(georges.table(pathlib.Path(t)), np.random.default_rng(1))[0]

    def test_inside_in_spring(self):
        self.assertEqual(self.said(lambda d: 3 * (d.month in SPRING and d.day % 4 == 0) + (d.day == 9)), "INSIDE IN SPRING")

    def test_the_season_of_the_map(self):
        self.assertEqual(self.said(lambda d: 3 * (d.month in LATE and d.day % 4 == 0) + (d.day == 9)), "NOT SO")

    def test_no_season(self):
        self.assertEqual(self.said(lambda d: int(d.day % 4 == 0)), "CANNOT TELL")

    def test_one_year_alone_is_not_enough(self):
        self.assertEqual(self.said(lambda d: 6 * (d.month in SPRING and d.year == 2022 and d.day % 2 == 0) + (d.month in LATE and d.year == 2024 and d.day % 9 == 0)), "CANNOT TELL")

    def test_a_lost_recording_stops_the_count(self):
        with tempfile.TemporaryDirectory() as t:
            folder = pathlib.Path(t)
            sea(folder, lambda d: int(d.day % 4 == 0))
            for name in ("heard.csv.gz", "bearings.csv"):
                keep = (folder / name).read_bytes()
                pd.read_csv(folder / name)[:-1].to_csv(folder / name, index=False)
                with self.assertRaises(SystemExit):
                    georges.table(folder)
                (folder / name).write_bytes(keep)


if __name__ == "__main__":
    unittest.main()
