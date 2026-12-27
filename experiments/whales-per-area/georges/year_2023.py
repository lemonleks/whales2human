"""A control: do our programs follow whales in Georges Basin on the days on which NOAA's table has them? The spring of 2023. python3 year_2023.py FOLDER, or check

Written before anything of 2023 was listened to by these programs. FOLDER holds heard-2023.csv.gz (../heard.py), the lot is sample-2023.csv.gz (GEORGES=2023 python3 draw_georges.py)"""

import io
import pathlib
import sys
import urllib.request

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DAYS = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
OTHERS, SHARE = 2080, 44 / 108  # recordings from February to May 2022, 2024 and 2025 without a whale; days with whales in the table, February to May 2023
RARE = -np.log(0.025)  # so many expected recordings make none a matter of 1 in 40


def judge(x, rng):
    """x: one line for each drawn recording of a day with whales in the table, February to May: week, on (is a whale followed?)"""
    k, n = (x.groupby("week").on.agg(f).to_numpy(float) for f in ("sum", "size"))
    i = rng.integers(0, len(k), (4000, len(k)))
    # a day more of each kind, so that few whales are not taken for certainty
    low, high = np.percentile(rng.gamma(k[i].sum(1) + 1e-9, 1) / n[i].sum(1), 2.5), np.percentile(rng.gamma(k[i].sum(1) + 1, 1) / n[i].sum(1), 97.5)
    said = "A YEAR OF ITS OWN" if low * SHARE * OTHERS > RARE else "NOT THE SAME MEASURE" if high * SHARE * OTHERS < RARE else "CANNOT TELL"
    return said, k.sum() / n.sum(), low, high


def check():
    rng = np.random.default_rng(1)
    made = lambda p: pd.DataFrame({"week": np.repeat(np.arange(12), 30), "on": rng.random(360) < p})
    said = [judge(made(p), rng)[0] for p in (0.10, 0.0)]
    assert said == ["A YEAR OF ITS OWN", "CANNOT TELL"], said
    assert judge(pd.DataFrame({"week": np.repeat(np.arange(12), 300), "on": False}), rng)[0] == "NOT THE SAME MEASURE"
    print("the rule says what it should")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        sys.exit(check())
    s = pd.read_csv(HERE / "sample-2023.csv.gz")
    h = pd.read_csv(pathlib.Path(sys.argv[1]) / "heard-2023.csv.gz")
    s = s.merge(h, on=["recorder", "recording"], how="left", validate="one_to_one")
    if s.whales.isna().any():
        sys.exit(f"NOT COUNTED: {s.whales.isna().sum()} recordings not heard")
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(DAYS).read()))
    d = d[(d.species == "SPWH") & (d.deployment_id == "UNH:UNH_Gulf-of-Maine_2022-12_AEON3-GEB-HF")][["date", "presence"]]
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["on"], s["month"], s["week"], s["date"] = s.whales > 0, s.day.dt.month, (s.day - s.day.min()).dt.days // 7, s.day.dt.strftime("%Y-%m-%d")
    s = s.merge(d, on="date", how="left").fillna({"presence": "not in the table"})
    spring = s[s.month.isin((2, 3, 4, 5)) & (s.day.dt.year == 2023)]
    said, share, low, high = judge(spring[spring.presence == "y"], np.random.default_rng(2023))
    print(f"February to May 2023, days with whales in the table: a whale followed in {share:.2%} of the recordings (95% {low:.2%} to {high:.2%}), {spring[spring.presence == 'y'].on.sum()} of {(spring.presence == 'y').sum()}")
    print(f"With this share {share * SHARE * OTHERS:.1f} recordings with a whale were to be expected in the springs of the other years ({low * SHARE * OTHERS:.1f} to {high * SHARE * OTHERS:.1f}), and there were none\n{said}\n")
    for name, q in s.groupby([s.day.dt.strftime("%Y-%m"), "presence"]):
        print(f"  {name[0]} table says {name[1]}: {q.date.nunique()} days, a whale followed in {q.on.sum()} of {len(q)} recordings, on {q[q.on].date.nunique()} days")
