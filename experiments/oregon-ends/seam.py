"""python3 seam.py FOLDER DATE [DATE ...]: do clicks at the delay of a track go on after its end? share of 10 s bins around the end, for ends at a seam and others"""

import sys
from multiprocessing import Pool

import numpy as np

import track

FOLDER = ""


def f(d):
    S = track.slots(FOLDER, d)
    U, F, _ = track.usable(S)
    K = track.day(FOLDER, d, S)[0]
    t = np.concatenate([z["t"] + a for (a, _, z) in U])
    g = np.concatenate([np.where(z["got"][:, 1] >= track.pair.MATCH, z["got"][:, 0] - np.polyval(q, z["t"]), np.nan) for (a, _, z), q in zip(U, F)])
    l = np.concatenate([z["level"] for *_, z in U])
    B = np.array([y for _, y, _ in S])
    out = []
    for k in K:
        left = B[np.searchsorted(B, k[1] - 0.01)] - k[1]
        m = abs(g - k[6]) < 0.03
        c = lambda a, b: ((t >= k[1] + a) & (t < k[1] + b) & m).sum()
        i = np.searchsorted([y for _, y, _ in U], k[1] - 0.01)
        j = i + 1
        df = np.polyval(F[j], 0) - np.polyval(F[i], U[j][0] - U[i][0]) if j < len(U) else 0
        out.append(
            (
                left,
                c(-120, -60),
                c(-60, 0),
                c(1, 60),
                c(60, 120),
                c(120, 180),
                k[6],
                df,
                l[(t >= k[1] - 60) & (t < k[1] + 0.01) & m].mean(),
                len(k[4]) / (k[1] - k[0]) * 60,
                k[1],
            )
        )
    return d, out


if __name__ == "__main__":
    FOLDER = sys.argv[1]
    with Pool(3) as p:
        R = p.map(f, sys.argv[2:], chunksize=1)
    A = np.array([o for _, r in R for o in r])
    for n, m in (
        ("last 20 s", A[:, 0] < 20),
        ("60-80 s before", (A[:, 0] > 60) & (A[:, 0] < 80)),
        ("other", (A[:, 0] >= 20) & ~((A[:, 0] > 60) & (A[:, 0] < 80))),
    ):
        print(
            n,
            m.sum(),
            "clicks per min at the delay -120,-60,0,60,120,180:",
            np.median(A[m][:, 1:6], 0),
            "mean",
            A[m][:, 1:6].mean(0).round(1),
            "level",
            np.median(A[m, 8]).round(1),
        )
    q = A[:, 3] / np.maximum(A[:, 2], 1)
    left = A[:, 0]
    for n, m in (("last 20 s", left < 20), ("60-80", (left > 60) & (left < 80)), ("other", (left >= 20) & ~((left > 60) & (left < 80)))):
        print(n, m.sum(), "go on >= .3/.5/.7:", [(int((q[m] >= x).sum())) for x in (0.3, 0.5, 0.7)])
    k = q < 0.5
    print("after the rule", k.sum(), "last 20 s", (left[k] < 20).sum(), "60-80", ((left[k] > 60) & (left[k] < 80)).sum())
