"""What Figure 4 of Oestreich and others 2024 is made of

    python3 figure4.py FOLDER [PICTURE.png]

FOLDER is outputs/files/acoustic_outputs of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4. ICI_stats.csv there holds the mean, the lowest and the highest of the figure's twelve "monthly" curves, clicks_soldeg.csv the 770,517 distances between clicks that they are made from.
"""

import sys

import numpy as np
import pandas as pd

A = sys.argv[1] + "/"
clicks, theirs = pd.read_csv(A + "clicks_soldeg.csv"), pd.read_csv(A + "ICI_stats.csv", encoding="utf-8-sig")
MACHINE = clicks.time.str[:10].between("2016-07-25", "2016-07-28")  # something ticks every half second, see ../monterey-accuracy-card.md
edge = [0.425]
while len(edge) < len(theirs):
    edge.append(edge[-1] + 0.025)
MONTHS = [(y, m) for y in range(2015, 2023) for m in range(1, 13) if (y, m) >= (2015, 8)]


def shares(clicks, groups):
    """Share of the intervals in each bin, for each group of months"""
    h = np.zeros((len(MONTHS), len(edge)))
    np.add.at(h, ((clicks.year - 2015) * 12 + clicks.month - 8, np.searchsorted(edge, clicks.ICI, "left")), 1)
    h = np.array([h[[pick(*x) for x in MONTHS]].sum(axis=0) for pick in groups])
    return h / h.sum(axis=1, keepdims=True)


STRETCHES = [((2017, m), (2022, m)) for m in (1, 2, 3, 4, 5, 7)] + [((2015, m), (2022, m)) for m in (8, 9, 10, 11, 12)] + [((2017, 5), (2022, 12))]
stretch = shares(clicks, [lambda y, m, a=a, z=z: a <= (y, m) <= z for a, z in STRETCHES])
CALENDAR = [lambda y, m, k=k: m == k for k in range(1, 13)]
month, clean = shares(clicks, CALENDAR), shares(clicks[~MACHINE], CALENDAR)
published = np.array([theirs.pd_mean, theirs.pd_min, theirs.pd_max])
for name, p in (("twelve stretches of years", stretch), ("twelve months", month)):
    print(f"{name}: largest difference from the 207 published numbers {np.abs(np.array([p.mean(0), p.min(0), p.max(0)]) - published).max():.1e}")
every = np.zeros((len(MONTHS) + 1, len(edge)))
np.add.at(every, ((clicks.year - 2015) * 12 + clicks.month - 7, np.searchsorted(edge, clicks.ICI, "left")), 1)
every = every.cumsum(axis=0)
pairs = [(a, z) for a in range(len(MONTHS)) for z in range(a + 1, len(MONTHS) + 1)]
h = np.array([every[z] - every[a] for a, z in pairs])
h /= h.sum(axis=1, keepdims=True)
inside = np.flatnonzero(((h > published[1] - 1e-9) & (h < published[2] + 1e-9)).all(axis=1))
needed = set()
for bound in (published[1], published[2]):
    for i in range(len(edge)):
        hit = inside[np.abs(h[inside, i] - bound[i]) < 1e-9]
        if len(hit) == 1:
            needed.add((MONTHS[pairs[hit[0]][0]], MONTHS[pairs[hit[0]][1] - 1]))
print(
    f"of all {len(pairs):,} stretches of whole months {len(inside)} lie between the published lowest and highest curve, and {len(needed)} of them are needed to reach both. These are the twelve: {needed == set(STRETCHES)}"
)
low, high = max(a for a, _ in STRETCHES), min(z for _, z in STRETCHES)
print("intervals in all twelve stretches:", sum(low <= x <= high for x in zip(clicks.year, clicks.month)), "of", len(clicks))
i = 4
print(
    f"share of the intervals at {theirs.ICI[i]:.3f} s: published {100 * published[1, i]:.1f} to {100 * published[2, i]:.1f}%, months {100 * month[:, i].min():.1f} to {100 * month[:, i].max():.1f}%, without the machine of July 2016 to {100 * clean[:, i].max():.1f}%"
)
short, long = clicks.ICI < 0.6, clicks.ICI > 0.8
by = pd.DataFrame({"under 0.6 s": 100 * short, "over 0.8 s": 100 * long})[~MACHINE].groupby(clicks.month).mean()
print("share in each month, without the machine:\n" + by.round(1).T.to_string())
mean = clicks[~MACHINE].groupby(["year", "month"]).ICI.mean()
winter = mean.index.get_level_values("month").isin([11, 12, 1, 2, 3, 4])
r = np.random.default_rng(1)
draw = [r.choice(mean[k], (10000, k.sum())).mean(axis=1) for k in (winter, ~winter)]
low, high = np.percentile(draw[0] / draw[1], (2.5, 97.5))
print(
    f"mean interval, mean of the single months: November to April {mean[winter].mean():.2f} s, May to October {mean[~winter].mean():.2f} s, ratio {mean[winter].mean() / mean[~winter].mean():.2f} ({low:.2f} to {high:.2f})"
)
each = pd.DataFrame({"short": short, "long": long}).groupby([clicks.year, clicks.month])
print(f"single months: {len(each)}, with both kinds {int((each.sum() > 0).all(axis=1).sum())}. Share under 0.6 s from {100 * each.short.mean().min():.0f} to {100 * each.short.mean().max():.0f}%")

if len(sys.argv) > 2:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True, layout="constrained")
    for ax, p, title in ((axes[0], stretch, "The twelve curves behind Figure 4:\noverlapping stretches of five to seven years"), (axes[1], clean, "The twelve months of the calendar")):
        ax.plot(theirs.ICI, 100 * p.T, lw=1, color="#2b6cb0", alpha=0.6)
        ax.set(title=title, xlabel="from one click to the next, s", xlim=(0.4, 1.6))
        ax.spines[["top", "right"]].set_visible(False)
    for k, name, at in ((5, "June", (0.41, 1.35)), (6, "July", (0.555, 8.9))):
        axes[1].plot(theirs.ICI, 100 * clean[k], lw=2.2, color="#c05621")
        axes[1].text(*at, name, color="#c05621")
    axes[0].set(ylabel="share of the intervals, %", ylim=(0, None))
    fig.savefig(sys.argv[2], dpi=110)
