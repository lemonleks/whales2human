"""Second count of the vote, written anew from the plan, without code of calf.py.   python3 check.py FOLDER [WORLDS]"""
import random
import sys
import numpy as np
from scipy.io import loadmat

F, N = sys.argv[1] + "/", int(sys.argv[2]) if len(sys.argv) > 2 else 1000


def read(name):
    m = loadmat(F + name + "_lunges.mat")
    begin = round(float(m["starttime"][0, 0]) * 864000)  # tenths of a second
    p = np.load(F + "depth/" + name + ".npz")["p"].tolist()
    on = [k for k, v in enumerate(loadmat(F + name + "_tagon.mat")["tagon"].ravel()) if v]
    lunge = sorted(begin + 2 * (int(k) - 1) for k in m["LungeI"].ravel())
    dives, first, deepest = [], None, 0
    for k in range(on[0], on[-1] + 1):
        if p[k] >= 2:  # below the surface
            if first is None and k > on[0]:
                first, deepest = k, 0
            if first is not None:
                deepest = max(deepest, p[k])
        elif first is not None:
            if deepest >= 5:
                dives.append((begin + 2 * first, begin + 2 * k))
            first = None
    return lunge, dives


(ma, da), (ca, db) = read("mn10_139a"), read("mn10_139b")
near = sorted((abs(a[0] - b[0]), a, b) for a in da for b in db if abs(a[0] - b[0]) <= 300)
seen, rows = set(), []
for _, a, b in near:
    if ("a", a) in seen or ("b", b) in seen:
        continue
    seen |= {("a", a), ("b", b)}
    r = [t for t in ma if a[0] <= t <= a[1]], [t for t in ca if b[0] <= t <= b[1]]
    if min(map(len, r)) >= 3:
        rows.append(r)
rows.sort()


def hits(row, s):
    a, b = row[0], [t + s for t in row[1]]
    return sum(any(abs(t - u) <= 20 for u in b) for t in a[1:-1]) + sum(any(abs(t - u) <= 20 for u in a) for t in b[1:-1])


def vote(rows):
    table = [[hits(r, s) for s in range(-300, 301, 5)] for r in rows]
    top = 0
    for h in (0, 1):
        learn = [sum(t[k] for t in table[1 - h::2]) for k in range(121)]
        k = learn.index(max(learn))
        top += sum(t[k] for t in table[h::2])
    old = [sum(t[k] for t in table) for k in range(50, 71)]
    return top, max(old)


def shuffled(t):
    p = [b - a for a, b in zip(t, t[1:])]
    random.shuffle(p)
    out = [t[0]]
    for q in p:
        out.append(out[-1] + q)
    return out


def borrowed(all_, k):
    t = all_[k]
    o = sorted((q for q in range(len(all_)) if q != k), key=lambda q: (abs(len(all_[q]) - len(t)), random.random()))[:10]
    s = all_[random.choice(o)]
    out = []
    for i in range(len(t)):
        z = i * (len(s) - 1) / (len(t) - 1)
        j = min(int(z), len(s) - 2)
        v = (s[j] + (z - j) * (s[j + 1] - s[j]) - s[0]) / (s[-1] - s[0])
        out.append(round(t[0] + v * (t[-1] - t[0])))
    return out


random.seed(5)
total = sum(len(a) + len(b) - 4 for a, b in rows)
real = vote(rows)
print("dives", len(rows), "inner lunges", total, "hits: learned shift", real[0], "| old way", real[1])
A, B = [r[0] for r in rows], [r[1] for r in rows]
for name, make in (("order", lambda: [(shuffled(a), shuffled(b)) for a, b in rows]), ("shape", lambda: [(borrowed(A, k), borrowed(B, k)) for k in range(len(rows))])):
    w = [vote(make()) for _ in range(N)]
    for i, rule in enumerate(("learned shift", "old way")):
        c = [q[i] for q in w]
        m = sum(c) / N
        print(name, rule, "chance %.3f, beyond chance %+.3f, p %.4f" % (m / total, (real[i] - m) / (total - m), (1 + sum(q >= real[i] for q in c)) / (N + 1)))
