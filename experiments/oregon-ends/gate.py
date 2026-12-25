"""How the planted hunts were followed. python3 gate.py PLANTS"""

import os, sys
import numpy as np

os.environ["ALL"] = "1"
np.set_printoptions(legacy="1.25")
import track
from multiprocessing import Pool

P = sys.argv[1]
K, why, e, n = track.day(P, "2024-08-02", pool=Pool(4))
print(why)
plan = np.load(P + "/plan.npy")
la, lb, da, db = np.load(P + "/donors.npy")
ok = []
for k, j, sa, oa, sb, ob in plan:
    r = []
    for name, s, o, l, d in (("A", sa, oa, la, da), ("B", sb, ob, lb, db)):
        t = s + l
        c = [q for q in K if abs(q[2] - d - o) < 0.07 and min(q[1], t) - max(q[0], s) >= l / 2]
        q = max(c, key=lambda q: min(q[1], t) - max(q[0], s)) if c else None
        r.append((abs(q[1] - t) <= 150 if q else False, q and round(q[1] - t), q and q[7], round(d + o, 2), q and round((q[1] - q[0]) / 60)))
    print(int(k), "joint" if j else "apart", r)
    ok.append((j, r[0][0], r[1][0], r[0][1], r[1][1], not r[0][2] and r[0][1] is not None, not r[1][2] and r[1][1] is not None))

ok = np.array(ok, float)
j = ok[:, 0] == 1
print("A followed", ok[:, 1].mean(), "B followed", ok[:, 2].mean(), "apart/joint B", ok[~j, 2].mean(), ok[j, 2].mean())
kept = (ok[:, 5] == 1) & (ok[:, 6] == 1)
print(
    "pairs with both kept: joint",
    (kept & j).sum(),
    "both ends right",
    (kept & j & (ok[:, 1] == 1) & (ok[:, 2] == 1)).sum(),
    "| apart",
    (kept & ~j).sum(),
    "right",
    (kept & ~j & (ok[:, 1] == 1) & (ok[:, 2] == 1)).sum(),
)
