"""The two pictures of README.md

python3 figures.py pulses TABLES   fetches the trains of the four days with the most measured trains again and writes pulses.csv: energy after the loudest pulse, one column for each train
python3 figures.py draw            pulses.png from pulses.csv, trains.csv and whales.csv, whales.png from whales.csv
"""

import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
WINTER, SUMMER, INK = "#1f5fa8", "#c2410c", "#334155"


def metres(ms):
    return 5.736 + 1.258 * ms


def ms(length):
    return (length - 5.736) / 1.258


def richest():
    """The four days with the most trains of 7 ms and more, in order of time"""
    t = pd.read_csv(HERE / "trains.csv")
    return sorted(t[t.spacing_ms >= 7].groupby("date").size().sort_values(ascending=False, kind="stable").index[:4])


if sys.argv[1] == "pulses":
    from concurrent.futures import ThreadPoolExecutor

    import lengths as l

    files, out = {l.name(f): f for f in l.listed(pathlib.Path(sys.argv[2]), "2015-08-01", "2022-12-30")}, {}
    known = pd.read_csv(HERE / "trains.csv")
    for d in richest():
        c = [t for t, n in zip(l.taken(l.trains(files[d])), known.loud_clicks[known.date == d]) if n >= l.CLICKS]
        with ThreadPoolExecutor(6) as pool:
            out |= {f"{d} {t[0]:.2f}": 10 * np.log10(e[416:752]) for t, e in zip(c, pool.map(lambda t: l.around(d, t), c))}  # 1 to 22 ms
    pd.DataFrame({"ms": np.arange(16, 352) / l.FS * 1000} | out).round({"ms": 4} | dict.fromkeys(out, 1)).to_csv(HERE / "pulses.csv", index=False)
    sys.exit()

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
w = pd.read_csv(HERE / "whales.csv", parse_dates=["date"])

p = pd.read_csv(HERE / "pulses.csv")
after = p.ms.to_numpy()
fig, ax = plt.subplots(1, 4, figsize=(11, 5.6))
for a, d in zip(ax, richest()):
    c = [k for k in p.columns[1:] if k.startswith(d)]
    y = p[c].to_numpy().T
    y = y - np.median(y[:, (after > 3) & (after < 20)], axis=1)[:, None]
    own = w.spacing_ms[w.date == d].iloc[0]
    a.imshow(y, aspect="auto", extent=(after[0], after[-1], len(c), 0), vmin=-2, vmax=6, cmap="Blues", interpolation="nearest")
    clock = [f"{int(float(k.split()[1]) // 3600)}:{int(float(k.split()[1]) % 3600 // 60):02d}" for k in c]
    shown = np.unique(np.linspace(0, len(c) - 1, 7).round().astype(int))
    a.set_yticks(shown + 0.5, [clock[k] for k in shown], fontsize=9)
    a.set_xticks([5, 10, 15, 20])
    a.tick_params(length=0)
    for n in (1, 2):
        a.annotate("", (n * own, 0), (n * own, -0.9), arrowprops={"arrowstyle": "-|>", "color": SUMMER, "lw": 1.5}, annotation_clip=False)
    a.set_title(f"{pd.Timestamp(d):%-d %B %Y}\n{own:.2f} ms, about {metres(own):.1f} m", fontsize=10.5, pad=20)
    a.spines[["left", "bottom"]].set_visible(False)
ax[0].set_ylabel("Trains of clicks, the earliest on top, hour in UTC")
fig.supxlabel("Milliseconds after the loudest pulse of the click", fontsize=11, color=INK)
fig.tight_layout()
fig.savefig(HERE / "pulses.png", dpi=110)

w = w[w.spacing_ms >= 7]
fig, a = plt.subplots(figsize=(9, 4.6))
a.axhspan(9.5, 12, color="#e2e8f0", lw=0)
a.text(4, 11.85, "Females reach at most 12 m. This method cannot measure them in groups", va="top", fontsize=10)
for season, colour in (("November to April", WINTER), ("May to October", SUMMER)):
    for part, face in (("2015 to 2018", "none"), ("2019 to 2022", colour)):
        k = w[(w.season == season) & (w.part == part)]
        a.scatter(k.date.dt.dayofyear, metres(k.spacing_ms), s=38, facecolors=face, edgecolors=colour, linewidths=1.3, alpha=0.9, zorder=3)
a.scatter([], [], s=38, facecolors="none", edgecolors=INK, label="2015, 2017 and 2018, tried out")
a.scatter([], [], s=38, color=INK, label="2019 to 2022, counted by plan")
a.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 0.3), fontsize=10)
first = pd.to_datetime([f"2019-{m:02d}-01" for m in range(1, 13)])
a.set_xticks(first.dayofyear + 14, first.strftime("%b"))
a.tick_params(axis="x", length=0)
for x in first.dayofyear[1:]:
    a.axvline(x, color="#eef2f6", lw=1, zorder=0)
a.set(xlim=(1, 366), ylim=(9.5, 18), ylabel="Length, metres")
b = a.secondary_yaxis("right", functions=(ms, metres))
b.set(ylabel="From pulse to pulse, ms", yticks=[4, 5, 6, 7, 8, 9])
b.spines["right"].set_visible(True)
b.spines["right"].set_color("#94a3b8")
fig.tight_layout()
fig.savefig(HERE / "whales.png", dpi=110)
