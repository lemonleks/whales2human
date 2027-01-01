"""python3 months.py: months.png, the share of the counted days with whales in each month, from every-day.csv, and what the page says of the months (months.txt)"""

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LEAST = 10  # days: a month with fewer is left empty

q = pd.read_csv(HERE / "every-day.csv")
q = q[q.sound == "counted"].assign(year=q.date.str[:4].astype(int), month=q.date.str[5:7].astype(int))
g = q.groupby(["year", "month"]).whales.agg(["mean", "size"])
share = (100 * g["mean"]).where(g["size"] >= LEAST).unstack().reindex(columns=range(1, 13))
year = q.groupby("year").whales.agg(["mean", "size"])

f, ax = plt.subplots(figsize=(10, 6.3))
ax.pcolormesh(np.arange(13), np.arange(len(share) + 1), share, cmap="Blues", vmin=0, vmax=115, edgecolors="white", linewidth=2)
for i, y in enumerate(share.index):
    for m in range(12):
        v = share.iloc[i, m]
        ax.text(m + 0.5, i + 0.5, "" if np.isnan(v) else f"{v:.0f}", ha="center", va="center", fontsize=11, color="white" if v > 65 else "#222222")
    ax.text(12.15, i + 0.5, f"{100 * year['mean'][y]:.0f}% of {year['size'][y]} days", va="center", fontsize=10, color="#444444")
for y, m, text in ((2017, 6, "second hydrophone from 13 June 2017"), (2025, 3, "third from 10 April 2025")):  # drawn at the month in which it was changed
    i = list(share.index).index(y)
    ax.plot([0, m - 1, m - 1, 12] if m > 1 else [0, 12], [i + 1, i + 1, i, i], color="#c4501b", lw=2, clip_on=False)
ax.set(xlim=(0, 12), ylim=(len(share), 0), xticks=np.arange(12) + 0.5, yticks=np.arange(len(share)) + 0.5)
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], fontsize=11)
ax.set_yticklabels(share.index, fontsize=11)
ax.tick_params(length=0)
ax.xaxis.tick_top()
for s in ax.spines.values():
    s.set_visible(False)
f.subplots_adjust(left=0.06, right=0.84, top=0.94, bottom=0.02)
f.savefig(HERE / "months.png", dpi=110)
new = q[q.date >= "2023"]
print(f"{len(q):,} days, {int(q.whales.sum()):,} with whales. Since 2023 {len(new):,} and {int(new.whales.sum())}")
month = q.assign(m=q.date.str[:7]).groupby("m").whales.agg(["sum", "size"])
late, before = month.loc["2025-10":"2026-01"], month.loc[:"2024-08"]
print(f"October 2025 to January 2026: {int(late['sum'].sum())} of {late['size'].sum()} days, by month {', '.join(f'{100 * x:.0f}' for x in late['sum'] / late['size'])}%")
full = before.reindex(pd.period_range(before.index[0], before.index[-1], freq="M").astype(str)).rolling(4).sum()  # empty if one of the four has no sound
best = (full["sum"] / full["size"]).idxmax()
print(f"the best four months in a row on the first two hydrophones, to {best}: {full['sum'][best]:.0f} of {full['size'][best]:.0f} days")
high = (month["sum"] / month["size"])[month["size"] >= LEAST].loc[:"2025-09"]
print(f"the highest month before October 2025: {100 * high.max():.0f}%, {high.idxmax()}")
