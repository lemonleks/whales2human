"""Do the whales that arrive loud click as fast as the faint ones? Looked at after all counts, it decides nothing

    gunzip -k seen.csv.gz inside.csv.gz && python3 loud.py seen.csv inside.csv     # loud.txt

Whales of one recording with pulses 5 ms or more apart, where the upper hydrophone alone gives a spacing as well (`upper`). `loud`: dB over the noise. Ranges: 95% from draws of whole weeks"""

import sys

import numpy as np
import pandas as pd

PLACES = {"Entrance of the Gulf of Maine": ("2022", "2023", "2024"), "85 km inside": ("AEON2-507", "AEON2ECS-507", "AE22023-705"), "Jordan Basin": ("AEON4-504", "AEON4JOB-929")}
t = pd.concat([pd.read_csv(f, dtype={"recorder": str}) for f in sys.argv[1:]]).drop_duplicates(["recorder", "recording", "whale"])
t = t[(t.pulses >= 5) & t.upper.notna()].copy()
t["day"] = t.recording.str[:8]
t["week"] = pd.to_datetime(t.day).dt.strftime("%G%V")
draw = np.random.default_rng(1)
for place, recorders in PLACES.items():
    print(place)
    for low, high in ((0, 18), (18, 22), (22, 99)):
        g = t[t.recorder.isin(recorders) & (t.loud > low) & (t.loud <= high)]
        weeks = [x.interval.to_numpy() for _, x in g.groupby("week")]
        middle = [np.median(np.concatenate([weeks[i] for i in draw.integers(len(weeks), size=len(weeks))])) for _ in range(4000)]
        print(f"   {low} to {high} dB: {len(g)} whales of a recording on {g.day.nunique()} days, every {g.interval.median():.2f} s ({np.percentile(middle, 2.5):.2f} to {np.percentile(middle, 97.5):.2f}), "
              f"middle of the days {g.groupby('day').interval.median().median():.2f}. 0.6 s or faster {np.mean(g.interval <= .6):.0%}")
