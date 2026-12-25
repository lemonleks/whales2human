"""Are echoes left among the kept pairs? The repeat measure of rule 5 (twin) for every kept pair, and for the same pair with one track moved by
30, 45 or 60 s, which no echo survives. No ends are compared.

    python3 echo.py FOLDER DATE [DATE ...]"""
import sys
from multiprocessing import Pool

import numpy as np

import track


def one(a):
    folder, d = a
    K, out = track.day(folder, d)[0], []
    for i, p in enumerate(K):
        for q in K[:i]:
            lo, hi = max(p[0], q[0]), min(p[1], q[1])
            if hi - lo >= 300 and abs(p[2] - q[2]) >= 0.06:
                out.append([track.twin(p[4], q[4], lo, hi)] + [track.twin(p[4], q[4] + s, lo + s, hi) for s in (30, 45, 60)])
    return d, out


if __name__ == "__main__":
    with Pool(3) as p:
        R = p.map(one, [(sys.argv[1], d) for d in sys.argv[2:]], chunksize=1)
    A = np.array([o for _, r in R for o in r])
    print(len(A), "pairs. Share of clicks that repeat, 5 25 50 75 95 99%")
    for n, v in (("real", A[:, 0]), ("moved", A[:, 1:].ravel())):
        print(f"  {n:5s}", np.percentile(v, [5, 25, 50, 75, 95, 99]).round(3), " at or above 0.10 0.15 0.20:", *(f"{np.mean(v >= x):.1%}" for x in (.1, .15, .2)))
