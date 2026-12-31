"""Sharp bounds for the synthetic T-5044 census. Python 3.11+, no inputs."""
from collections import deque
from fractions import Fraction as F
import json
import sys

if not __debug__:
    raise RuntimeError('Run without -O')

LIMIT = 8
BUDGETS = range(LIMIT + 1)
MARGIN = F(1, 20)


def reachable(unread_dives, mode, read=(14, 8)):
    """Minimum cost to each (+ dive, + stay, - dive, - stay) table."""
    a, b = read
    dist = {}
    for i in range(unread_dives + 1):
        for j in range(21 - unread_dives):
            t = (a + i, 40 - a + j, b + unread_dives - i, 60 - b - unread_dives - j)
            dist[t] = 0
    queue = deque(dist)
    bits = {'order': (2,), 'dive': (1,), 'both': (1, 2)}[mode]
    while queue:
        t = queue.popleft()
        if dist[t] == LIMIT:
            continue
        for src, number in enumerate(t):
            if number:
                for bit in bits:
                    row = list(t)
                    row[src] -= 1
                    row[src ^ bit] += 1
                    u = tuple(row)
                    if u not in dist:
                        dist[u] = dist[t] + 1
                        queue.append(u)
    return dist


def local(dist):
    """For each size and allowance save endpoints plus attaining tables."""
    best = [{} for _ in BUDGETS]
    for t, cost in dist.items():
        a, d, b, m = t
        n = a + d
        assert sum(t) == 100 and min(t) >= 0 and 0 < n < 100
        rd = F(a, n) - F(b, 100 - n)
        low = F(a - b - n, 100)
        # Maximize all four coordinates. Negate lower endpoints temporarily.
        for cap in range(cost, LIMIT + 1):
            row = best[cap].setdefault(n, [None] * 4)
            for i, x in enumerate((-rd, rd, -low, low + 1)):
                if row[i] is None or x > row[i][0]:
                    row[i] = (x, t)
    return best


def combine(left, right, cap, loose=False):
    """Couple the two contexts before optimizing over their assignment sizes."""
    exact = {}
    for i in ([cap] if loose else range(cap + 1)):
        high = right[cap if loose else cap - i]
        for k, entries in left[i].items():
            if 100 - k not in high:
                continue
            row = exact.setdefault(k, [None] * 4)
            for j, ((x, l), (y, h)) in enumerate(zip(entries, high[100 - k])):
                option = ((x + y) / 2, l, h)
                if row[j] is None or option > row[j]:
                    row[j] = option
    return exact


def bounds(rows):
    cols = list(zip(*rows))
    assert len(cols) == 4
    a, b, c, d = (max(col)[0] for col in cols)
    assert -c <= 0 <= d and -a <= b
    return -a, b, -c, d


def scan():
    result = {}
    examples = []
    for mode in ('both', 'order', 'dive'):
        dist = [reachable(u, mode) for u in (2, 18)]
        for u, tables in zip((2, 18), dist):
            reflected = {(b, m, a, d): cost for (a, d, b, m), cost in tables.items()}
            assert reachable(u, mode, (8, 14)) == reflected
        left, right = map(local, dist)
        for label in (('both', 'loose') if mode == 'both' else (mode,)):
            result[label] = []
            for cap in BUDGETS:
                exact = combine(left, right, cap, label == 'loose')
                # Reflect k <= c into k' >= 100-c by exchanging the two signs.
                mirror = {100-k: [r[1], r[0], r[3], r[2]] for k, r in exact.items()}
                out = []
                for c in range(50, 101):
                    z = bounds([r for k, r in exact.items() if k <= c])
                    lo, hi, al, ah = bounds([r for k, r in mirror.items() if k >= 100-c])
                    assert z == (-hi, -lo, -ah, -al)
                    out.append(z)
                out.append(bounds([exact[50]]))
                result[label].append(out)
                if label == 'both':
                    if cap == 0:
                        assert out[-1][:2] == (F(8, 100), F(16, 100))
                        assert bounds([exact[52]])[0] == F(29, 624)
                    if cap == 1:
                        examples.append(('B=1 c=51', max(r[0] for k, r in exact.items() if k <= 51)))
                    if cap and out[-1][0] <= MARGIN < result[label][cap-1][-1][0]:
                        examples.append((f'B={cap} k=50', exact[50][0]))
    # Allocate half the unread dives and half the unread stays to each order.
    # This zero-cost witness remains admissible for every error allowance.
    for u in (2, 18):
        i = 11 + u//2
        assert reachable(u, 'both', (11, 11))[i, 50-i, i, 50-i] == 0
    return result, examples


def interval(z):
    return ' '.join(f'{float(v*100):9.4f}' for v in z)


if __name__ == '__main__':
    data, witnesses = scan()
    if '--json' in sys.argv:
        print(json.dumps(data, default=str, sort_keys=True, separators=(',', ':')))
    else:
        print('All bounds in percentage points. Last column is largest sufficient c.')
        print('mode   B  pooled RD and ATE                       fixed k=50 RD and ATE                   c')
        for mode, rows in data.items():
            for cap, row in enumerate(rows):
                c = max((i+50 for i, z in enumerate(row[:-1]) if z[0] > MARGIN), default='none')
                print(f'{mode:6} {cap} {interval(row[-2])}  {interval(row[-1])}  {c}')
        for name, (value, l, h) in witnesses:
            print(name, 'minimum', -value, 'L', l, 'H', h)
