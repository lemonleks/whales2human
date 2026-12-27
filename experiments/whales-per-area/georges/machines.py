"""Whale or machine? Every followed whale, how even its clicks come and how far its bearing moves: python3 machines.py WORK OUT.csv FOUND. No vote

A sounder or a pinger clicks like a clock from one direction, a whale does not. uneven: by how much an interval differs from the one before, in the middle, in %. moved: degrees between the first
and the last direction"""

import csv
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    work, out, found = (pathlib.Path(x).resolve() for x in sys.argv[1:4])
    sys.path.insert(0, str(work / "whale-distances"))
    from places import listen, tables

    rows = []
    for p in sorted(found.glob("*/*Z.npz")):
        recorder, stamp = p.parent.name, p.name.split(".")[1]
        with np.load(p) as z:
            d, noise = z["d"], z["noise"]
            for i, (_, g, t) in enumerate(tables.alone(listen.whales(d, listen.array(recorder, stamp), len(noise)))):
                gap = np.diff(t)
                pair = (gap[1:] < 1.5 * np.median(gap)) & (gap[:-1] < 1.5 * np.median(gap))
                uneven = 100 * np.median(abs(np.log(gap[1:] / gap[:-1]))[pair]) if pair.sum() >= 10 else np.nan
                own = d[np.searchsorted(d[:, 0], t.astype("f4")).clip(0, len(d) - 1)]
                moved = np.degrees(np.arccos(np.clip(g[0] @ g[-1] / np.linalg.norm(g[0]) / np.linalg.norm(g[-1]), -1, 1)))
                rows.append((recorder, stamp, i, len(t), f"{np.median(gap):.3f}", f"{uneven:.2f}", f"{moved:.1f}", f"{np.median(own[:, 8]):.2f}", f"{tables.pulses(z, t):.2f}"))
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder,recording,whale,clicks,interval,uneven,moved,khz,pulses".split(","))
        w.writerows(rows)
    u = np.array([float(r[5]) for r in rows])
    print(len(rows), "whales; uneven, % (0, 5, 25, 50, 75, 95, 100 of 100):", *np.nanpercentile(u, [0, 5, 25, 50, 75, 95, 100]).round(1)) if len(rows) else print("no whales")
