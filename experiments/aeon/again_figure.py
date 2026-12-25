"""python3 again_figure.py again.png        numbers from inner.txt, again-test.txt and again-pace-test.txt"""
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SOFT, FIRST, NEW = "#1f2328", "#59636e", "#8c959f", "#257de0"
NUM = r"([+-]\d\.\d\d)\s+(?:95% \[|\()([+-]\d\.\d\d)(?:, | to )([+-]\d\.\d\d)"


def value(path, label):
    line = next(x for x in open(path) if x.strip().startswith(label))
    return [float(x) for x in re.search(NUM, line).groups()]


ROWS = (("Click pace", (("First try, 2022 to 2025", "inner.txt", "2. shared pace", FIRST), ("New recorders, 2021 to 2023", "again-pace-test.txt", "2. shared pace", NEW))),
        ("Course", (("First try, 2022 to 2025", "inner.txt", "1. shared course", FIRST), ("New recorders, 2021 to 2023", "again-test.txt", "COURSE OF WHALES", NEW))))
fig, ax = plt.subplots(figsize=(8, 3.3), dpi=200)
ax.axvline(0, color="#c5cbd1", lw=1, zorder=1)
y = 5.4
for head, rows in ROWS:
    ax.text(-.95, y, head, color=INK, fontsize=11, fontweight="bold", va="center")
    for lab, path, key, col in rows:
        y -= .8
        v, a, b = value(path, key)
        ax.text(-.95, y, lab, color=INK, fontsize=10, va="center")
        ax.hlines(y, a, b, color=col, lw=2.5, zorder=2)
        ax.plot(v, y, "o", ms=10, mfc=col, mec="white", mew=1.5, zorder=3)
        ax.text(b + .03, y, f"{v:+.2f}  {'held' if a > 0 else 'not confirmed'}", va="center", color=INK, fontsize=10)
    y -= 1.1
ax.set(xlim=(-.97, 1.05), ylim=(.6, 5.8), yticks=[])
ax.set_xticks([0, .5, 1], ["0\nno relation", "0.5", "1\nthe same"], color=SOFT, fontsize=9)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[1])
