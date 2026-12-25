"""How wrong are the logged positions? Ships that spoke each other were within hailing distance.

python3 -I blur.py DATA_FOLDER      Reads positions, dates and meetings, no whales.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402

base = sys.argv[1].rstrip("/") + "/"
D, _ = P.read(base)
at = {(int(s), int(d)): (a, o) for s, d, a, o in zip(D["ship"], D["day"], D["lat"], D["lon"])}
met = P.spoken(base, D["names"])


def gap(p, q):
    ew = abs((p[1] - q[1] + 180) % 360 - 180) * P.KM * np.cos(np.radians((p[0] + q[0]) / 2))
    return abs(p[0] - q[0]) * P.KM, ew


def moved(s, d):
    x = [np.hypot(*gap(at[s, d], at[s, d + k])) for k in (-1, 1) if (s, d + k) in at]
    return np.mean(x) if x else np.nan


g = np.array([(*gap(at[a, d], at[b, d]), max(moved(a, d), moved(b, d)))
              for a, b, d in sorted(met) if (a, d) in at and (b, d) in at])
print("ships that met, both latitudes written down that day:", len(g))
q = [25, 50, 75, 90]
for name, k in (("all", g[:, 2] > -1), ("both ships sailing under 120 km a day", g[:, 2] < 120)):
    print(f"{name}: {k.sum()}; km apart in the logs, quarter/half/three quarters/nine tenths:",
          "north-south", np.percentile(g[k, 0], q).round(), "east-west", np.percentile(g[k, 1], q).round())
    print("   share north-south under 50, 50-100, 100-200 km, given east-west under 150:",
          [round(float(((g[k, 0] >= a) & (g[k, 0] < b))[g[k, 1] < 150].mean()), 2) for a, b in ((0, 50), (50, 100), (100, 200))],
          "| east-west under 150:", round(float((g[k, 1] < 150).mean()), 2))
two = defaultdict(set)
for d in P.rows(base + P.SPOKEN):
    if d["VIDSpo"]:
        try:
            two[d["VoyageID"], d["VIDSpo"]].add(P.day(d))
        except ValueError:
            pass
off = Counter()
for (a, b), T in two.items():
    if a < b and (b, a) in two:
        for t in T:
            e = min((u - t for u in two[b, a]), key=abs)
            if abs(e) <= 5:
                off[abs(e)] += 1
print("meetings logged by both ships, days between the two dates:", dict(sorted(off.items())))
