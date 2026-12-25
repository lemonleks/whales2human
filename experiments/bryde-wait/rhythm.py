"""Lost calls among whales that share a rhythm. After the score, asked for by @DenisSergeevitch in review of #2751.
The page had said that lost calls alone leave too many long gaps "in every form". That was not tried for a fading loss with a shared
rhythm, and total loss with a shared rhythm has exceptions. Here both losses are planted with and without the rhythm (in_step of bryde.py),
on the real tracks moved in time and on pairs of lone whales. Gap measure and total loss from after.py. Nobody waits in these sets.

usage: python3 -I rhythm.py CALLS_CSV [SETS] > rhythm.txt     (numpy)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import after as A, bryde as b

tr = b.load(sys.argv[1])
R = int(sys.argv[2]) if len(sys.argv) > 2 else 200
rng = np.random.default_rng(2751)
met = {i for i, j in b.overlapping(tr)}
lone = [tr[i] for i in range(len(tr)) if i not in met]
Q = np.array(A.QUIET)


def duos():
    """as in after.py, 4b: whales that called alone, two and two put at the same hours"""
    o, out = rng.permutation(len(lone)), []
    for n in range(0, len(o) - 1, 2):
        (t1, x1, y1), (t2, x2, y2) = lone[o[n]], lone[o[n + 1]]
        m = round((t1[0] + t1[-1]) / 2 - (t2[0] + t2[-1]) / 2) + rng.integers(-900, 901)
        base = (n + 1) * 10 ** 6 - t1[0]
        out += [(t1 + base, x1, y1), (t2 + m + base, x2, y2)]
    return out


def fading(tr):
    """as `lost` in review_loss.py: each call is lost with the chance QUIET at its time since a neighbour's call arrived"""
    stay = [np.ones(len(t)) for t, _, _ in tr]
    for i, j in b.overlapping(tr):
        t, x, y = tr[i]
        u, p, q = tr[j]
        d = np.hypot(x[:, None] - p, y[:, None] - q)
        lag = t[:, None] - u - d / b.C
        k = np.clip(lag // 5, 0, len(Q) - 1).astype(int)
        stay[i] *= np.where((lag >= 0) & (lag < 90) & (d >= 3) & (d < 45), 1 - Q[k], 1).prod(1)
    out = []
    for (t, x, y), s in zip(tr, stay):
        k = rng.random(len(t)) < s
        k[[0, -1]] = True
        out.append((t[k], x[k], y[k]))
    return out


total = lambda tr: A.dead(tr, 90, 12, 60)[0]


def shape(tr):
    g = A.gaps(A.with_links(tr))[:, 0]
    r = b.rows(tr)
    return np.array([np.mean(g < 1.05), np.mean((g >= 1.05) & (g < 1.6)), np.mean(g >= 1.6), np.median(g), b.ratio(r), b.ratio(r, 8, 9), b.ratio(r, 5, 6), b.ratio(b.rows(tr, win=(90, 150)))])


NAMES = ("under 1.05", "1.05 to 1.6", "1.6 or more", "middle gap", "10 to 30 s", "first 10 s", "neither has heard", "90 to 150 s")
s = shape(tr)
print("real neighbours: " + "; ".join(f"{n} {v:.2f}" for n, v in zip(NAMES, s)))
print(f"{R} sets a row: mean (95% of sets), * = the real value lies outside")
for base, make in (("real tracks moved in time", lambda: b.moved(tr, rng)), ("two lone whales put together", duos)):
    for rhythm in (False, True):
        for name, lose in (("nothing lost", lambda z: z), ("total loss for 90 s", total), ("fading loss", fading)):
            M = np.array([shape(lose(b.in_step(make(), rng) if rhythm else make())) for _ in range(R)])
            lo, hi = np.nanpercentile(M, [2.5, 97.5], axis=0)
            few, pile = M[:, 2] <= s[2], M[:, 7] >= s[7]
            print(f"{base}, {'SHARED RHYTHM' if rhythm else 'own rhythm'}, {name}: "
                  + "; ".join(f"{n} {m:.2f} ({a:.2f} to {z:.2f}){'' if a <= v <= z else ' *'}" for n, m, a, z, v in zip(NAMES, np.nanmean(M, 0), lo, hi, s))
                  + f" | as few long gaps as real {few.sum()}, as many calls at 90 to 150 s {pile.sum()}, both {(few & pile).sum()}, both and a first 10 s as low as real {(few & pile & (M[:, 5] <= s[5])).sum()}", flush=True)
