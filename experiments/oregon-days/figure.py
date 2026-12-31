"""python3 figure.py OUT.png [DAYS.csv]: every day from September 2015 to December 2024, by the share of its recordings that the program marks, and with a dot if a marked one has a repeated spacing of 5 to 10 ms inside the clicks. From days.csv"""

import pathlib
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-seasons"))
from fetch import outside  # noqa: E402

INK, CLOSED, SPACING = "#334155", "#cbd5e1", "#ea580c"
SHARE = LinearSegmentedColormap.from_list("share", ["#dbe7f3", "#7fa9d4", "#1f5fa8", "#0b2e5c"])


def main(out, days=HERE / "days.csv"):
    d = pd.read_csv(days, parse_dates=["date_utc"])
    years = sorted(d.date_utc.dt.year.unique())
    grid = np.full((len(years), 366), np.nan)
    leap = pd.to_datetime("2024-" + d.date_utc.dt.strftime("%m-%d")).dt.day_of_year - 1  # one column for each date
    grid[d.date_utc.dt.year - years[0], leap] = d.percent_marked.where(d.state == "answer")
    fig, a = plt.subplots(figsize=(10, 4.2))
    a.set_facecolor("white")
    shade = a.imshow(np.repeat(grid, 10, axis=0)[: 10 * len(years)], aspect="auto", cmap=SHARE, vmin=0, vmax=100, interpolation="none", extent=(0, 366, len(years) - 0.5, -0.5))
    for y in range(len(years) - 1):
        a.axhline(y + 0.5, color="white", lw=5)
    shut = d[d.state == "kept closed by T-1778"]
    for y, g in shut.groupby(shut.date_utc.dt.year):
        k = leap[g.index]
        a.barh(y - years[0], k.max() - k.min() + 1, left=k.min(), height=0.62, facecolor="none", edgecolor=CLOSED, hatch="////", lw=0)
    big = d.with_spacing > 0
    a.scatter(leap[big] + 0.5, d.date_utc.dt.year[big] - years[0], s=9, color=SPACING, linewidths=0, zorder=3)
    first = pd.date_range("2024-01-01", periods=12, freq="MS").day_of_year.to_numpy() - 1
    for x in first[1:]:
        a.axvline(x, color="#94a3b8", lw=0.5, alpha=0.6)
    a.set(xlim=(0, 366), ylim=(len(years) - 0.5, -0.5), yticks=range(len(years)), yticklabels=years)
    a.set_xticks(first + 15, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    a.tick_params(length=0, colors=INK)
    for s in a.spines.values():
        s.set_visible(False)
    bar = fig.colorbar(shade, ax=a, fraction=0.025, pad=0.02, ticks=[0, 50, 100], format="%d%%")
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=INK)
    fig.tight_layout()
    fig.savefig(outside(out), dpi=110)


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))
