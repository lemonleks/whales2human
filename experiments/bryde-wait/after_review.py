"""After the review (24 December 2026). The reviewer showed that neither a wait of 10 to 60 s nor lost calls alone give the real gap lengths,
and that half of each does. Two questions left: which shares fit, and would a LONGER wait alone fit too?
Chosen after the score. It does not change the verdict.

usage: python3 -I after_review.py CALLS_CSV > after-review.txt     (numpy; after.py and bryde.py in the same folder)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import after as A, bryde as b

SETS = 100
Q = A.QUIET                  # share of the calls due that are missing, 5 s steps from arrival, as in after.py


def duos(S, rng):
    """whales that called alone, two and two put at the same hours; every duo at its own time"""
    o, out = rng.permutation(len(S)), []
    for n in range(0, len(o) - 1, 2):
        (t1, x1, y1), (t2, x2, y2) = S[o[n]], S[o[n + 1]]
        m = round((t1[0] + t1[-1]) / 2 - (t2[0] + t2[-1]) / 2) + rng.integers(-900, 901)
        base = (n + 1) * 10 ** 6 - t1[0]
        out += [(t1 + base, x1, y1), (t2 + m + base, x2, y2)]
    return out


def plant(tr, rng, gone, wait):
    """A call due within 90 s after a neighbour's call arrived is held up with the chance Q. A share `gone` of those never comes and
    leaves the listener's rhythm as it was; the rest come `wait` seconds later (and are held up again if still in the quiet time)."""
    new = list(tr)
    for g in b.groups(tr):
        made, due = {i: [] for i in g}, {i: (tr[i][0][0], 0) for i in g}
        while due:
            i = min(due, key=lambda z: due[z][0])
            now, k = due[i]
            t, x, y = tr[i]
            px, py, free = np.interp(now, t, x), np.interp(now, t, y), 1.
            for j in g:
                for s, u, v in (made[j][-3:] if j != i else ()):
                    d = np.hypot(px - u, py - v)
                    lag = now - s - d / b.C
                    if 3 <= d < 45 and 0 <= lag < 90:
                        free *= 1 - Q[int(lag // 5)]
            lost = False
            if rng.random() > free:
                lost = rng.random() < gone
                if not lost:
                    due[i] = (now + rng.uniform(*wait), k)
                    continue
            if not lost:
                made[i].append((now, px, py))
            if k + 1 < len(t):
                due[i] = (now + t[k + 1] - t[k], k + 1)
            else:
                del due[i]
        for i in g:
            new[i] = tuple(np.array(z) for z in zip(*made[i]))
    return new


def shape(tr):
    g = A.gaps(A.with_links(tr))[:, 0]
    return np.array([np.mean(g < 1.05), np.mean((g >= 1.05) & (g < 1.6)), np.mean(g >= 1.6), np.median(g), b.ratio(b.rows(tr)),
                     b.ratio(b.rows(tr), 8, 9), b.ratio(b.rows(tr), 5, 6), b.ratio(b.rows(tr, win=(90, 150)))])


NAMES = ("under 1.05", "1.05 to 1.6", "1.6 or more", "middle gap", "10 to 30 s", "first 10 s", "neither has heard", "90 to 150 s")

if __name__ == "__main__":
    tr = b.load(sys.argv[1])
    met = {i for i, j in b.overlapping(tr)}
    lone = [tr[i] for i in range(len(tr)) if i not in met]
    s = shape(tr)
    print("shares of gaps by length in usual gaps, middle gap, and calls against calls due at four times")
    print("real neighbours: " + "; ".join(f"{n} {v:.2f}" for n, v in zip(NAMES, s)))
    print(f"made-up duos of {len(lone)} lone whales, {SETS} sets a row: mean (95% of sets), * = the real value lies outside")
    for wait in ((10, 60), (30, 120), (60, 180), (60, 300), (120, 300)):
        for gone in (0, .25, .5, .75, 1) if wait == (10, 60) else (0, .25, .5):
            rng = np.random.default_rng([20261224, wait[0], wait[1], int(gone * 100)])
            M = np.array([shape(plant(duos(lone, rng), rng, gone, wait)) for _ in range(SETS)])
            lo, hi = np.percentile(M, [2.5, 97.5], axis=0)
            print(f"never come {gone:.0%}, the rest {wait[0]} to {wait[1]} s later: " + "; ".join(
                f"{n} {m:.2f} ({a:.2f} to {z:.2f}){'' if a <= r <= z else ' *'}" for n, m, a, z, r in zip(NAMES, M.mean(0), lo, hi, s)), flush=True)
