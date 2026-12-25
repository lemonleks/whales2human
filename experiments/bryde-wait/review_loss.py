"""Review: a fairer version of the page's 'lost or late?' table. The page plants a wait with the time course seen in the data,
but plants lost calls only as total deafness for 60 or 90 s. Here calls are LOST with that same time course.
Uses the author's gap measure and made-up duos (after.py, bryde.py) so that the numbers can be laid beside the page.

usage: python3 -I review_loss.py CALLS_CSV > review_loss.txt     (numpy)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import after as A, bryde as b

tr = b.load(sys.argv[1])
rng = np.random.default_rng(77)
met = {i for i, j in b.overlapping(tr)}
lone = [tr[i] for i in range(len(tr)) if i not in met]
Q = np.array(A.QUIET)


def duos(S):
    o, out = rng.permutation(len(S)), []
    for n in range(0, len(o) - 1, 2):
        (t1, x1, y1), (t2, x2, y2) = S[o[n]], S[o[n + 1]]
        m = round((t1[0] + t1[-1]) / 2 - (t2[0] + t2[-1]) / 2) + rng.integers(-900, 901)
        base = (n + 1) * 10 ** 6 - t1[0]
        out += [(t1 + base, x1, y1), (t2 + m + base, x2, y2)]
    return out


def lost(tr, scale=1.):
    """each call is lost with the chance QUIET at its time since a neighbour's call arrived; nobody waits"""
    stay = [np.ones(len(t)) for t, _, _ in tr]
    for i, j in b.overlapping(tr):
        t, x, y = tr[i]
        u, p, q = tr[j]
        lag = t[:, None] - u - np.hypot(x[:, None] - p, y[:, None] - q) / b.C
        d = np.hypot(x[:, None] - p, y[:, None] - q)
        k = np.clip(lag // 5, 0, len(Q) - 1).astype(int)
        stay[i] *= np.where((lag >= 0) & (lag < 90) & (d >= 3) & (d < 45), 1 - scale * Q[k], 1).prod(1)
    out = []
    for (t, x, y), s in zip(tr, stay):
        k = rng.random(len(t)) < s
        k[[0, -1]] = True
        out.append((t[k], x[k], y[k]))
    return out


def mixed(tr, m):
    """a call due in the quiet time goes missing for good with chance m (lost by the recorders or skipped by the whale), else it comes 10 to 60 s later"""
    new = list(tr)
    for g in b.groups(tr):
        made, due = {i: [] for i in g}, {i: (tr[i][0][0], 0) for i in g}
        while due:
            i = min(due, key=lambda z: due[z][0])
            now, k = due[i]
            t, x, y = tr[i]
            px, py, stay = np.interp(now, t, x), np.interp(now, t, y), 1.
            for j in g:
                for s, u, v in (made[j][-3:] if j != i else ()):
                    d = np.hypot(px - u, py - v)
                    lag = now - s - d / b.C
                    if 3 <= d < 45 and 0 <= lag < 90:
                        stay *= 1 - Q[int(lag // 5)]
            gone = False
            if rng.random() > stay:
                gone = rng.random() < m
                if not gone:
                    due[i] = (now + rng.uniform(10, 60), k)
                    continue
            if not gone:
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


# regular callers only: some lone tracks hold many gaps under 90 s, which no track in the test does
calm = [q for q in lone if np.sum(np.diff(q[0]) < 90) <= 2]
s = shape(tr)
print("shares of gaps under 1.05 usual gaps, 1.05 to 1.6, 1.6 or more; middle gap; ratios: 10 to 30 s, first 10 s, neither has heard, 90 to 150 s")
f = lambda v: f"{v[0]:.2f} {v[1]:.2f} {v[2]:.2f}; {v[3]:.2f}; {v[4]:.2f} {v[5]:.2f} {v[6]:.2f} {v[7]:.2f}"
print("real neighbours:", f(s))
for base, S in (("all lone whales", lone), (f"{len(calm)} lone whales without runs of short gaps", calm)):
    for name, make in (("no link", lambda: duos(S)), ("WAIT with the time course of the data", lambda: A.late(duos(S), rng)),
                       ("LOST calls with the time course of the data", lambda: lost(duos(S))),
                       ("HALF of the calls due are missing for good, half come late", lambda: mixed(duos(S), .5))):
        M = np.array([shape(make()) for _ in range(200)])
        print(f"{base}, {name}, 200 sets: {f(M.mean(0))}")
        lo, hi = np.percentile(M, [2.5, 97.5], axis=0)
        print("     95% of sets: " + "; ".join(f"{n} {a:.2f} to {z:.2f}" for n, a, z in zip(("under 1.05", "1.05 to 1.6", "1.6 or more", "middle", "10 to 30 s", "first 10 s", "neither has heard", "90 to 150 s"), lo, hi))
              + f"; as few long gaps as real {np.sum(M[:, 2] <= s[2])}, as many {np.sum(M[:, 2] >= s[2])}; as many of 1.05 to 1.6 as real {np.sum(M[:, 1] >= s[1])}")
M = np.array([shape(lost(b.moved(tr, rng))) for _ in range(200)])
print("the real tracks moved in time, LOST calls with the time course of the data, 200 sets:", f(M.mean(0)))
rng2 = np.random.default_rng(5)
words = []
for _ in range(50):
    rng = rng2
    words.append(b.verdict(lost(b.moved(tr, rng2)), rng2, 199)["word"])
print("the frozen rule on lost calls with this time course, 50 sets of the real tracks moved in time:", {w: words.count(w) for w in set(words)})
