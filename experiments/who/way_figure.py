"""python3 way_figure.py way.png"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import way as Y
import who as W

ink, soft, own, other = "#1f2328", "#59636e", "#257de0", "#f5702a"
INSIDE = ["georges2022", "georges2023", "georges2024", "jordan2023", "wilkinson2024", "basin2023"]
fig, ax = plt.subplots(figsize=(8, 3.5), dpi=200)
ax.axvline(0, color="#c5cbd1", lw=1, zorder=1)
for head, names, top in (("Inside the Gulf, main test", INSIDE, 5.6), ("At the entrance, second test", ["2023", "2024"], 2.6)):
    D = [Y.load(n) for n in names]
    T, week = Y.rows(D, Y.strict(D, [W.relate(d) for d in D]))
    ax.text(-.95, top, head, color=ink, fontsize=11, fontweight="bold", va="center")
    for n, (lab, col) in enumerate((("Its own earlier course", own), ("The earlier course of another whale", other)), 1):
        m = np.isfinite(T[:, n])
        v, q, _ = Y.alike(T[m, 0], T[m, n], week[m])
        y = top - .8 * n
        ax.text(-.95, y, lab, color=ink, fontsize=10, va="center")
        ax.hlines(y, *q, color=col, lw=2.5, zorder=2)
        ax.plot(v, y, "o", ms=10, mfc=col, mec="white", mew=1.5, zorder=3)
        ax.text(q[1] + .03, y, f"{v:+.2f}", va="center", color=ink, fontsize=10)
ax.set(xlim=(-.97, 1.05), ylim=(.4, 6.1), yticks=[])
ax.set_xticks([0, .5, 1], ["0\nno relation", "0.5", "1\nalways the way foretold"], color=soft, fontsize=9)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[1])
