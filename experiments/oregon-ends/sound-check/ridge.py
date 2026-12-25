"""Follows one delay through a window of arrivals and says when the whale there falls silent. It gets a delay near the beginning of the window and
knows nothing of where a track ended.

    python3 ridge.py targets.csv judged.csv        reads arrivals-YYYY-MM.csv.gz and windows.csv
    python3 ridge.py targets.csv OUT 0                    the same without the comparison with the flanks"""
import csv, sys

import numpy as np

BIN, MATCH = 30.0, 0.6                                # s; least match of an arrival
WIDE, LOST, FLANK = 0.025, 0.05, (0.06, 0.14)         # ms: half width of the line, the same while the whale is not heard, place of the flanks
FEW, MORE, EVEN = 6, 3.0, 0.5                         # arrivals in a bin, times the quieter flank, share of intervals a whale can have
STEEP, QUIET = 0.0008, 5                              # ms/s; bins without the whale that make an end (150 s)


def pace(t):
    """middle interval of arrivals, and the share of intervals between 0.28 and 1.7 s, after arrivals within 0.2 s of another are made one"""
    if len(t) < 3:
        return 0.0, 0.0
    k = [t[0]]
    for v in t[1:]:
        if v - k[-1] > 0.2:
            k.append(v)
    g = np.diff(k)
    ok = (g > 0.28) & (g < 1.7)
    return (np.median(g[ok]) if ok.any() else 0.0), (ok.mean() if len(g) else 0.0)


def follow(A, t0, d0, end, more=MORE):
    """bins of 30 s from t0 on: begin, is the whale there, arrivals, arrivals beside it, delay, pace, energy"""
    A = A[A[:, 2] >= MATCH]
    A = A[np.argsort(A[:, 0])]
    out, path, c, slope = [], [], d0, 0.0
    for a in np.arange(t0, end - BIN + 1e-6, BIN):
        B = A[(A[:, 0] >= a) & (A[:, 0] < a + BIN)]
        x = c + slope * BIN
        w = WIDE if not out or out[-1][1] else LOST
        e = abs(B[:, 1] - x)
        k = B[e < w]
        if w > WIDE and len(k) >= FEW:                                   # heard again: narrow to the thickest place
            m = max(k[:, 1], key=lambda v: (abs(k[:, 1] - v) < WIDE).sum())
            k = k[abs(k[:, 1] - m) < WIDE]
        z = np.median(k[:, 1]) if len(k) else x
        beside = min(((B[:, 1] - z > s * FLANK[0] if s > 0 else B[:, 1] - z < -FLANK[0]) & (abs(B[:, 1] - z) < FLANK[1])).sum() for s in (-1, 1)) * 2 * WIDE / (FLANK[1] - FLANK[0])
        p, share = pace(k[:, 0])
        there = len(k) >= FEW and len(k) >= more * beside and share >= EVEN
        if there:
            path.append((a + BIN / 2, z))
            P = np.array([q for q in path if q[0] > a - 150])
            slope = np.clip(np.polyfit(P[:, 0], P[:, 1], 1)[0], -STEEP, STEEP) if len(P) >= 3 else 0.0
            c = np.polyval(np.polyfit(P[:, 0], P[:, 1], 1), a + BIN / 2) if len(P) >= 3 else z
        else:
            c = x
        out.append((a, there, len(k), beside, z if there else np.nan, p, np.median(k[:, 3]) if len(k) else np.nan))
    return np.array(out, float)


def stop(R):
    """the end of the last bin with the whale before 150 s without it. inf: goes on; nan: never heard"""
    on = R[:, 1] > 0
    if not on.any():
        return np.nan
    first = np.flatnonzero(on)[0]
    for i in range(first, len(on)):
        if on[i] and i + QUIET < len(on) and not on[i + 1 : i + 1 + QUIET].any():
            return R[i, 0] + BIN
    return np.inf


if __name__ == "__main__":
    import table

    T, out = sys.argv[1:3]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["target", "window", "stop", "begin", "there", "arrivals", "beside", "delay", "pace", "energy"])
        for r in csv.DictReader(open(T)):
            A, end = table.read(r["window"])
            R = follow(A, float(r["from"]), float(r["delay"]), end, float(sys.argv[3]) if len(sys.argv) > 3 else MORE)
            j = lambda c, q: " ".join(format(v, q) for v in R[:, c])
            w.writerow([r["target"], r["window"], f"{stop(R):.0f}", f"{R[0, 0]:.0f}", j(1, ".0f"), j(2, ".0f"), j(3, ".1f"), j(4, ".3f"), j(5, ".2f"), j(6, ".1f")])
