"""Second count of the planned numbers, standard library only, one arrival at a time.
usage: python3 -I check.py BRYDES_CSV BOINGS_CSV [part2]      (part2 takes some minutes)"""
import csv, sys
from bisect import bisect_left
from datetime import datetime
from math import hypot


def tracks(path):
    out, last = [], None
    for q in csv.DictReader(open(path)):
        t = datetime.fromisoformat(q["time_utc"][:19] + "+00:00").timestamp()
        p = (t, (float(q["lon"]) + 159.95) * 102.75, (float(q["lat"]) - 22.55) * 110.75)
        if last is None or t < last or t - last > 2400:
            out.append(([], [], []))
        for k in range(3):
            out[-1][k].append(p[k])
        last = t
    return out


def place(tr, t):
    T, X, Y = tr
    if t <= T[0]:
        return X[0], Y[0]
    if t >= T[-1]:
        return X[-1], Y[-1]
    k = bisect_left(T, t)
    if T[k] == t:
        while k + 1 < len(T) and T[k + 1] == t:
            k += 1
        return X[k], Y[k]
    w = (t - T[k - 1]) / (T[k] - T[k - 1])
    return X[k - 1] + w * (X[k] - X[k - 1]), Y[k - 1] + w * (Y[k] - Y[k - 1])


def number(T, a, b):
    return bisect_left(T, b) - bisect_left(T, a)


REC = [(a, 25 - 51 * k / 9) for a in (-8.5, -3.5, 2, 6.5) for k in range(10)] + [(-3, -31), (0, -30), (2, -33), (8, -32), (-1, -36), (3, -38), (4, -48)]


def tally(L, N, same=False, lead=None):
    s = [0, 0., 0, 0., 0, 0., 0, 0]
    N = sorted(enumerate(N), key=lambda z: z[1][0][0])
    longest = max(z[1][0][-1] - z[1][0][0] for z in N)
    starts = [z[1][0][0] for z in N]
    for i, tr in enumerate(L):
        A = tr[0]
        for j, nb in N[bisect_left(starts, A[0] - longest - 1):bisect_left(starts, A[-1] + 1)]:
            if same and i == j:
                continue
            T = nb[0]
            for t, x, y in zip(*nb):
                if t < A[0] - 60 or t > A[-1]:
                    continue
                X, Y = place(tr, t)
                d = hypot(X - x, Y - y)
                r = t + d / 1.5
                if not 10 <= d < 45 or r - 320 < A[0] or r + 320 > A[-1]:
                    continue
                if number(A, r - 320, r + 320) > 7 or number(T, t - 320, t + 320) > 8:
                    continue
                if lead is not None:
                    e = sorted((hypot(x - a, y - b) - hypot(X - a, Y - b) for a, b in REC), reverse=True)[7]
                    e = t + max(-d, min(d, e)) / 1.5
                    if r - e < lead:
                        continue
                    s[7] += number(A, e + 10, e + 30)
                pace = (number(A, r + 120, r + 300) + number(A, r - 300, r - 120)) / 360
                s[0] += number(A, r + 10, r + 30); s[1] += 20 * pace
                s[2] += number(A, r - 2 * d / 1.5, r); s[3] += 2 * d / 1.5 * pace
                s[4] += number(A, r, r + 10); s[5] += 10 * pace
                s[6] += 1
    return s


B, M = tracks(sys.argv[1]), tracks(sys.argv[2])
print("tracks", len(B), len(M))
for name, a in (("Bryde's after minke", (B, M)), ("minke after Bryde's", (M, B)), ("Bryde's after Bryde's", (B, B, True))):
    s = tally(*a)
    print(f"{name}: {s[6]} arrivals; 10 to 30 s {s[0]} / {s[1]:.1f}; neither has heard {s[2]} / {s[3]:.1f}; first 10 s {s[4]} / {s[5]:.1f}")
if len(sys.argv) > 3:
    s = tally(M, M, True, 20)
    print(f"part 2: {s[6]} arrivals; whale's window {s[0]} / {s[1]:.1f}; recorders' window {s[7]} / {s[1]:.1f}")
