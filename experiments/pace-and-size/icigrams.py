"""ICIgrams of the six males off Kaikoura, in the bands of Solsona-Berga 2022: which share of the gaps between clicks lies in each band, five minutes by five minutes

    python3 icigrams.py clall.txt ListOfTagsUsed.txt kaikoura.png"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from bands import CENTRED
from tags import LEAST, MALES, WINDOW

sex = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
tags = [t for t in MALES if sex.place[t] == "Kaikoura"]
table = pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
f, axes = plt.subplots(3, 2, figsize=(12, 8.5), sharex=True, sharey=True, layout="constrained")
for a, tag in zip(axes.T.ravel(), tags):
    t = np.unique(table.t[table.tag == tag])
    gap, at = np.diff(t), t[1:] - t[0]
    n = int(at[-1] // WINDOW) + 1
    h = np.histogram2d(gap, at, bins=(CENTRED, np.arange(n + 1) * WINDOW))[0]
    enough = h.sum(0) >= LEAST
    share = np.where(enough, h / np.maximum(h.sum(0), 1), np.nan)
    image = a.imshow(share, origin="lower", aspect="auto", cmap="YlOrBr", vmin=0, vmax=0.7, extent=(0, n * WINDOW / 3600, CENTRED[0], CENTRED[-1]), interpolation="nearest")
    top = np.argmax(h, 0)[enough]
    a.plot((np.flatnonzero(enough) + 0.5) * WINDOW / 3600, 0.4 + 0.1 * top, "s", color="black", ms=3)
    for y in (0.65, 0.75):
        a.axhline(y, color="#1f5f99", lw=1)
    a.set_title(f"{tag}, at 0.6 s or less in {np.sum(top < 3)} of {len(top)} windows", loc="left", fontsize=11)
    a.set_xlim(0, 8.2)
for a in axes[:, 0]:
    a.set_ylabel("s from click to click")
for a in axes[-1]:
    a.set_xlabel("hours after the first click")
f.colorbar(image, ax=axes, label="share of the gaps between clicks in these five minutes", shrink=0.6)
plt.savefig(sys.argv[3], dpi=90)
