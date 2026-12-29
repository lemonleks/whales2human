"""lengths.png: every measured train by date and length, from spring.csv, third.csv and autumn.csv. python3 figures.py"""

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
LARGE, SMALL, INK = "#1f5fa8", "#c2410c", "#334155"
SEASONS = {
    "autumn": ("October to December 2023", "2023-10-01", "2024-01-01"),
    "spring": ("April to June 2024, tried out", "2024-04-01", "2024-07-01"),
    "third": ("July and August 2024", "2024-07-01", "2024-08-16"),
}


def metres(ms):
    return 5.736 + 1.258 * ms


def ms(length):
    return (length - 5.736) / 1.258


plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
there = [s for s in SEASONS if (HERE / f"{s}.csv").exists()]
wide = [(pd.Timestamp(SEASONS[s][2]) - pd.Timestamp(SEASONS[s][1])).days for s in there]
fig, axes = plt.subplots(1, len(there), figsize=(11, 4.8), sharey=True, squeeze=False, gridspec_kw={"width_ratios": wide})
for a, s in zip(axes[0], there):
    title, first, last = SEASONS[s]
    q, f = pd.read_csv(HERE / f"{s}.csv"), pd.read_csv(HERE / f"{s}-files.csv")
    q = q[q.spacing_ms.notna()]
    at = pd.to_datetime(q.date + " " + q.time)
    k = q.spacing_ms >= 7
    a.axhspan(6, 12, color="#e2e8f0", lw=0)
    a.scatter(at[k], metres(q.spacing_ms[k]), s=30, facecolors=LARGE if s != "spring" else "none", edgecolors=LARGE, linewidths=1.2, alpha=0.85, zorder=3)
    a.scatter(at[~k], metres(q.spacing_ms[~k]), s=30, facecolors=SMALL if s != "spring" else "none", edgecolors=SMALL, linewidths=1.2, alpha=0.85, zorder=3)
    day = pd.to_datetime(pd.unique(f.date))
    a.plot(day, [6.35] * len(day), "|", color=INK, ms=7, mew=1)
    a.set_title(title, fontsize=11)
    a.set(xlim=(pd.Timestamp(first), pd.Timestamp(last)), ylim=(6, 18.5))
    months = pd.date_range(first, last, freq="MS")
    a.set_xticks(months, [m.strftime("%b") for m in months], ha="left")
axes[0][0].set_ylabel("Length, metres")
axes[0][0].text(0.02, 0.475, "Females reach at most 12 m", transform=axes[0][0].transAxes, va="top", fontsize=10)
axes[0][0].text(0.02, 0.055, "days with files", transform=axes[0][0].transAxes, fontsize=9)
b = axes[0][-1].secondary_yaxis("right", functions=(ms, metres))
b.set(ylabel="From pulse to pulse, ms", yticks=range(1, 11))
b.spines["right"].set_visible(True)
b.spines["right"].set_color("#94a3b8")
fig.tight_layout()
fig.savefig(HERE / "lengths.png", dpi=110)
