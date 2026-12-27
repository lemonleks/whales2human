"""python3 test_spring.py: made-up tables of 2021, for which the answer is known"""

import pathlib
import tempfile
import unittest

import numpy as np
import pandas as pd
import spring
from spring import HERE, SPRING, c


def sea(folder, days, metres=3000, pulses=True):
    """days(date) says how many of the recordings drawn on this day have one whale of seven minutes"""
    s = pd.read_csv(HERE / "sample.csv.gz")
    s["day"] = pd.to_datetime(s.recording.str[:8])
    hit = s.groupby("day").cumcount() < s.day.map(days)
    w = s[hit].assign(whale=0, **{"from": 0.5, "to": 6.5})
    key = [*c.KEY, "whale"]
    w[[*key, "from", "to"]].to_csv(folder / "bearings.csv", index=False)
    w[key].assign(distance=metres, low=metres * 0.8, high=metres * 1.2).to_csv(folder / "distance.csv", index=False)
    w[key].assign(pulses=5.0)[: None if pulses else 0].to_csv(folder / "pulses.csv.gz", index=False)
    s[c.KEY].assign(seconds=540, noise=-70.0, clicks=0, whales=hit.astype(int)).to_csv(folder / "heard.csv.gz", index=False)


class Spring(unittest.TestCase):
    def said(self, days, **more):
        with tempfile.TemporaryDirectory() as t:
            folder = pathlib.Path(t)
            sea(folder, days, **more)
            s, lost, empty = c.table(folder, spring.whales(folder), sample=HERE / "sample.csv.gz")
            self.assertEqual((lost, empty), (0, 0))
            self.assertAlmostEqual(s.weight.sum(), 24048, places=2)
            return spring.judge(s, c.chart(), np.random.default_rng(1))

    def test_a_rich_spring(self):
        self.assertEqual(self.said(lambda d: 2 * (d.month in SPRING and d.day % 3 == 0) + (d.day == 5))[0], "SPRING AGAIN")

    def test_nothing_is_counted_if_something_is_missing(self):
        for name in ("distance.csv", "heard.csv.gz"):
            with tempfile.TemporaryDirectory() as t:
                folder = pathlib.Path(t)
                sea(folder, lambda d: int(d.day % 3 == 0))
                spring.complete(folder, spring.whales(folder))
                pd.read_csv(folder / name)[:-1].to_csv(folder / name, index=False)
                with self.assertRaises(SystemExit):
                    spring.complete(folder, spring.whales(folder))

    def test_many_whales_all_year_are_no_spring(self):
        said, here, ratio = self.said(lambda d: int(d.day % 3 == 0) * (2 if d.month in SPRING else 1))
        self.assertGreater(here[0], spring.MAP)
        self.assertEqual(said, "CANNOT TELL")
        self.assertTrue(ratio[0] < 1 < ratio[1])

    def test_a_poor_spring(self):
        self.assertEqual(self.said(lambda d: int(d.month not in SPRING))[0], "NOT AGAIN")

    def test_nobody_at_all(self):
        said, here, *_ = self.said(lambda d: 0)
        self.assertNotEqual(said, "SPRING AGAIN")
        self.assertGreater(here[1], 0)  # a lot without a whale is no sea without one

    def test_far_whales_do_not_count(self):
        self.assertNotEqual(self.said(lambda d: 3 * (d.month in SPRING), metres=9000)[0], "SPRING AGAIN")


if __name__ == "__main__":
    unittest.main()
