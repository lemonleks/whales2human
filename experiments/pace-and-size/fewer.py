"""How many windows of five minutes in a row does the method ask for? Solsona-Berga 2022 asks for five, Westell 2024 for a pattern that is constant across two or more. After the count of runs.py

    python3 fewer.py clall.txt ListOfTagsUsed.txt     as for again.py"""

import sys

import numpy as np
import pandas as pd
from bands import BANDS, windows
from slow import SMALL
from tags import MALES, classes

TWICE = {"sw19_243a", "sw19_248a", "sw19_253c"}  # as in again.py


def longest(c, k):
    """The longest row of windows of one class"""
    best = now = 0
    for x in c:
        now = now + 1 if x == k else 0
        best = max(best, now)
    return best


times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
GROUPS = (
    ("6 grown males off Kaikoura", [t for t in MALES if sex.place[t] == "Kaikoura"]),
    ("9 males off Norway", [t for t in MALES if sex.place[t] == "Norway"]),
    ("2 males south of Georges Bank", [t for t in MALES if t.startswith("sw03_197")]),
    ("29 more off Norway", [t for t in times if t not in sex.index and t not in TWICE]),
    ("38 females", list(sex.index[sex.sex.isin(["F", "AF"])])),
    ("22 small whales", SMALL),
)
for name, bands in list(BANDS.items())[:2]:
    print(name)
    for group, tags in GROUPS:
        c = {t: windows(times[t], bands) for t in tags}
        fast, slow = (np.array([longest(c[t], k) for t in tags]) for k in (0, 2))
        print(f"   {group}: " + "; ".join(f"{k} in a row {np.sum(fast >= k)} as a social group, {np.sum(slow >= k)} as an adult male, {np.sum((fast >= k) & (slow >= k))} as both" for k in (2, 3, 4, 5)))
        if group.startswith("6 grown"):
            print("      longest row as an adult male: " + ", ".join(f"{t[5:]} {v}" for t, v in zip(tags, slow)))

print("Windows of the 17 males at 0.6 s or less by the greatest depth in them, bands of the plan as in tags.txt: mean of the tags, and all windows together")
deep = {tag: v for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag", "z"]).groupby("tag") if tag in MALES}
for low, high in ((0, 250), (250, 600), (600, 3000)):
    fast = []
    for tag in MALES:
        v = deep[tag].drop_duplicates("t").sort_values("t")
        c, z = classes(v.t.to_numpy(), v.z.to_numpy()).T
        k = (c >= 0) & (z >= low) & (z < high)
        if k.any():
            fast.append((np.sum(c[k] == 0), k.sum()))
    fast = np.array(fast)
    print(f"   {low} to {high} m: {np.mean(fast[:, 0] / fast[:, 1]):.0%} of {len(fast)} tags, {fast[:, 0].sum()} of {fast[:, 1].sum()} windows, {fast[:, 0].sum() / fast[:, 1].sum():.0%}")
