"""Counts bouts of slow clicks with a second whale in hearing, and pairs of tags with positions at the same time. Opens no outcome: no distance, no bearing, no motion.

Usage: python3 -B g_slow_clicks.py IN
"""

from itertools import combinations

import pandas as pd
from inputs import path

cols = ["role", "date", "n_buoys", "t0"]
b = pd.read_csv(path("male-slow-clicks-bouts.tsv"), sep="\t", usecols=cols + ["stream"])
r = pd.read_csv(path("male-slow-clicks-rows.tsv"), sep="\t", usecols=cols + ["kind"])
b = b[b.role.eq("holdout") & b.stream.eq("real")]
r = r[r.role.eq("holdout")]
cues = r[r.kind.eq("cue")]
print("S09 WhaleSonic, T-1439, original holdout (real stream means not shifted, NOT verified)")
print("Candidate slow-click bouts:", len(b), "; four buoys:", b.n_buoys.eq(4).sum())
for label, pairs in [("All", cues), ("Four-buoy only", cues[cues.n_buoys.eq(4)])]:
    dates = sorted(pairs.date.unique())
    print(label, "active second-direction rows:", len(pairs), "; distinct date/onsets:", len(pairs.drop_duplicates(["date", "t0"])), "; dates:", *dates)
    print("Dates also with click-rate controls:", r[r.kind.eq("ctrl") & r.date.isin(dates)].date.nunique(), "(not range controls)")
print("No confirmed male identities or paired range histories in those rows. All dates already used by T-1439.")

# Count paired timestamp coverage only. Replace coordinates by availability on input.
xy = ["Lat_whale", "Lon_whale"]
s = pd.read_csv(path("S299R-Supplement_data.csv"), usecols=["ind", "GMTtime", *xy], converters=dict.fromkeys(xy, lambda v: v not in {"", "NA", "NaN"}))
s["time"] = pd.to_datetime(s.GMTtime, format="mixed")
covered = s[s[xy].all(axis=1)]
print("S299R 2016–17 tags:", s.ind.nunique(), "; with modelled position entries:", covered.ind.nunique())
# At least two separated occasions with metadata for both tags. No call types,
# distances, bearings, or changes in them enter this coverage screen.
clocks = {tag: pd.DatetimeIndex(g.time.unique()).sort_values() for tag, g in covered.groupby("ind")}
for seconds in [30, 5]:
    found = []
    for a, b in combinations(clocks, 2):
        x, y = clocks[a], clocks[b]
        hits = x[y.get_indexer(x, method="nearest", tolerance=pd.Timedelta(seconds=seconds)) >= 0]
        if len(hits) and hits[-1] - hits[0] > pd.Timedelta(minutes=1):
            found.append((a, b))
    print(f"Modelled times within {seconds}s on repeated occasions >1 min apart:", len(found), found)
print("S299R has no slow-click labels. Marked S300F plots do not identify callers.")
print("Matched quiet ascents with known pair geometry, independent and fresh contrasts: unknown.")
