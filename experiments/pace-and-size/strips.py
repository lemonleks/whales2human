"""55 tags on whales, five minutes by five minutes: the class that the time between clicks gives them, by the limits of Posdaljian 2024 and Westell 2024

    python3 strips.py clall.txt ListOfTagsUsed.txt strips.png"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from bands import BANDS, windows
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from runs import decided
from tags import MALES

HOURS, HERE = 16, next(iter(BANDS.values()))  # the limits of Posdaljian 2024 and Westell 2024
times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
f, axes = plt.subplots(3, 1, figsize=(12, 10), height_ratios=(38, 6, 11), sharex=True)
kaikoura = [t for t in MALES if sex.place[t] == "Kaikoura"]
groups = ("38 tags on females", sex.index[sex.sex.isin(["F", "AF"])]), ("Six different grown males off Kaikōura", kaikoura), ("Males: nine tags off Norway, two south of Georges Bank", [t for t in MALES if t not in kaikoura])
for a, (name, tags) in zip(axes, groups):
    c = sorted((windows(times[t], HERE) for t in tags), key=lambda c: np.mean(c[c >= 0] == 0) - np.mean(c[c >= 0] == 2))
    image = np.full((len(c), HOURS * 12), -1)
    for row, v in zip(image, c):
        row[: len(v)] = v[: len(row)]
    a.imshow(image, aspect="auto", interpolation="nearest", cmap=ListedColormap(["white", "#c8641e", "0.72", "#1f5f99"]), vmin=-1, vmax=2, extent=(0, HOURS, len(c), 0))
    for y in range(1, len(c)):
        a.axhline(y, color="white", lw=1.5)
    n = [decided(v)[1] > 0 for v in c]
    a.set_title(f"{name}. Lines with five windows or more in a row of one colour: orange {sum(x[0] for x in n)}, blue {sum(x[2] for x in n)}", loc="left", fontsize=11)
    a.set_yticks([])
axes[2].set_xlabel(f"hours after the first click, up to {HOURS}. White: hardly any clicks, mostly at the surface, or the tag is off")
axes[0].set_ylabel("one line, one tag")
axes[0].legend(handles=[Patch(color=c, label=t) for c, t in (("#c8641e", "0.6 s or less from click to click, “social group”"), ("0.72", "between, “midsize”"), ("#1f5f99", "0.8 s or more, “adult male”"))], loc="lower right", fontsize=9, framealpha=1)
plt.tight_layout()
plt.savefig(sys.argv[3], dpi=90)
