"""Draws night.png: buzzes heard in an hour of following by the hour of the sun at Blake Escarpment. python3 night_picture.py"""

import matplotlib
import numpy as np

import night

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

d = night.load()
_, at, take = night.draws(d["date"], 5, 2000)
f, a = plt.subplots(figsize=(10, 4.4), layout="constrained")
for start in range(0, 24, 3):
    k = (d["hour"] >= start) & (d["hour"] < start + 3)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = (take[at[k]] * d["n"][k, None]).sum(0) / (take[at[k]] * d["h"][k, None]).sum(0)
    low, high = np.nanpercentile(r[1:], (2.5, 97.5))
    dark = start < 6 or start >= 18
    a.bar(start, r[0], 3, align="edge", color="#26445f" if dark else "#e0a43a", edgecolor="white", linewidth=2)
    a.errorbar(start + 1.5, r[0], [[r[0] - low], [high - r[0]]], color="black", capsize=4, lw=1.3)
    a.text(start + 1.5, high + .15, f"{r[0]:.1f}\n{d['n'][k].sum():.0f} in {d['h'][k].sum():.0f} h", ha="center", va="bottom", fontsize=10)
a.set(xlim=(0, 24), xticks=range(0, 25, 3), ylim=(0, 10), xlabel="Hour by the sun (12 is noon)", ylabel="Buzzes heard in an hour of following")
a.spines[["top", "right"]].set_visible(False)
f.savefig(night.HERE / "night.png", dpi=110)
