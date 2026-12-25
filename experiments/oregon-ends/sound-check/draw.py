"""Pictures of the windows for a reader who does not know the ends: every arrival at its delay, and on the left the numbers of the targets.

    python3 draw.py OUT          needs matplotlib"""
import csv, os, sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import table

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    HERE, T = os.path.dirname(os.path.abspath(__file__)), {}
    for r in csv.DictReader(open(HERE + "/targets.csv")):
        T.setdefault(r["window"], []).append(r)
    for w, L in T.items():
        A, end = table.read(w)
        a0 = A[:, 0].min() // 60 * 60
        end = (end - a0) / 60
        d = np.array([float(r["delay"]) for r in L])
        fig, ax = plt.subplots(figsize=(11, 11))
        ax.scatter((A[:, 0] - a0) / 60, A[:, 1], s=1.5, c="k", linewidths=0)
        last = -9
        for r in sorted(L, key=lambda r: float(r["delay"])):
            y, x = float(r["delay"]), (float(r["from"]) - a0) / 60
            last = max(y, last + 0.028)
            ax.annotate(r["target"], (x, y), (-0.8, last), fontsize=9, color="r", va="center", arrowprops=dict(arrowstyle="-", color="r", lw=0.5))
        ax.set(xlim=(-1, end), ylim=(d.min() - 0.15, max(d.max() + 0.15, d.min() + 1)), xlabel="minutes from the beginning of the window", ylabel="delay, ms", title=w)
        ax.set_xticks(np.arange(0, end + 0.1, 1))
        ax.grid(axis="x", lw=0.3)
        fig.tight_layout()
        fig.savefig(f"{out}/{w}.png", dpi=75)
        plt.close(fig)
