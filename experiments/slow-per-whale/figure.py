"""python3 figure.py OUT.png        slow clicks of a hunting whale by the others that hunt in the recording and by those near to it, all three seasons. Needs matplotlib"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from after import SEASONS, read, seen

INK, SOFT, GRID, BLUE = "#1f1f1e", "#73726c", "#e8e7e1", "#2a78d6"
T = seen(read(SEASONS))
fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.3), dpi=200, sharey=True, gridspec_kw=dict(width_ratios=(6, 3.4), wspace=0.07))
for ax, (name, rows), title in zip(axes, T.items(), ("Whales that hunt in the recording", "Others closer than 30 degrees to it")):
    x = range(len(rows))
    ax.axhline(1, color=SOFT, lw=1)
    for i, (label, _, calls, o, lo, hi, _) in enumerate(rows):
        ax.plot([i, i], [lo, hi], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(i, o, "o", color=BLUE, ms=9, mec="white", mew=2, zorder=3)
        ax.text(i + 0.15, o, f"{o:.1f}", color=INK, va="center", fontsize=10, bbox=dict(fc="white", ec="none", pad=0.6), zorder=4)
    ax.set_xticks(x, [r[0] for r in rows])
    ax.set_xlim(-0.5, len(rows) - 0.35)
    ax.set_ylim(0, 2)
    ax.set_yticks([0, 0.5, 1, 1.5, 2])
    ax.set_xlabel(title, color=INK, fontsize=10.5)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#c9c8c0")
one = [r[6] for r in next(iter(T.values()))]
axes[0].plot(range(len(one)), one, color=SOFT, lw=1.5, ls=(0, (4, 3)), zorder=1)
axes[0].text(0.34, 1.80, "if a company called\nlike one whale", color=SOFT, fontsize=9.5, va="center")
axes[0].text(5.6, 1.04, "every whale as often", color=SOFT, fontsize=9.5, ha="right", va="bottom")
axes[0].set_ylabel("Slow clicks of one hunting whale,\n1 = the mean whale of its day", color=INK, fontsize=10.5)
fig.savefig(sys.argv[1], bbox_inches="tight", pad_inches=0.12)
