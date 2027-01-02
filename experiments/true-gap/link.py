"""Which whale of the table of T-2331 is which track of T-2986? By direction alone, on the days on which both landers listened. See plan.md.

    python3 link.py CLICKS link.csv

AMAR384 never turned in its own frame for either author, so one fixed rotation takes the click directions of T-2986 (along the three arms) to the bearings of T-2331. It is fitted on
recordings in which both tables have one whale. No speed, depth or pace is read."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent


def turn(x):
    return (x + 180) % 360 - 180


def bearing(par, d):
    q = d @ Rotation.from_rotvec(par).as_matrix().T
    return np.degrees(np.arctan2(q[:, 1], q[:, 0]))


if __name__ == "__main__":
    pub = {}
    for r in csv.DictReader(gzip.open(HERE.parent / "forecast/2018-2019.csv.gz", "rt")):
        if r["recording"].startswith("AMAR384."):
            pub[r["recording"][8:], int(r["whale"]), int(r["minute"])] = float(r["bearing"])
    recs = {k[0] for k in pub}
    x = pq.read_table(Path(sys.argv[1]) / "BLE2018-384.parquet", columns=["recording", "second", "whale", "x", "y", "up"], filters=[("whale", ">=", 0), ("recording", "in", recs)])
    rec, sec, whale, *way = (x[c].to_numpy(zero_copy_only=False) for c in ("recording", "second", "whale", "x", "y", "up"))
    way, key = np.stack(way, 1).astype(float), {}
    for n, k in enumerate(zip(rec, whale, (sec // 60).astype(int))):
        key.setdefault((str(k[0]), int(k[1]), int(k[2])), []).append(n)
    mid = {k: np.median(way[v], 0) for k, v in key.items() if len(v) >= 12}
    here, there = {}, {}
    for (r, w, m) in pub:
        here.setdefault(r, set()).add(w)
    for (r, w, m) in mid:
        there.setdefault(r, set()).add(w)
    rows = [(r, w, v, pub[r, w, m], mid[r, v, m]) for (r, w, m) in pub for v in there.get(r, ()) if (r, v, m) in mid]
    b, d = np.array([q[3] for q in rows]), np.array([q[4] for q in rows])
    solo = np.array([len(here[q[0]]) == 1 and len(there[q[0]]) == 1 for q in rows])
    miss = lambda p: 2 * np.sin(np.radians(turn(bearing(p, d[solo]) - b[solo])) / 2)
    g = np.random.default_rng(0)
    par = min((least_squares(miss, g.normal(size=3) * 1.5, loss="soft_l1", f_scale=.05) for _ in range(60)), key=lambda q: q.cost).x
    e = turn(bearing(par, d) - b)
    print(f"rotation {np.round(par, 3).tolist()}, half of {solo.sum()} whale-minutes within {np.median(abs(e[solo])):.2f} degrees")
    off = {}
    for (r, w, v, *_), q in zip(rows, e):
        off.setdefault((r, w), {}).setdefault(v, []).append(q)
    found = []
    for (r, w), c in off.items():
        s = sorted((abs(np.median(q)), v) for v, q in c.items())
        if s[0][0] < 3 and (len(s) == 1 or s[1][0] - s[0][0] >= 4):
            found.append((s[0][0], r, w, s[0][1]))
    used, out = set(), []
    for a, r, w, v in sorted(found):
        if (r, v) not in used:
            used.add((r, v)), out.append((r, w, v))
    late = sorted(q for q in out if q[0] >= "20191028")
    print(f"{len(off)} whales of T-2331 on AMAR384 in all, {len(out)} linked. From 28 October 2019: {len({k for k in off if k[0] >= '20191028'})} and {len(late)}")
    with open(sys.argv[2], "w") as f:
        f.write("recording,whale_2331,whale_2986\n" + "".join(f"{r},{w},{v}\n" for r, w, v in late))
