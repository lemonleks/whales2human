"""Attempts to break the result, made after the score.   python3 way_break.py NAME [...]"""
import sys

import numpy as np

import way as Y
import who as W
from way import F

TIDES = 12.4206, 12.0, 12.6583, 23.9345, 25.8193                             # hours: the five largest of the Gulf of Maine


def still(d, seed=None):
    """Drifts less a steady current and five tides fitted to all whales of the recorder; with a seed every group of whales, parted from the next by three quiet hours, is moved to a random hour"""
    a, t = np.radians(d["bearing"]), d["t"]
    if seed is not None:
        o = np.argsort(t)
        group = np.zeros(len(t), int)
        group[o] = np.r_[0, np.cumsum(np.diff(t[o]) > 3)]
        t = t + np.random.default_rng(seed).uniform(0, 1000, group.max() + 1)[group]
    side = np.array([np.cos(a), np.sin(a)])
    X = np.concatenate([side] + [side * f(2 * np.pi * t / h) for h in TIDES for f in (np.cos, np.sin)]).T
    ok = np.isfinite(d["way"])
    return d["way"] - X @ np.linalg.lstsq(X[ok], d["way"][ok], rcond=None)[0]


def values(D, S, reps=4000):
    T, week = Y.rows(D, S)
    own, other = np.isfinite(T[:, 1]), np.isfinite(T[:, 2])
    m = own & other
    v, q, _, _ = W.fit(T[m, 0], T[m, 1:], week[m], reps)
    return Y.alike(T[own, 0], T[own, 1], week[own], reps), Y.alike(T[other, 0], T[other, 2], week[other], reps), (v, q), other.sum(), m.sum()


def line(lab, D, S):
    a, b, (v, q), n, k = values(D, S)
    print(f"  {lab:52s} own {W.text(*a[:2])}, another's {W.text(*b[:2])} n={n}; both {W.text(v[0], q[:, 0])}, {W.text(v[1], q[:, 1])} n={k}")


def main(names):
    D = [Y.load(n) for n in names]
    R = [W.relate(d) for d in D]
    S = Y.strict(D, R)
    print(" and ".join(names))
    line("as planned", D, S)
    a, b, (v, q), *_ = values(D, S, 40000)
    print(f"    40,000 draws: another's alone from {b[1][0]:+.4f}, beside its own from {q[0, 1]:+.4f}")
    way = [d["way"] for d in D]
    for d in D:
        d["way"] = still(d)
    line("less a steady current and five tides", D, S)
    TIDY = values(D, S, 2)
    out = []
    for s in range(200):
        for n, (d, w) in enumerate(zip(D, way)):
            d["way"] = w
            d["way"] = still(d, s)
        x = values(D, S, 2)
        out.append((x[1][0], x[2][0][1]))
    out, a, b = np.array(out), *(lambda x: (x[1][0], x[2][0][1]))(TIDY)
    print("    the same fit with groups of whales at random hours: another's {:+.2f}, beside its own {:+.2f}; lower than with the true hours in {:.0%} and {:.0%} of 200".format(*out.mean(0), (out[:, 0] <= a).mean(), (out[:, 1] <= b).mean()))
    for d, w in zip(D, way):
        d["way"] = w
    bearing = [d["bearing"] for d in D]
    for d in D:                                                               # if the recorder itself turned, all bearings would drift one way
        d["bearing"] = np.zeros(len(d["bearing"]))
    line("a recorder that turns: likeness without the angle", D, S)
    for d, x in zip(D, bearing):
        d["bearing"] = x
    print("  another whale by the angle between the two")
    for lo, hi in ((0, 12), (12, 45), (45, 90), (90, 181)):
        Q = [(i, j, dt, one, np.where((k == -1) & (g >= lo) & (g < hi), -1, 0)) for d, (i, j, dt, one, k) in zip(D, S) for g in [abs(F.turn(d["bearing"][i] - d["bearing"][j]))]]
        T, week = Y.rows(D, Q)
        v, q, n = Y.alike(T[:, 0], T[:, 2], week)
        print(f"    {lo} to {min(hi, 180)} degrees  {W.text(v, q)}  {len(T)} whales, {n} weeks")
    y, x, week, day = [], [], [], []                                          # a likely mistake: every pair with the same weight, and days
    for d, r in zip(D, S):
        i, j, kind = Y.pick(d, r, W.EARLIER)
        m = kind == -1
        y.append(d["way"][i[m]]), x.append((np.cos(np.radians(d["bearing"][i] - d["bearing"][j])) * d["way"][j])[m]), week.append(d["week"][i[m]])
        day.append(np.array([f"{w} {int(t // 24)}" for w, t in zip(d["week"][i[m]], d["t"][i[m]])]))
    y, x, week, day = map(np.concatenate, (y, x, week, day))
    v, q, _ = Y.alike(y, x, week)
    print(f"  every pair alike: another's {W.text(v, q)}  {len(y)} pairs")
    u, g = np.unique(day, return_inverse=True)
    one = np.bincount(g, y * x) / np.bincount(g, abs(y * x))
    wk = np.array([week[np.argmax(g == n)] for n in range(len(u))])
    h = np.unique(wk, return_inverse=True)[1]
    r = np.random.default_rng(0).integers(h.max() + 1, size=(4000, h.max() + 1))
    b = np.bincount(h, one)[r].sum(1) / np.bincount(h)[r].sum(1)
    print(f"  every day alike: another's {W.text(one.mean(), np.percentile(b, [2.5, 97.5]))}  above 0 on {(one > 0).sum()} of {len(u)} days")
    T, week = Y.rows(D, S)
    m = np.isfinite(T[:, 2])
    y, p, wk = T[m, 0], T[m, 2], week[m]
    drop = [(y * p)[wk != w].sum() / abs(y * p)[wk != w].sum() for w in np.unique(wk)]
    print(f"  without any one week: another's {min(drop):+.2f} to {max(drop):+.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
