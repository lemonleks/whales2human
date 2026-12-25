"""Second program, no code shared with step.py and rows.py. Chosen after the score.
The shift between two tags is learned on every second common dive and used on the others, and the other way round, so no dive picks its
own shift. It may be up to 30 s. Chance: own pauses of the dive in another order. Also prints the shift of the starts and ends of dives."""
import random
import statistics as st
import sys
from datetime import datetime, timedelta
from scipy.io import loadmat
import numpy as np

folder, worlds = sys.argv[1], int(sys.argv[2])
TABLE = """A 2018-03-05T17:55 23 180304-45 180305-42b
B 2019-02-24T16:46 61 190224-48 190224-52
C 2019-02-25T11:05 425 190225-54 190225-55
D 2019-02-26T19:37 42 190226-48 190226-51
D 2019-02-26T19:37 42 190226-48 190226-53
D 2019-02-26T19:37 42 190226-51 190226-53
E 2019-02-26T20:30 298 190226-48 190226-51
F 2019-02-27T09:32 450 190226-48 190226-51
G 2019-03-02T17:12 24 190302-48 190302-52
H 2019-03-02T17:39 113 190302-48 190302-52
H 2019-03-02T17:39 113 190302-48 190302-53
H 2019-03-02T17:39 113 190302-52 190302-53
I 2019-03-02T19:40 729 190302-52 190302-53
J 2019-03-04T14:12 115 190304-45 190304-51
K 2019-03-04T10:11 171 190304-51 190304-57
L 2019-03-04T16:13 123 190304-51 190304-57"""


def tag(name, t0):
    """Dives after t0 as (start, end, [lunges]), seconds after t0. Lunge times straight from the clock column of the lunge file."""
    m = loadmat("%s/feedingIndices/bb%s_lunges.mat" % (folder, name))
    zero = datetime(1, 1, 1)
    sec = lambda dn: (zero + timedelta(days=dn - 367) - t0).total_seconds()
    lunges = sorted(sec(float(x)) for x in m["LungeDN"].ravel())
    z = np.load("%s/depth/bb%s.npz" % (folder, name))
    begin, p = sec(float(z["t0"])), z["p"]
    out, start, deepest = [], None, 0
    for i in range(0, len(p), 5):
        if p[i] >= 2:
            start = i if start is None else start
            deepest = max(deepest, p[i])
        elif start is not None:
            if deepest >= 5:
                a, b = begin + start / 10 - .5, begin + i / 10 + .5
                out.append((a, b, [x for x in lunges if a <= x <= b]))
            start, deepest = None, 0
    return out


def hits(dives, shift):
    n = 0
    for a, b in dives:
        n += sum(any(abs(x - y - shift) <= 2 for y in b) for x in a[1:-1]) + sum(any(abs(x - y - shift) <= 2 for x in a) for y in b[1:-1])
    return n


def crossed(dives):
    """Hits with the shift taken from the other half of the dives."""
    n, used = 0, []
    for k in (0, 1):
        learn, score = dives[k::2], dives[1 - k::2]
        best = max(range(-60, 61), key=lambda s: (hits(learn, s / 2), -abs(s))) / 2
        used.append(-best)
        n += hits(score, best)
    return n, used


def other_order(t, rnd):
    p = [b - a for a, b in zip(t, t[1:])]
    rnd.shuffle(p)
    out = [t[0]]
    for x in p:
        out.append(out[-1] + x)
    return out


rnd = random.Random(8)
print("event pair | common dives, median shift of their starts and ends (second whale less first, s) | dives used, inner lunges, real, chance, tied, p, shifts used")
for line in TABLE.splitlines():
    ev, when, minutes, x, y = line.split()
    t0 = datetime.fromisoformat(when)
    A, B = ([d for d in tag(n, t0) if 0 <= d[0] <= 60 * int(minutes)] for n in (x, y))
    near = sorted((abs(a[0] - b[0]), i, j) for i, a in enumerate(A) for j, b in enumerate(B) if abs(a[0] - b[0]) <= 30)
    ia, jb, pair = set(), set(), []
    for _, i, j in near:
        if i not in ia and j not in jb:
            ia.add(i), jb.add(j), pair.append((i, j))
    pair.sort()
    dives = [(A[i][2], B[j][2]) for i, j in pair if min(len(A[i][2]), len(B[j][2])) >= 3]
    head = "%s %s %s | %d, %+.1f, %+.1f" % (ev, x, y, len(pair), st.median(B[j][0] - A[i][0] for i, j in pair), st.median(B[j][1] - A[i][1] for i, j in pair))
    total = sum(len(a) + len(b) - 4 for a, b in dives)
    if total < 60:
        print(head, "| too few")
        continue
    real, used = crossed(dives)
    w = [crossed([(other_order(a, rnd), other_order(b, rnd)) for a, b in dives])[0] for _ in range(worlds)]
    c = sum(w) / worlds
    print(head, "| %d, %d, %.3f, %.3f, %+.3f, %.4f," % (len(dives), total, real / total, c / total, (real - c) / (total - c), (1 + sum(v >= real for v in w)) / (worlds + 1)), used, flush=True)
