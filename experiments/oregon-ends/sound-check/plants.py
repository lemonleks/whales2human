"""Known ends: clicks of two real whales of the spent day 2024-08-02 are copied, on both hydrophones, to other delays and moments of 40 minutes of
that day. A third of the copies stops at a known moment, a third runs through, a third stops while another copy 0.03 to 0.05 ms away goes on.

    python3 plants.py SOUND CLICKS [WORLDS]     CLICKS: the click table of scan.py, only for the loudness of the copies. Prints plants.txt, writes plants.csv"""
import csv, os, sys
from multiprocessing import Pool

import numpy as np

import gcc, ridge

HERE, FS, WINDOW = os.path.dirname(os.path.abspath(__file__)), gcc.FS, "2024-08-02T1235_2024-08-02T1310"
DONOR = dict(A=(8 * 60, 32 * 60, 0.765), B=(0, 21 * 60, -0.25))      # s from the beginning of the window, delay on the scale of the tables
SPAN, PRE, POST = 1050.0, 400, 700                                   # s of a copy's window; samples of a click before and after
LEVEL = -0.354                                                       # ms, from the scale of the tables to that of the pings
FREE = [(-1.1, -0.85), (-0.65, -0.5), (-0.1, 0.0), (1.1, 1.6)]     # ms, no real whale there, also when a copy drifts
LOUD = 15.0, 21.5                                                    # dB, the floor of the tracker and its middle track


def base(folder):
    S = gcc.sound(folder, WINDOW)
    A, C = gcc.picture(S)
    return S, A, C, C[0, 0]


def cut(S, A, C, a0, level0, clicks, which):
    lo, hi, d = DONOR[which]
    R = ridge.follow(A, a0 + lo, d + level0, a0 + hi)
    g = R[:, 1] > 0
    at = lambda t: np.interp(t, R[g, 0] + 15, R[g, 4])
    B = A[(A[:, 0] >= a0 + lo) & (A[:, 0] < a0 + hi) & (A[:, 2] >= 0.6)]
    B = B[abs(B[:, 1] - at(B[:, 0])) < ridge.WIDE]
    out, loud = [], []
    for t, z, *_ in B:
        q = np.searchsorted(C[:, 0], t, "right") - 1
        a, x, y = S[q]
        i, v = int((t - a) * FS), z + C[q, 3] + C[q, 2] * (t - a)
        k = i + int(np.floor(v / 1000 * FS))
        if min(i, k) < PRE + 1 or max(i, k) + POST > len(x):
            continue
        tap = np.r_[np.linspace(0, 1, 100), np.ones(PRE + POST - 250), np.linspace(1, 0, 150)].astype("f4")
        out.append((t - a0 - lo, v / 1000 * FS - np.floor(v / 1000 * FS), x[i - PRE : i + POST] * tap, y[k - PRE : k + POST] * tap, z - np.median(R[g, 4])))
        near = abs(clicks[0] - t) < 0.006
        if near.any():
            loud.append(clicks[1][near].max())
    return out, float(np.median(loud))


def put(X, C, a0, donor, begin, end, d, gain, tilt):
    """adds the clicks of a donor from begin to end. Returns their times and delays"""
    P = []
    for t, part, u, v, drift in donor:
        t += begin
        if not begin <= t < end:
            continue
        q = np.searchsorted(C[:, 0], a0 + t, "right") - 1
        a, x, y = X[q]
        s = a0 + t - a
        i, z = int(s * FS), d + drift + tilt * (t - begin)
        k = i + (z + C[q, 3] + C[q, 2] * s) / 1000 * FS
        n = int(np.floor(k))
        if min(i, n) < PRE + 1 or max(i, n) + POST > len(x):
            continue
        x[i - PRE : i + POST] += u * gain
        m = len(v)
        y[n - PRE : n + POST] += gain * np.fft.irfft(np.fft.rfft(v) * np.exp(-2j * np.pi * np.fft.rfftfreq(m) * (k - n - part)), m).astype("f4")
        P.append((t, z))
    return np.array(P)


def shares(R, E):
    """share of bins with the whale from 180 to 30 s before a moment and from 150 to 330 s after it"""
    m = R[:, 0] + ridge.BIN / 2
    f = lambda a, b: R[(m >= E + a) & (m < E + b), 1].mean()
    return f(-180, -30), f(150, 330)


def world(seed):
    rng = np.random.default_rng(seed)
    X, plan, n = [(a, x.copy(), y.copy()) for a, x, y in S], [], seed
    for lo, hi in FREE:                                                # two copies one after the other at each of four free places
        for begin in (rng.uniform(0, 90), 1200 + rng.uniform(0, 90)):
            kind, n = ("stops", "runs", "neighbor")[n % 3], n + 1
            who, other = rng.permutation(["A", "B"])
            d, tilt = rng.uniform(lo, hi) + LEVEL, rng.uniform(-5e-5, 5e-5)
            db, db2 = rng.choice(LOUD, 2)
            E = begin + rng.uniform(480, SPAN - 330)
            P = put(X, C, a0, DON[who][0], begin, E if kind != "runs" else begin + SPAN, d, 10 ** ((db - DON[who][1]) / 20), tilt)
            if kind == "neighbor":
                put(X, C, a0, DON[other][0], begin, begin + SPAN, d + rng.choice([-1, 1]) * rng.uniform(0.03, 0.05), 10 ** ((db2 - DON[other][1]) / 20), tilt)
            t0 = E - rng.uniform(210, 440)                             # the window of an end begins 180 s before it or up to a file earlier
            near = abs(P[:, 0] - t0 - 15) < 40
            plan.append((kind, who, db, begin, E if kind != "runs" else P[P[:, 0] < E][-1, 0], t0, np.median(P[near, 1]) if near.any() else d))
            if kind != "runs":
                plan[-1] = (*plan[-1][:4], P[-1, 0], *plan[-1][5:])
    A = gcc.picture(X)[0]
    out = []
    for kind, who, db, begin, E, t0, d in plan:
        R = ridge.follow(A, a0 + t0, d, a0 + begin + SPAN)
        out.append((seed, kind, who, db, round(E), round(d - LEVEL, 3), round(ridge.stop(R) - a0 - E, 1), *(round(v, 2) for v in shares(R, a0 + E)), "".join("#" if v else "." for v in R[:, 1])))
    return out


if __name__ == "__main__":
    S = gcc.sound(sys.argv[1], WINDOW)
    A, C = gcc.picture(S)
    a0 = C[0, 0]
    T = [np.load(f"{sys.argv[2]}/{s}.npz") for s in gcc.slots(WINDOW)]
    clicks = np.concatenate([a + z["t"] for a, z in zip(C[:, 0], T)]), np.concatenate([z["level"] for z in T])
    DON = {k: cut(S, A, C, a0, LEVEL, clicks, k) for k in DONOR}
    print({k: (len(v[0]), "clicks", round(v[1], 1), "dB") for k, v in DON.items()}, flush=True)
    with Pool(3) as p:
        R = [r for o in p.imap(world, range(int(sys.argv[3]) if len(sys.argv) > 3 else 8), chunksize=1) for r in o]
    with open(HERE + "/plants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["world", "kind", "donor", "loudness", "end", "delay", "stop_minus_end", "before", "after", "bins"])
        w.writerows(R)
    for db in LOUD:
        for kind in ("stops", "runs", "neighbor"):
            K = [r for r in R if r[1] == kind and r[3] == db]
            e = np.array([r[6] for r in K])
            b, a = np.array([r[7:9] for r in K]).T
            print(f"{db} dB, {kind}: {len(K)} copies. Stop within 150 s of the end {np.sum(abs(e) <= 150)}, earlier {np.sum(e < -150)}, later {np.sum((e > 150) & (e < 9e9))}, goes on {np.isinf(e).sum()}, never heard {np.isnan(e).sum()}. "
                  f"Classes: real {np.sum((b >= 0.39) & (a <= 0.17))}, goes on {np.sum((b >= 0.39) & (a >= 0.49))}, late {np.sum(b <= 0.21)}, cannot tell {np.sum((b >= 0.39) & (a > 0.17) & (a < 0.49))}")
