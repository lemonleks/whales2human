"""Second count, standard library only, no code taken from bryde.py.

usage: python3 -I check.py CALLS_CSV due|all [SEED]     ("due" prints only the calls due; "all" also the calls observed;
with SEED every track is first moved in time by its own random amount, which cuts any link)
"""
import csv, math, random, sys
from bisect import bisect_left
from datetime import datetime, timezone

calls = []
for r in csv.DictReader(open(sys.argv[1])):
    s = datetime.strptime(r["time_utc"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    calls.append((s, (float(r["lon"]) + 159.95) * 102.75, (float(r["lat"]) - 22.55) * 110.75))
tracks = [[calls[0]]]
for a, b in zip(calls, calls[1:]):
    if b[0] < a[0] or b[0] - a[0] > 2400:
        tracks.append([])
    tracks[-1].append(b)
if len(sys.argv) > 3:
    random.seed(int(sys.argv[3]))
    tracks = [[(s + m, x, y) for s, x, y in q] for q in tracks for m in [random.randint(-900, 900)]]
times = [[c[0] for c in q] for q in tracks]


def n(i, a, b):
    return bisect_left(times[i], b) - bisect_left(times[i], a)


def place(i, s):
    t, q = times[i], tracks[i]
    k = bisect_left(t, s)
    if k == 0:
        return q[0][1:]
    if k == len(t):
        return q[-1][1:]
    f = (s - t[k - 1]) / (t[k] - t[k - 1])
    return tuple(u + f * (v - u) for u, v in zip(q[k - 1][1:], q[k][1:]))


heard = got = first = unheard = 0
due = due_un = 0.0
pairs, days = {}, set()
for i in range(len(tracks)):
    for j in range(len(tracks)):
        if i == j or times[j][0] >= times[i][-1] or times[j][-1] <= times[i][0]:
            continue
        for s, x, y in tracks[j]:
            u, v = place(i, s)
            d = math.hypot(u - x, v - y)
            a = s + d / 1.5
            if not 10 <= d < 45 or a - 320 < times[i][0] or a + 320 > times[i][-1]:
                continue
            if n(i, a - 320, a + 320) > 7 or n(j, s - 320, s + 320) > 8:
                continue
            pace = (n(i, a + 120, a + 300) + n(i, a - 300, a - 120)) / 360
            heard += 1
            due += 20 * pace
            due_un += 2 * d / 1.5 * pace
            days.add(a // 86400)
            p = pairs.setdefault((min(i, j), max(i, j)), [0, 0.0])
            p[1] += 20 * pace
            if sys.argv[2] == "all":
                got += n(i, a + 10, a + 30)
                first += n(i, a, a + 10)
                unheard += n(i, a - 2 * d / 1.5, a)
                p[0] += n(i, a + 10, a + 30)
print(f"tracks {len(tracks)}, calls heard {heard}, pairs {len(pairs)}, days {len(days)}, due in 20 s {due:.1f}, due before either heard the other {due_un:.1f}")
if sys.argv[2] == "all":
    print(f"observed 10 to 30 s after arrival {got}, ratio {got / due:.3f}; first 10 s {first}, ratio {2 * first / due:.3f}; "
          f"before either heard the other {unheard}, ratio {unheard / due_un:.3f}; pairs below {sum(a < b for a, b in pairs.values())}, above {sum(a > b for a, b in pairs.values())}")
