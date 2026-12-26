"""Month by month, the map and what is heard: months.png. python3 figure.py FOLDER, FOLDER as for count.py"""

import pathlib
import sys

import count
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

LOW = 1.2e-5  # whales per 100 km2, the lower edge

if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(26), count.chart()
    s = count.table(folder, count.whales(folder))[0]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True, gridspec_kw={"wspace": 0.06})
    for ax, place in zip(axes, count.PLACES):
        c, x = m.loc[place], s[s.place == place]
        ax.axvspan(5.5, 11.5, color="0.95", lw=0)
        ax.fill_between(c.index, c.lower, c.upper, color="#00798c", alpha=0.18, lw=0)
        ax.plot(c.index, c.density, color="#00798c", lw=2, label="the map, with its limits")
        for month, q in x.groupby("month"):
            v, (lo, hi) = count.rate(q), count.limits(count.draws(q, rng))
            if v > 0:
                ax.errorbar(month, v, yerr=[[v - min(lo, v)], [max(hi, v) - v]], fmt="o", color="#d1495b", capsize=3, label="followed by their clicks")
            else:  # nobody: only how many there can be at most
                ax.errorbar(
                    month, max(hi, 1.5 * LOW), yerr=[[max(hi, 1.5 * LOW) * 0.5], [0]], uplims=True, fmt="none", color="#d1495b", label="nobody followed, limit"
                )
        ax.set(
            yscale="log",
            ylim=(LOW, 2),
            xlim=(0.5, 12.5),
            xticks=range(1, 13),
            xticklabels="JFMAMJJASOND",
            title=f"{place}, {x.time.sum() / 1440:.0f} days of sound",
        )
        ax.grid(axis="y", alpha=0.3)
    axes[0].set_ylabel("sperm whales per 100 km²")
    named = {}
    for ax in axes:
        named |= {b: a for a, b in zip(*ax.get_legend_handles_labels()) if b not in named}
    fig.legend(named.values(), named, loc="lower center", ncols=3, frameon=False, bbox_to_anchor=(0.5, -0.07))
    fig.savefig(count.HERE / "months.png", dpi=100, bbox_inches="tight")
