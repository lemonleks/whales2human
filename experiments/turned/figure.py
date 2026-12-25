"""python3 figure.py test.png      the spacing in two parts of one track, and of two whales, from the published tables"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import turned as T

INK, SOFT, GRID, ONE, TWO = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#e34948"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID})
D, free, few, P = T.table([n for n in T.W.PACE if n != "2022"])
single = [k for k in P if free[k][0] and few[k]]
rec = {}
for k in P:
    rec.setdefault(k[:2], []).append(k)
other = [(P[a]["time"][0][0], P[b]["time"][1][0]) for v in rec.values() for a in v for b in v if a != b and T.turn(free[a][1], free[b][1]) > T.ALONE]
panels = (("One whale: first and last third of its track", [(P[k]["time"][0][0], P[k]["time"][1][0]) for k in single], "First third, ms", "Last third, ms"),
          ("One whale: its quietest and its loudest third", [(P[k]["loudness"][0][0], P[k]["loudness"][1][0]) for k in single], "Quietest third, ms", "Loudest third, ms"),
          ("Two whales heard in one recording", other, "One whale, ms", "The other whale, ms"))
fig, axes = plt.subplots(1, 3, figsize=(13, 5.0), sharex=True, sharey=True)
for ax, (title, pairs, x, y) in zip(axes, panels):
    v = np.array([(T.best(a)[0], T.best(b)[0], T.kind(a, b)) for a, b in pairs if T.kind(a, b) is not None])
    ax.plot([4.2, 9], [4.2, 9], color=GRID, lw=1.5, zorder=0)
    rest = v[:, 2] != -1
    ax.scatter(*v[rest, :2].T, s=30, color=ONE, edgecolor="white", lw=.6)
    ax.scatter(*v[~rest, :2].T, s=40, marker="D", color=TWO, edgecolor="white", lw=.6)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=26)
    ax.text(0, 1.03, f"{(v[:, 2] == 1).sum()} read as one whale, {(v[:, 2] == 0).sum()} as neither, {(v[:, 2] == -1).sum()} as two", transform=ax.transAxes, color=SOFT, fontsize=10.5)
    ax.set(xlabel=x, ylabel=y, xlim=(4.2, 9), ylim=(4.2, 9), aspect="equal")
    ax.grid(color=GRID, lw=.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
h = [plt.Line2D([], [], ls="", marker=m, color=c, markersize=7, label=n) for m, c, n in (("o", ONE, "Read as one whale or neither"), ("D", TWO, "Read as two whales"))]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, .06, 1, 1))
fig.savefig(sys.argv[1], dpi=150)
