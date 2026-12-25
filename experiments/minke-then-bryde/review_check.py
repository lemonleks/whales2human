"""Reviewer's own count, written from the text of plan.md. Standard library only.
usage: python3 -I review_check.py BRYDES_CSV BOINGS_CSV"""
import csv, math, random, sys
from bisect import bisect_left, bisect_right
from calendar import timegm
from collections import defaultdict
from time import strptime

SOUND = 1.5


def read(path):
    tracks, prev = [], None
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            t = timegm(strptime(row["time_utc"][:19], "%Y-%m-%dT%H:%M:%S"))
            if prev is None or t < prev or t - prev > 40 * 60:
                tracks.append([[], [], []])
            z = tracks[-1]
            z[0].append(t)
            z[1].append((float(row["lon"]) + 159.95) * 102.75)
            z[2].append((float(row["lat"]) - 22.55) * 110.75)
            prev = t
    return tracks


def where(z, t):
    T, X, Y = z
    k = bisect_right(T, t)
    if k == 0:
        return X[0], Y[0]
    if k == len(T) or T[k - 1] == t:
        return X[k - 1], Y[k - 1]
    w = (t - T[k - 1]) / (T[k] - T[k - 1])
    return X[k - 1] * (1 - w) + X[k] * w, Y[k - 1] * (1 - w) + Y[k] * w


def cnt(T, a, b):                                   # calls with a <= time < b
    return bisect_left(T, b) - bisect_left(T, a)


# the recorders "as four lines of ten and seven further south"; the numbers are only in the program, not in the plan
REC = [(x, 25 - 51 * k / 9) for x in (-8.5, -3.5, 2, 6.5) for k in range(10)]
REC += [(-3, -31), (0, -30), (2, -33), (8, -32), (-1, -36), (3, -38), (4, -48)]


def lags(px, py, qx, qy):
    """for each recorder: seconds from the neighbour's call to the moment at which a listener's call would arrive with it"""
    return sorted((math.hypot(qx - a, qy - b) - math.hypot(px - a, py - b)) / SOUND for a, b in REC)


def overlapping(L, N, same, spare=0):
    order = sorted(range(len(N)), key=lambda j: N[j][0][0])
    start = [N[j][0][0] for j in order]
    longest = max(z[0][-1] - z[0][0] for z in N)
    for i, z in enumerate(L):
        for j in order[bisect_left(start, z[0][0] - longest - spare):bisect_right(start, z[0][-1] + spare)]:
            if N[j][0][-1] >= z[0][0] - spare and not (same and i == j):
                yield i, j


def arrivals(L, N, same=False, lo=10, hi=45, clocks=False):
    out = []
    for i, j in overlapping(L, N, same, 60):
        A, B = L[i][0], N[j][0]
        for t, qx, qy in zip(*N[j]):
            if t < A[0] - 60 or t > A[-1]:
                continue
            px, py = where(L[i], t)
            d = math.hypot(px - qx, py - qy)
            r = t + d / SOUND
            if not lo <= d < hi or r - 320 < A[0] or r + 320 > A[-1]:
                continue
            if cnt(A, r - 320, r + 320) > 7 or cnt(B, t - 320, t + 320) > 8:
                continue
            e = None
            if clocks:
                g = lags(px, py, qx, qy)
                e = (t + g[-8], t + g[-1])          # fewer than 8 recorders still ahead; none still ahead
                if r - e[0] < 20:
                    continue
            pace = (cnt(A, r + 120, r + 300) + cnt(A, r - 300, r - 120)) / 360
            out.append((i, j, d, r, 20 * pace, e))
    return out


def groups(L, N):
    iv = sorted([(z[0][0], z[0][-1], i) for i, z in enumerate(L)] + [(z[0][0], z[0][-1], -1) for z in N])
    g, end, out = 0, None, {}
    for a, b, i in iv:
        if end is None or a > end:
            g += 1
        end = b if end is None else max(end, b)
        if i >= 0:
            out[i] = g
    return out


def draw(rows, keys, rnd, n=2000):
    """rows: (x, due); 95% range of sum x / sum due, whole units drawn again"""
    u = defaultdict(lambda: [0, 0.])
    for (x, due), k in zip(rows, keys):
        u[k][0] += x
        u[k][1] += due
    v, s = list(u.values()), []
    for _ in range(n):
        c = rnd.choices(v, k=len(v))
        s.append(sum(a for a, _ in c) / max(sum(b for _, b in c), 1e-9))
    s.sort()
    return s[int(.025 * n)], s[int(.975 * n) - 1], len(v)


def say(name, x, due):
    print(f"  {name}: {sum(x)} / {sum(due):.1f} = {sum(x) / max(sum(due), 1e-9):.3f}", flush=True)


def part1(name, L, N, rnd, same=False, worlds=0):
    q = arrivals(L, N, same)
    G = groups(L, N)
    due = [z[4] for z in q]
    x = [cnt(L[z[0]][0], z[3] + 10, z[3] + 30) for z in q]
    print(f"{name}: arrivals {len(q)}, days {len({z[3] // 86400 for z in q})}, groups {len({G[z[0]] for z in q})}, listeners {len({z[0] for z in q})}")
    say("10 to 30 s", x, due)
    say("first 10 s", [cnt(L[z[0]][0], z[3], z[3] + 10) for z in q], [z[4] / 2 for z in q])
    say("neither has heard", [cnt(L[z[0]][0], z[3] - 2 * z[2] / SOUND, z[3]) for z in q], [z[4] / 20 * 2 * z[2] / SOUND for z in q])
    for k, key in (("days", lambda z: z[3] // 86400), ("groups", lambda z: G[z[0]]), ("listeners", lambda z: z[0])):
        a, b, m = draw(list(zip(x, due)), [key(z) for z in q], rnd)
        by = defaultdict(lambda: [0, 0.])
        for u, d, z in zip(x, due, q):
            by[key(z)][0] += u
            by[key(z)][1] += d
        out = [(sum(x) - u) / (sum(due) - d) for u, d in by.values()]
        print(f"  range by {k}: {a:.2f} to {b:.2f} ({m} units); leaving out one unit: {min(out):.2f} to {max(out):.2f}")
    if worlds:
        real, low = sum(x) / sum(due), 0
        P = []
        for i, j in overlapping(L, N, same, 1860):
            for k, (t, qx, qy) in enumerate(zip(*N[j])):
                if L[i][0][0] - 1860 < t < L[i][0][-1] + 1860:
                    px, py = where(L[i], t)
                    d = math.hypot(px - qx, py - qy)
                    if 10 <= d < 45:
                        P.append((i, j, k, d))
        for _ in range(worlds):
            a, b = [rnd.randint(-900, 900) for _ in L], [rnd.randint(-900, 900) for _ in N]
            s = e = 0
            for i, j, k, d in P:
                A, B = L[i][0], N[j][0]
                t = B[k]
                r = t + b[j] - a[i] + d / SOUND        # arrival on the listener's own unshifted clock
                if r - 320 < A[0] or r + 320 > A[-1] or cnt(A, r - 320, r + 320) > 7 or cnt(B, t - 320, t + 320) > 8:
                    continue
                s += cnt(A, r + 10, r + 30)
                e += (cnt(A, r + 120, r + 300) + cnt(A, r - 300, r - 120)) / 18
            low += s / e <= real
        print(f"  tracks moved in time, {worlds} worlds: {low} as low, p = {(low + 1) / (worlds + 1):.3f}")
    return q


def part2(M, rnd):
    q = arrivals(M, M, True, clocks=True)
    G = groups(M, M)
    due = [z[4] for z in q]
    c = lambda z, a, b: cnt(M[z[0]][0], a, b)
    print(f"Part 2, eighth recorder 20 s or more ahead: arrivals {len(q)}, days {len({z[3] // 86400 for z in q})}")
    W = [c(z, z[3] + 10, z[3] + 30) for z in q]
    R = [c(z, z[5][0] + 10, z[5][0] + 30) for z in q]
    N = [c(z, z[5][0] - 10, z[5][0] + 10) for z in q]
    say("whale's window, 10 to 30 s", W, due)
    say("recorders' window, 10 to 30 s", R, due)
    say("recorders, 10 s before to 10 s after", N, due)
    say("whale, 10 s before to 10 s after", [c(z, z[3] - 10, z[3] + 10) for z in q], due)
    for k, key in (("days", lambda z: z[3] // 86400), ("groups", lambda z: G[z[0]])):
        K = [key(z) for z in q]
        for name, x in (("whale", W), ("recorders", R), ("whale minus recorders", [a - b for a, b in zip(W, R)]),
                        ("whale 10-30 minus recorders within 10 s", [a - b for a, b in zip(W, N)])):
            a, b, m = draw(list(zip(x, due)), K, rnd)
            print(f"  range by {k}, {name}: {sum(x) / sum(due):.2f} ({a:.2f} to {b:.2f})", flush=True)
    s = [z for z in q if z[3] - z[5][1] >= 20]
    print(f"Harder cut, EVERY recorder 20 s or more ahead: arrivals {len(s)}, days {len({z[3] // 86400 for z in s})}")
    d2, W2, R2 = [z[4] for z in s], [c(z, z[3] + 10, z[3] + 30) for z in s], [c(z, z[5][1] + 10, z[5][1] + 30) for z in s]
    say("whale's window", W2, d2)
    say("last recorder's window", R2, d2)
    for name, x in (("whale", W2), ("whale minus recorders", [a - b for a, b in zip(W2, R2)])):
        a, b, m = draw(list(zip(x, d2)), [z[3] // 86400 for z in s], rnd)
        print(f"  range by days, {name}: {sum(x) / sum(d2):.2f} ({a:.2f} to {b:.2f})")


if __name__ == "__main__":
    rnd = random.Random(1)
    B, M = read(sys.argv[1]), read(sys.argv[2])
    print("tracks", len(B), len(M), "calls", sum(len(z[0]) for z in B), sum(len(z[0]) for z in M))
    a = part1("Bryde's whales after a slow minke", B, M, rnd, worlds=499)
    b = part1("Slow minke after a Bryde's whale", M, B, rnd)
    o = part1("Bryde's whales after their own kind", B, B, rnd, True)
    heard = {z[0] for z in a}
    k = [z for z in o if z[0] in heard]
    print(f"listeners that heard both kinds: {len({z[0] for z in k})}")
    say("own kind, the listeners of part 1", [cnt(B[z[0]][0], z[3] + 10, z[3] + 30) for z in k], [z[4] for z in k])
    part2(M, rnd)
