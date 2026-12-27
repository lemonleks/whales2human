"""If the springs of 2022 and 2024 had been like the days in NOAA's table, how often would the lot hold no followed whale from February to May? python3 zero.py > zero.txt. Written after the count"""

import georges as g
import numpy as np
import pandas as pd

if __name__ == "__main__":
    rng = np.random.default_rng(11)
    s = pd.read_csv(g.HERE / "sample.csv.gz")
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["block"] = s.recording.str[9:11].astype(int) // 6
    q = s[s.day.dt.month.isin(g.SPRING)]
    days = q.drop_duplicates(["recorder", "day"])[["recorder", "day"]].reset_index(drop=True)
    q = q.merge(days.assign(i=np.arange(len(days))), on=["recorder", "day"])
    i, block = q.i.to_numpy(), q.block.to_numpy()
    week = days.groupby(["recorder", days.day.dt.to_period("W")]).ngroup().to_numpy()
    print(f"February to May: {len(q)} recordings on {len(days)} days")
    for share in (0.283, 0.407):  # 45 of 159 days in all years, 44 of 108 in 2023
        for k in (1, 3):  # of the 72 recordings of a day with whales, all in one of its four parts
            for how in ("days", "weeks"):
                n = []
                for _ in range(4000):
                    on = rng.random(len(days)) < share if how == "days" else (rng.random(week.max() + 1) < share / 0.75)[week] & (rng.random(len(days)) < 0.75)
                    n.append((on[i] & (block == rng.integers(0, 4, len(days))[i]) & (rng.random(len(q)) < k / 18)).sum())
                print(f"  whales on {share:.0%} of days, {how} by lot, one can be followed in {k} of 72 recordings: {np.mean(n):.1f} expected, none in {np.mean(np.array(n) == 0):.2%}")
