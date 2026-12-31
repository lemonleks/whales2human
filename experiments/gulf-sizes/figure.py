"""python3 figure.py OUT.png: the middle spacing of each week in the three seasons, for the picture of README.md"""

import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# isort: split
import sizes

INK, BLUE, ORANGE, PALE = "#334155", "#1f5fa8", "#d97706", "#e2e8f0"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": "#94a3b8", "axes.spines.top": False, "axes.spines.right": False})
TITLES = {"2022": "2022, the season that gave the question", "2023": "2023, counted by the plan", "2024": "2024, counted by the plan"}

k = sizes.tracks().dropna(subset=["tallest"])
fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.6), sharex=True, sharey=True, layout="constrained")
for a, (name, title) in zip(axes, TITLES.items()):
    g = k[k.recorder == name]
    g = g.assign(week=g.day // 7)
    w = g.groupby("week").tallest.quantile([0.25, 0.5, 0.75]).unstack()[g.groupby("week").size() >= sizes.LEAST]
    middle = w.index.to_numpy() * 7 + 3
    late, x = sizes.inside(middle), middle - np.datetime64(f"{name}-01-01").astype(int)
    a.axvspan(*(np.datetime64(f"{name}-{d}").astype(int) - np.datetime64(f"{name}-01-01").astype(int) for d in ("08-01", "11-01")), color="#fdf2e3", lw=0)
    for k_, colour in ((late, ORANGE), (~late, BLUE)):
        a.vlines(x[k_], w[0.25][k_], w[0.75][k_], color=colour, alpha=0.35, lw=3)
        a.plot(x[k_], w[0.5][k_], "o", color=colour, ms=6.5)
    a.set_title(f"{title}: {len(g):,} tracks".replace(",", " ", 0), loc="left", fontsize=11)
    a.set(ylim=(4.2, 8.8), xlim=(59, 400))
    a.grid(axis="y", color=PALE, lw=0.7)
    a.set_axisbelow(True)
    metres = a.secondary_yaxis("right", functions=(lambda ms: 1.258 * ms + 5.736, lambda m: (m - 5.736) / 1.258))
    metres.set_ticks([11, 12, 13, 14, 15, 16])
    metres.spines["right"].set_visible(False)
first = [(pd.Timestamp(2022, 1, 1) + pd.DateOffset(months=m) - pd.Timestamp(2022, 1, 1)).days for m in range(2, 13)]
axes[2].set_xticks(first, ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan"], ha="left")
axes[1].set_ylabel("Time between the pulses of a click, ms")
fig.text(1.005, 0.5, "Length by the formula of Growcott and others 2011, m", rotation=270, va="center", ha="left")
fig.savefig(sys.argv[1], dpi=110, bbox_inches="tight")
