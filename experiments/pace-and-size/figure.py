"""python3 figure.py SEEN.csv INSIDE.csv pace.png        pace against the spacing of the pulses at three places, one point for each visit"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import count as C

PLACES = {
    "Blake Escarpment, 868 m deep": ("BLE2018-384", "BLE2019-705"),
    "Entrance of the Gulf of Maine, 240 m": ("2022", "2023", "2024"),
    "Jordan Basin, 224 m": ("AEON4-504", "AEON4JOB-929"),
}
data = C.load(sys.argv[1], True) | C.load(sys.argv[2], True)
f, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True, sharex=True)
for ax, (name, recorders) in zip(axes, PLACES.items()):
    v = np.concatenate([C.visits(data[r]) for r in recorders])
    ax.axhspan(0.3, 0.6, color="#f3d9c4", lw=0)
    ax.axhspan(0.8, 1.7, color="#cfe0ee", lw=0)
    ax.axvline(C.LARGE, color="0.4", lw=0.8, ls="--")
    ax.plot(v[:, 2], v[:, 1], "o", ms=4, alpha=0.45, mec="none", color="#1b1b3a")
    large = v[v[:, 2] >= C.LARGE]
    ax.set_title(f"{name}\n{len(v)} visits, {len(large)} of large whales", fontsize=10)
    ax.set_xlabel("time between the pulses of a click, ms\n(5 ms: a whale of 12 m, 7 ms: 14.5 m)", fontsize=9)
    ax.set_xlim(1.9, 9)
    ax.set_ylim(1.7, 0.3)
axes[0].set_ylabel("time from click to click, s")
for ax in axes:
    ax.text(8.9, 0.34, "“social group”", ha="right", va="top", fontsize=9, color="#8a4b1f")
    ax.text(8.9, 0.7, "“midsize”", ha="right", va="center", fontsize=9, color="0.35")
    ax.text(8.9, 1.64, "“adult male”", ha="right", va="bottom", fontsize=9, color="#1f4e79")
plt.tight_layout()
plt.savefig(sys.argv[3], dpi=110)
