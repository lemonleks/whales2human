"""A second count with other code: directions, listeners, steps, change. Shares nothing with gulf.py or slow.py but the clicks and committed tables.

    python3 check.py WORK"""
import csv
import datetime as dt
import gzip
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parent.parent / "near-quiet"
gap = lambda a, b: abs((a - b + 180) % 360 - 180)
A = json.load(open(N / "arrays.json"))
rows = defaultdict(list)
for r in csv.DictReader(open(N / "rows.csv")):
    rows[r["recorder"], r["recording"]].append((float(r["begin"]), float(r["bearing"]), float(r["scatter"])))
beat = defaultdict(list)
for r in csv.DictReader(gzip.open(N / "beats.csv.gz", "rt")):
    beat[r["recorder"], r["recording"]].append((float(r["bearing"]), (float(r["in_chain"]) - float(r["in_chain_moved"])) / float(r["clicks"])))

cases = []
for f in sorted(Path(sys.argv[1]).glob("*/*.npz")):
    key = f.parent.name, f.stem
    z = np.load(f)
    T, up, length = np.array(A[key[0]]["T"]), np.array(A[key[0]]["up"]), len(z["noise"])
    side = np.cross(up, [1, 0, 0] if abs(up[0]) < 0.9 else [0, 1, 0])
    side /= math.sqrt(side @ side)
    front = np.cross(up, side)
    heard = []
    for q in z["d"].astype(float):
        v = T @ q[2:5]
        n = math.sqrt(v @ v)
        if abs(n - 1) < 0.12 and q[1] > 11.8 and q[7] > 0.4:
            a = math.degrees(math.atan2(v @ front, v @ side))
            if all(gap(a, b) > 15 for _, b, _ in rows[key]):
                heard.append((q[0], a))
    free, listeners = set(range(-180, 180)), []
    count = {g: sum(gap(a, g) < 6 for _, a in heard) for g in free}
    while True:
        g = max(sorted(free), key=lambda g: count[g], default=None)
        if g is None or count[g] < 30:
            break
        t = sorted(t for t, a in heard if gap(a, g) < 6)
        if sum(0.25 < y - x < 1.6 for x, y in zip(t, t[1:])) >= 20:
            listeners.append((g, t))
        free -= {h for h in free if gap(h, g) < 13}
    last = -999
    for begin, _, scatter in sorted(rows[key]):
        if begin - last > 90 and 60 <= begin <= length - 60:
            i = round(begin / 5)
            for g, t in listeners:
                step = [0] * (length // 5 + 2)
                for x in t:
                    step[int(x // 5)] += 1
                on = [s >= 2 for s in step]
                b = min(((gap(g, h), q) for h, q in beat[key]), default=(99, 0))
                day = dt.date(int(f.stem[-16:-12]), int(f.stem[-12:-10]), int(f.stem[-10:-8]))
                cases.append(((day - dt.date(1970, 1, 1)).days // 7, (sum(on[i:i + 12]) - sum(on[i - 12:i])) / 12, scatter < 0.06, b[0] < 6 and b[1] >= 0.10))
        last = begin
random.seed(5)
for name, C in (("all", cases), ("steady row", [c for c in cases if c[2]]), ("listener with a beat", [c for c in cases if c[3]])):
    w = defaultdict(list)
    for c in C:
        w[c[0]].append(c[1])
    v = [(sum(x), len(x)) for x in w.values()]
    b = sorted((lambda k: sum(x for x, _ in k) / sum(n for _, n in k))(random.choices(v, k=len(v))) for _ in range(4000))
    print(f"{name:22s} {sum(c[1] for c in C) / len(C):+.4f} [{b[100]:+.3f}, {b[3899]:+.3f}]  {len(C)} listeners, {len(w)} weeks")
