"""Rows of five windows (runs.py) for more whales, and with windows that begin one to four minutes earlier. After the count, without a vote

    python3 runs-moved.py clall.txt ListOfTagsUsed.txt"""

import sys

import numpy as np
import pandas as pd
from runs import classes, decided
from slow import SMALL
from tags import MALES

times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
groups = {
    "17 grown males": MALES,
    "32 males off Norway that met sonar": [t for t in times if t not in sex.index],
    "38 females": sex.index[sex.sex.isin(["F", "AF"])],
    "22 small whales of unknown sex, Azores and Gulf of Mexico": SMALL,
    "8 whales of unknown sex, Mediterranean": sex.index[sex.place == "Mediterranean"],
}
print("How many whales have a row of five windows or more as a social group, midsize, an adult male")
for name, tags in groups.items():
    found = []
    for earlier in (0, 60, 120, 180, 240):
        n = [decided(classes(np.r_[times[t][0] - earlier, times[t]] if earlier else times[t]))[1] > 0 for t in tags]
        found.append("/".join(map(str, np.sum(n, axis=0))))
    print(f"   {name}: {found[0]}. Windows one, two, three and four minutes earlier: {', '.join(found[1:])}")
