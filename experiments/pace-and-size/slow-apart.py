"""Test 8 again without the whales that wore their tag on a day of one of the 55 on which the rule was made. After the count, found by our adviser

    python3 slow-apart.py clall.txt ListOfTagsUsed.txt"""

import sys

import numpy as np
import pandas as pd
from slow import SMALL, say
from tags import MALES

times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
females = list(sex.index[sex.sex.isin(["F", "AF"])])
made_on = {t[:8] for t in [*MALES, *females]}
draw = np.random.default_rng(1)
for name, tags in (("32 males off Norway", [t for t in times if t not in sex.index]), ("22 small whales", SMALL)):
    shared = [t for t in tags if t[:8] in made_on]
    print(f"{name}, on a day of the 55: {' '.join(shared)}")
    say("   without them", {t: times[t] for t in tags if t not in shared}, draw)
for name, tags in (("38 females", females), ("38 females and 22 small whales", [*females, *SMALL])):
    n = len({t[:8] for t in tags})
    print(f"{name} are from {n} days. If none of {n} independent days has a stretch of an adult male, up to {1 - 0.05 ** (1 / n):.1%} of days may (95%)")
