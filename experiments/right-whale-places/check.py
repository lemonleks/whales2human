"""A second count of the main numbers with plain loops, from the tables that `places.py build` wrote.  python3 -I check.py WORK YEAR [YEAR ..]
Shares no code with places.py. numpy only opens the files."""
import math, sys
import numpy as np
seen = usual = used = bad = 0
for y in sys.argv[2:]:
    calls = np.load(f'{sys.argv[1]}/calls_{y}.npy').tolist(); by = {}
    for t, r, c in np.load(f'{sys.argv[1]}/arrivals_{y}.npy').tolist(): by.setdefault(int(r), []).append((t, int(c)))
    crowded = [0] * len(calls); heard = [0] * len(calls)
    for a in by.values():
        a.sort()
        for i, (t, c) in enumerate(a):
            if c >= 0: heard[c] += 1; crowded[c] += (i > 0 and t - a[i - 1][0] <= 9) or (i + 1 < len(a) and a[i + 1][0] - t <= 9)
    bad += sum(h != c[3] for h, c in zip(heard, calls))
    k = sorted((c[0], c[1], c[2]) for c, m in zip(calls, crowded) if c[3] >= 5 and c[5] < 6 and c[6] > 330 and m <= 2); used += len(k); s = u = 0
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            if b[0] - a[0] > 330: break
            d = math.dist(a[1:], b[1:])
            if 5 <= d < 15:
                for lag in (b[0] - a[0] - d / 1.45, a[0] - b[0] - d / 1.45): s += 10 <= lag < 30; u += 120 <= abs(lag) < 300
    print(y, 'used', len(k), 'seen', s, 'usual in 20 s %.1f' % (u / 18)); seen += s; usual += u / 18
print('all: used', used, 'seen', seen, 'usual %.1f' % usual, 'ratio before the division %.3f' % (seen / usual), '| calls whose number of arrivals does not agree', bad)
