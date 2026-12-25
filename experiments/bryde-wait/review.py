"""Independent review count, written from plan.md alone. Standard library only.

usage: python3 -I review.py CALLS_CSV > review.txt
"""
import csv, math, random, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timezone

C = 1.5
rows = []
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        t = datetime.fromisoformat(r["time_utc"].rstrip("Z")).replace(tzinfo=timezone.utc).timestamp()
        rows.append((t, (float(r["lon"]) + 159.95) * 102.75, (float(r["lat"]) - 22.55) * 110.75))
T = []
for q in rows:
    if not T or q[0] < T[-1][-1][0] or q[0] - T[-1][-1][0] > 2400:
        T.append([])
    T[-1].append(q)
day = lambda t: datetime.fromtimestamp(t, timezone.utc).date().isoformat()


class Track:
    def __init__(s, q, shift=0):
        s.t, s.p = [a[0] + shift for a in q], [a[1:] for a in q]

    def at(s, z):
        k = bisect_right(s.t, z)
        if k == 0:
            return s.p[0]
        if k == len(s.t):
            return s.p[-1]
        w = (z - s.t[k - 1]) / (s.t[k] - s.t[k - 1])
        return tuple(a * (1 - w) + b * w for a, b in zip(s.p[k - 1], s.p[k]))

    def n(s, a, b):
        return bisect_left(s.t, b) - bisect_left(s.t, a)


def links(W):
    return [(i, j) for i in range(len(W)) for j in range(len(W))
            if i != j and W[i].t[0] < W[j].t[-1] and W[j].t[0] < W[i].t[-1]]


def heard(W, km=(10, 45), L=None):
    """(listener, neighbour, arrival, distance, pace) for each arrival that qualifies"""
    for i, j in L or links(W):
        a, b = W[i], W[j]
        for s, p in zip(b.t, b.p):
            d = math.dist(a.at(s), p)
            r = s + d / C
            if km[0] <= d < km[1] and r - 320 >= a.t[0] and r + 320 <= a.t[-1] and a.n(r - 320, r + 320) <= 7 and b.n(s - 320, s + 320) <= 8:
                yield i, j, r, d, (a.n(r - 300, r - 120) + a.n(r + 120, r + 300)) / 360


def ratio(H, W, lo, hi):
    o = sum(W[i].n(r + lo, r + hi) for i, j, r, d, p in H)
    e = sum(p for *_, p in H) * (hi - lo)
    return o, e, o / e if e else float("nan")


def boot(H, W, val, unit, n=2000, seed=5):
    g = defaultdict(lambda: [0, 0])
    for h in H:
        o, e = val(h)
        g[unit(h)][0] += o
        g[unit(h)][1] += e
    v, R, out = list(g.values()), random.Random(seed), []
    for _ in range(n):
        s = R.choices(v, k=len(v))
        out.append(sum(a for a, _ in s) / max(sum(b for _, b in s), 1e-9))
    out.sort()
    return len(v), out[int(.025 * n)], out[int(.975 * n)]


W = [Track(q) for q in T]
LK = links(W)
H = list(heard(W))
print("A. main count")
print(f"calls {len(rows)}, tracks {len(T)}, shortest {min(map(len, T))}; arrivals {len(H)}, pairs {len({(min(h[0], h[1]), max(h[0], h[1])) for h in H})}, days {len({h[2] // 86400 for h in H})}, listeners {len({h[0] for h in H})}")
for name, lo, hi in (("10 to 30 s", 10, 30), ("first 10 s", 0, 10), ("0 to 5 s", 0, 5), ("5 to 10 s", 5, 10)):
    print("  %s: %d / %.1f = %.3f" % (name, *ratio(H, W, lo, hi)))
un = lambda h: (W[h[0]].n(h[2] - 2 * h[3] / C, h[2]), 2 * h[3] / C * h[4])
quiet = lambda h: (W[h[0]].n(h[2] + 10, h[2] + 30), 20 * h[4])
o, e = map(sum, zip(*map(un, H)))
print("  neither has heard the other: %d / %.1f = %.3f" % (o, e, o / e))
root = list(range(len(W)))


def top(a):
    while root[a] != a:
        a = root[a]
    return a


for i, j in LK:
    root[top(i)] = top(j)
UN = (("day", lambda h: h[2] // 86400), ("pair", lambda h: (min(h[:2]), max(h[:2]))), ("group of overlapping tracks", lambda h: top(h[0])))
for name, v in (("10 to 30 s", quiet), ("neither has heard", un)):
    for u, f in UN:
        print("  %s, units redrawn = %s: %d units, 95%% range %.2f to %.2f" % ((name, u) + boot(H, W, v, f)))
R = random.Random(11)
real, low = ratio(H, W, 10, 30)[2], 0
for _ in range(199):
    V = [Track(q, R.randint(-900, 900)) for q in T]
    low += ratio(list(heard(V)), V, 10, 30)[2] <= real
print(f"  tracks moved in time, 199 times: as low as the real ratio {low}; p {(low + 1) / 200:.3f}")

print("B. are the 95 calls before the sound arrives 95 different events?")
ev = Counter()
for i, j, r, d, p in H:
    s = r - d / C
    for z in W[i].t[bisect_left(W[i].t, r - 2 * d / C):bisect_left(W[i].t, r)]:
        ev[tuple(sorted(((i, z), (j, s))))] += 1
print(f"  {sum(ev.values())} counts are {len(ev)} different couples of calls; {sum(v == 2 for v in ev.values())} are counted from both sides")
c = Counter((a[0], b[0]) for a, b in ev)
print("  couples of calls by pair of tracks:", ", ".join(f"{a}-{b} {n}" for (a, b), n in c.most_common()))
drop = [k for k, _ in c.most_common(3)]
G = [h for h in H if (min(h[:2]), max(h[:2])) not in drop]
o, e = map(sum, zip(*map(un, G)))
print(f"  without the three fullest pairs of tracks: {o} / {e:.1f} = {o / e:.2f}")

print("C. is the listener's calling as usual in the first 5 s? every couple of calls once, due from tracks moved 100 times")


def lagcount(W, L, km, skip=()):
    h = Counter()
    for i, j in L:
        if i > j or (i, j) in skip:
            continue
        for s, p in zip(W[j].t, W[j].p):
            d = math.dist(W[i].at(s), p)
            if not km[0] <= d < km[1]:
                continue
            for z in W[i].t[bisect_left(W[i].t, s - 90):bisect_right(W[i].t, s + 90)]:
                x = abs(z - s) - d / C
                for lo, hi in BINS:
                    h[lo, hi] += lo <= x < hi
    return h


BINS = [(0, 5), (5, 10), (10, 30)]
for name, km, skip in (("3 to 45 km", (3, 45), ()), ("3 to 45 km without tracks 105 and 106", (3, 45), ((105, 106),)), ("3 to 10 km without tracks 105 and 106", (3, 10), ((105, 106),)), ("10 to 45 km", (10, 45), ())):
    ob, ex, R = lagcount(W, LK, km, skip), Counter(), random.Random(3)
    for _ in range(100):
        V = [Track(q, R.randint(-900, 900)) for q in T]
        ex.update(lagcount(V, links(V), km, skip))
    print(f"  {name}: " + "; ".join(f"{lo} to {hi} s {ob[lo, hi]} / {ex[lo, hi] / 100:.1f} = {ob[lo, hi] / (ex[lo, hi] / 100):.2f}" for lo, hi in BINS))

print("D. where do a whale's own short gaps come from? (used on the page against deaf recorders)")
met = {i for l in LK for i in l}
for i, w in enumerate(W):
    g = [b - a for a, b in zip(w.t, w.t[1:])]
    k = sum(30 <= x < 90 for x in g)
    if k:
        print(f"  track {i}, {day(w.t[0])}, {len(w.t)} calls, {'has a neighbour' if i in met else 'alone'}: gaps under 30 s {sum(x < 30 for x in g)}, 30 to 90 s {k}, middle gap {sorted(g)[len(g) // 2]:.0f} s")
