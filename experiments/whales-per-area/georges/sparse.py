"""How often does the rule speak if a day with whales has few recordings in which one can be followed? python3 sparse.py > sparse.txt"""

import collections

import georges as g
import numpy as np
import pandas as pd

if __name__ == "__main__":
    rng = np.random.default_rng(7)
    s = pd.read_csv(g.HERE / "sample.csv.gz")
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["month"], s["block"], s["time"] = s.day.dt.month, s.recording.str[9:11].astype(int) // 6, s.weight * 9.0
    s["week"] = (s.day - s.recorder.map({r: pd.Timestamp(a) for r, (_, a, _) in g.STAY.items()})).dt.days // 7
    days = s.drop_duplicates(["recorder", "day"])[["recorder", "day", "month"]].reset_index(drop=True)
    for k in (1, 3, 6):  # of the 18 recordings of one six-hour part of the day
        for spring, late in ((0.28, 0.02), (0.28, 0.10)):
            said, seen = collections.Counter(), []
            for _ in range(200):
                p = np.where(days.month.isin(g.SPRING), spring, np.where(days.month.isin(g.LATE), late, (spring + late) / 2))
                on = days.assign(on=rng.random(len(days)) < p, at=rng.integers(0, 4, len(days)))
                q = s.merge(on[["recorder", "day", "on", "at"]], on=["recorder", "day"])
                q["followed"] = 4.0 * (q.on & (q.block == q["at"]) & (rng.random(len(q)) < k / 18))
                seen.append((q.followed > 0).sum())
                said[g.judge(q, rng)[0]] += 1
            print(f"whales on {spring:.0%} of days in spring and {late:.0%} from July to October, one can be followed in {k} of 72 recordings of such a day: {dict(said)} of 200, recordings with a whale in the lot {np.median(seen):.0f}", flush=True)
