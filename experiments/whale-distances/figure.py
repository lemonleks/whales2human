"""One whale swims away from a recorder: whale.png. python3 figure.py STACKED DISTANCE.csv distances.csv. STACKED: what stack.py kept of the recordings of that morning"""

import pathlib
import sys

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rays
import water
from stack import AFTER, BEFORE, STEEP

HERE, RECORDER, DAY, WHALE = pathlib.Path(__file__).resolve().parent, "AE22023-705", "20230923", 0
SEEN = (("T090128Z", 4), ("T092128Z", 1), ("T094128Z", 1), ("T100128Z", 1), ("T114128Z", 3))  # recording and minute

if __name__ == "__main__":
    level, table = (pd.read_csv(f, dtype={"recorder": str}) for f in sys.argv[2:4])
    pick = lambda t: t[(t.recorder == RECORDER) & t.recording.str.startswith(DAY) & (t.whale == WHALE)].set_index("recording")
    level, table = pick(level), pick(table)
    table = table[table.compass.between(195, 235)]  # at 10:21 only another whale is followed, on another side
    fig = plt.figure(figsize=(12, 9))
    grid = fig.add_gridspec(len(SEEN), 2, width_ratios=(2.7, 1), hspace=0.36, wspace=0.22)
    for i, (stamp, m) in enumerate(SEEN):
        ax, name = fig.add_subplot(grid[i, 0]), DAY + stamp
        with np.load(next((pathlib.Path(sys.argv[1]) / RECORDER).glob(f"*{name}.npz"))) as z:
            image, chance, n = z[f"whale.{WHALE}.{m}"].astype(float), z[f"chance.{WHALE}.{m}"].astype(float), int(z[f"whale.{WHALE}.{m}.clicks"])
        base = np.median(chance, 0)
        ax.imshow(
            np.clip((image - base) / (chance - base).std(), 0, 14).T,
            origin="lower",
            aspect="auto",
            extent=(-BEFORE, AFTER, STEEP[0] - 0.75, STEEP[-1] + 0.75),
            cmap="Greys",
        )
        r = level.loc[name]
        p = rays.paths(water.of(water.several(DAY[:6], RECORDER)[0], water.FLOOR[RECORDER]), r.depth, r.distance, most=8, steepest=58)
        ax.scatter([1000 * (q[0] - p[0][0]) for q in p], [q[1] for q in p], s=70, facecolors="none", edgecolors="#d1495b", linewidths=1.4)
        ax.set(xlim=(-15, 450), ylim=(-12, 58), yticks=(0, 20, 40))
        ax.set_title(f"{stamp[1:3]}:{int(stamp[3:5]) + m:02d}, {table.loc[name].distance / 1000:.1f} km, {n} clicks", loc="right", fontsize=10, pad=3)
        ax.tick_params(labelbottom=i == len(SEEN) - 1)
        if i == 2:
            ax.set_ylabel("degrees above the horizon")
    ax.set_xlabel("milliseconds after the first arrival of a click")
    ax = fig.add_subplot(grid[:, 1])
    t = np.array([int(s[9:11]) + int(s[11:13]) / 60 for s in table.index]) + (table["from"] + table["to"]).to_numpy() / 120
    ax.errorbar(table.distance / 1000, t, xerr=[(table.distance - table.low) / 1000, (table.high - table.distance) / 1000], fmt="o", color="#d1495b", capsize=3)
    ax.set(xlim=(0, 11), ylim=(12, 8.8), xlabel="km from the recorder, with limits", yticks=(9, 10, 11, 12), yticklabels=("9:00", "10:00", "11:00", "12:00"))
    ax.grid(alpha=0.3)
    fig.savefig(HERE / "whale.png", dpi=100, bbox_inches="tight")
