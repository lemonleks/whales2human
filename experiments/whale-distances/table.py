"""The table of all whales: python3 table.py distances.csv DISTANCE.csv ... BEARINGS.csv ... (told apart by their columns)

One line for each whale in each recording. Distances from distance.py, put right for the shape of the floor along the bearing (where.py). An empty high with a distance: no upper limit.
sure: yes if the limits lie less than a factor of two apart. In Wilkinson Basin no whale is called sure, because distances of ships failed there (ships.txt)"""

import sys

import numpy as np
import pandas as pd
import where

# On these days AE22023-705 heard pulses every 47 to 56 ms for minutes, from one side. That is no whale, days.csv of ../whale-minutes knows of no sperm whale there either
NO_WHALE = {"AE22023-705": ["20230222", "20230318", "20230319", "20230327", "20230328", "20230329", "20230530", "20230618", "20231011"]}
KEY = ["recorder", "recording", "whale"]
FAILED = ["AEON5WIB-696"]
EDGE = 39000  # m, distance.py looks no farther than 40 km

if __name__ == "__main__":
    parts = [pd.read_csv(f, dtype={"recorder": str}) for f in sys.argv[2:]]
    bearings = pd.concat([d for d in parts if "own" in d]).drop_duplicates(KEY)
    found = pd.concat([d for d in parts if "distance" in d]).drop_duplicates(KEY)
    t = found.merge(bearings.drop(columns="clicks"), on=KEY, how="left", validate="one_to_one")
    comb = [r[:8] in NO_WHALE.get(k, ()) for k, r in zip(t.recorder, t.recording)]
    t = t[[not c for c in comb]].copy()
    heard = t.distance.notna()
    for k in ("distance", "low", "high"):
        t[k] = [v if np.isnan(v) else np.inf if v > EDGE else where.true(where.SITE[r], c, v) for r, c, v in zip(t.recorder, t.compass, t[k])]
    t["why"] = np.select([~heard, np.isinf(t.distance)], ["nothing heard after the first arrival", "farther than can be told"], "")
    t.loc[t.why != "", ["distance", "low", "high"]] = np.nan
    t["sure"] = np.where(t.distance.isna(), "", np.where((t.high < 2 * t.low) & ~t.recorder.isin(FAILED), "yes", "no"))
    for k in ("distance", "low", "high"):
        t[k] = t[k].replace(np.inf, np.nan).round(-1).astype("Int64")
    for k in ("minutes", "arrivals"):
        t[k] = t[k].astype("Int64")
    t = t.rename(columns={"own": "bearing", "turn": "turn_deg_min", "interval": "interval_s"})
    t = t[
        [
            *KEY,
            "from",
            "to",
            "bearing",
            "compass",
            "turn_deg_min",
            "clicks",
            "interval_s",
            "loud",
            "noise",
            "minutes",
            "arrivals",
            "distance",
            "low",
            "high",
            "sure",
            "why",
        ]
    ]
    t.sort_values(KEY).to_csv(sys.argv[1], index=False)
    print(
        len(t),
        "whales,",
        t.distance.notna().sum(),
        "with a distance,",
        (t.sure == "yes").sum(),
        "with limits less than a factor of two apart,",
        (t.distance.notna() & t.high.isna()).sum(),
        "without an upper limit",
    )
    print(
        t[t.why != ""].why.value_counts().to_dict(), "|", sum(comb), "lines left out that are no whales |", t.compass.isna().sum(), "whales without a bearing"
    )
    print(
        t.assign(year=t.recording.str[:4], have=t.distance.notna(), good=t.sure == "yes")
        .groupby("recorder")
        .agg(whales=("have", "size"), days=("recording", lambda v: v.str[:8].nunique()), distance=("have", "sum"), sure=("good", "sum"))
        .to_string()
    )
