"""Readings without a vote, named in way-plan.md.   python3 way_after.py NAME [...]"""
import sys

import numpy as np

import way as Y
import who as W
from way import F


def line(lab, T, week):
    own, other = np.isfinite(T[:, 1]), np.isfinite(T[:, 2])
    out = f"  {lab:44s}"
    for m, c in ((own, 1), (other, 2)):
        out += f" {W.text(*Y.alike(T[m, 0], T[m, c], week[m])[:2])} n={m.sum():<4d}" if m.sum() >= 20 else f" {'too few':>26s} n={m.sum():<4d}"
    m = own & other
    if m.sum() >= 30:
        v, q, _, k = W.fit(T[m, 0], T[m, 1:], week[m])
        out += f" both: {W.text(v[0], q[:, 0])}, {W.text(v[1], q[:, 1])} n={m.sum()}"
    print(out)


def together(lab, D, R, keep):
    y, p, week = [], [], []
    for d, (i, j, dt, one, kind) in zip(D, R):
        gap = abs(F.turn(d["bearing"][i] - d["bearing"][j]))
        m = one & (gap >= F.APART) & keep(kind) & np.isfinite(d["way"][i]) & np.isfinite(d["way"][j])
        y.append(d["way"][i[m]]), p.append((np.cos(np.radians(gap)) * d["way"][j])[m]), week.append(d["week"][i[m]])
    y, p, week = map(np.concatenate, (y, p, week))
    v, q, k = Y.alike(y, p, week)
    print(f"  {lab:44s} {W.text(v, q)} {len(y)} pairs, {k} weeks")


def main(names):
    D = [Y.load(n) for n in names]
    R = [W.relate(d) for d in D]
    S = Y.strict(D, R)
    print(" and ".join(names) + "\n  likeness of the course with its own earlier one, with another whale's, then the share of the drift that each foretells")
    T, week = Y.rows(D, S)
    line("as planned", T, week)
    if len(names) > 1:
        for n in names:
            m = np.char.startswith(week, n + " ")
            line("  " + n + " alone", T[m], week[m])
    line("two whales from 0.3 ms", *Y.rows(D, R))
    line("two whales from 1 ms", *Y.rows(D, Y.strict(D, R, 1.0)))
    for a in (12, 25):
        line(f"another whale {a} degrees away or more", *Y.rows(D, Y.strict(D, R, apart=a)))
    for lo, hi in ((.05, .4), (.2, .8), (.8, 1.5), (1.5, 3), (3, 6), (6, 12), (20, 28)):
        line(f"{lo} to {hi} hours earlier", *Y.rows(D, S, (lo, hi)))
    print("  two whales of one recording, 12 degrees apart or more, whole tracks")
    together("all with a clear spacing", D, R, lambda k: k > -2)
    together("surely two by the spacing", D, S, lambda k: k == -1)


if __name__ == "__main__":
    main(sys.argv[1:])
