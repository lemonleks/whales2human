"""Reviewer's recount for T-2757, written from plan.md alone, before reading boats.py, after.py or check.py.
Standard library only. Usage: python3 -I second_check.py Hourly_sums.xlsx"""
import random, re, sys, zipfile
from datetime import datetime, timedelta
from xml.etree import ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
rows = {}
for r in ET.fromstring(zipfile.ZipFile(sys.argv[1]).read('xl/worksheets/sheet1.xml')).iter(NS + 'row'):
    if r.get('r') == '1':
        continue
    c = {re.sub(r'\d', '', x.get('r')): x.find(NS + 'v') for x in r.iter(NS + 'c')}
    v = [float(c[k].text) if c.get(k) is not None else None for k in 'ABCDE']
    rows[round(v[0] * 24)] = v[1:]                       # hour number since the spreadsheet epoch
T = sorted(rows)
whale = {t: rows[t][0] for t in T}
boat = {t: rows[t][1] > 0 or rows[t][2] > 0 for t in T}
echo = {t: rows[t][2] > 0 for t in T}
hull = {t: rows[t][3] > 0 for t in T}
date = lambda t: datetime(1899, 12, 30) + timedelta(hours=t)
week = lambda t: date(t).isocalendar()[:2]
month = lambda t: (date(t).year, date(t).month)
W = 4


def q(v, p):                                             # linear quantile
    v = sorted(v); k = (len(v) - 1) * p; i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


pos = [x for x in whale.values() if x > 0]
c1, c2, med = q(pos, 1 / 3), q(pos, 2 / 3), q(pos, .5)
thirds = lambda x: 0 if x == 0 else 1 if x <= c1 else 2 if x <= c2 else 3
halves = lambda x: 0 if x == 0 else 1 if x <= med else 2
full = lambda t: all(t + k in rows for k in range(-W, W + 1))
clean = lambda t: full(t) and not any(hull[t + k] for k in range(-W, W + 1))
begins = [t for t in T if boat[t] and not (t - 1 in rows and boat[t - 1])]
quiet4 = [t for t in T if full(t) and boat[t] and not any(boat[t - k] for k in range(1, W + 1))]
starts = [t for t in quiet4 if clean(t)]
free = {t for t in T if clean(t) and not any(boat[t + k] for k in range(-W, W + 1))}


def rowof(t, s=1, use=None, far=30, need=5, near=2):
    """one start: heard, expected, comparison days. s=-1 turns time round"""
    a, b = whale[t - s], whale[t - 2 * s]
    if a == 0:
        return None
    use = use or [1, 2, 3, 4]
    pool = [u for d in range(near, far + 1) for g in (-1, 1) for o in (-1, 0, 1) if (u := t + g * 24 * d + o) in free
            and thirds(whale[u - s]) == thirds(a)]
    both = [u for u in pool if halves(whale[u - 2 * s]) == halves(b)]
    days = lambda p: {round((u - t) / 24) for u in p}
    p = both if len(days(both)) >= need else pool
    if len(days(p)) < need:
        return None
    return (t, sum(whale[t + s * k] for k in use), sum(sum(whale[u + s * k] for k in use) for u in p) / len(p))


share = lambda R: 1 - sum(r[1] for r in R) / sum(r[2] for r in R)


def boot(R, n=4000, seed=11, other=None):
    rng = random.Random(seed); g = {}
    for i, S in enumerate((R, other or [])):
        for r in S:
            x = g.setdefault(week(r[0]), [0, 0, 0, 0]); x[2 * i] += r[1]; x[2 * i + 1] += r[2]
    g = list(g.values()); out = []
    for _ in range(n):
        s = [sum(z) for z in zip(*(rng.choice(g) for _ in g))]
        out.append(1 - s[0] / s[1] - ((1 - s[2] / s[3]) if other else 0))
    return out


def line(name, R):
    b = boot(R)
    print(f'{name}: {len(R)} starts, {len({week(r[0]) for r in R})} weeks, heard {sum(r[1] for r in R):.0f}, '
          f'expected {sum(r[2] for r in R):.0f}, missing {share(R):+.3f} ({q(b, .025):+.3f} to {q(b, .975):+.3f})')


def main():
    print(f'hours {len(T)}, {date(T[0])} to {date(T[-1])}; whales in {len(pos) / len(T):.3f}; '
          f'boat sound begins {len(begins)}; 4 quiet recorded hours {len(quiet4)}; no hull ultrasound {len(starts)}; comparison hours {len(free)}')
    A = [x for t in starts if (x := rowof(t))]
    print(f'whales before {sum(whale[t - 1] > 0 for t in starts)}, on {len({date(t).date() for t in starts if whale[t - 1] > 0})} days; '
          f'cuts {c1} {c2}, median {med}; hours exactly on the lowest cut {sum(x == c1 for x in pos)}')
    line('PLANNED, +1 to +4', A)
    Q = [x for t in starts if (u := [k for k in (1, 2, 3, 4) if not boat[t + k]]) and (x := rowof(t, use=u))]
    line('quiet hours', Q)
    M = [x for t in starts if (x := rowof(t, -1))]
    line('mirror', M)
    d = boot(A, other=M)
    print(f'difference {share(A) - share(M):+.3f}, 5% point {q(d, .05):+.3f}; smallest without one month '
          f'{min(share([r for r in A if month(r[0]) != m]) for m in {month(r[0]) for r in A}):+.3f}')
    for k in range(0, 5):
        line(f'hour +{k}', [x for t in starts if (x := rowof(t, use=[k]))])


if __name__ == '__main__':
    main()
