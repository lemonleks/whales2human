#!/usr/bin/env python3
"""A second program for the planned score, written from plan.md and one rule of visitors.py (trip numbers are also joined
if fewer than 30 days would be left above them). It copies no code from visitors.py and needs no numpy. check_review.py was written from the plan alone.
  python3 -I check.py MONICET_DIR FUTURISMO_DIR"""
import csv, sys
from datetime import date, datetime, timedelta
from math import cos, radians, sqrt
csv.field_size_limit(10 ** 9)
def read(f): return list(csv.DictReader(open(f, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
def group(lon): return 'SM' if lon > -26.4 else ('T' if lon > -27.7 else 'PF')
def trips(d):
    ev, oc, T = read(d + '/event.txt'), read(d + '/occurrence.txt'), {}
    for e in ev:
        T.setdefault(e['eventID'].partition(':')[0], []).append(e)
    seen, firm = {}, {}
    for o in oc:
        seen.setdefault(o['eventID'], []).append(o['scientificName']); firm[o['eventID'].partition(':')[0]] = o['recordedBy']
    for k, es in T.items():
        days = {e['eventDate'][:10] for e in es}; where = {group(float(e['decimalLongitude'])) for e in es if e['decimalLongitude']}
        if len(days) == 1 and len(where) == 1:
            enc = [(datetime.fromisoformat(e['eventDate'].split('/')[0]) if 'T' in e['eventDate'].split('/')[0] else None, float(e['decimalLatitude']), float(e['decimalLongitude'])) for e in es if ':' in e['eventID'] and e['decimalLatitude']]
            yield date.fromisoformat(days.pop()), where.pop(), {s for e in es for s in seen.get(e['eventID'], [])}, enc, firm.get(k, '')
fut, mon = list(trips(sys.argv[2])), list(trips(sys.argv[1]))
def twin(a, b): return a[0] and b[0] and abs((a[0] - b[0]).total_seconds()) <= 600 and 111.2 * sqrt((a[1] - b[1]) ** 2 + ((a[2] - b[2]) * cos(radians(a[1]))) ** 2) <= 2
bydate = {}
for t in fut: bydate.setdefault(t[0], []).append(t)
allt = fut + [t for t in mon if not (t[4].startswith('Futurismo') and any(twin(a, b) for u in bydate.get(t[0], []) for a in t[3] for b in u[3]))]
D = {}
for d, g, s, _, _ in allt:
    c = D.setdefault((g, d), [0, False, False]); c[0] += 1; c[1] |= any(x.startswith('Physeter') for x in s); c[2] |= any(x.startswith(('Globicephala', 'Pseudorca')) for x in s)
one = timedelta(1); near = lambda g, d, ks: [D[g, d + k * one] for k in ks if (g, d + k * one) in D]
for name, bk, ak in (('after', (-3, -2, -1), (1, 2, 3)), ('mirror', (1, 2, 3), (-3, -2, -1))):
    seen = want = n = 0
    for g in ('SM', 'PF', 'T'):
        days = sorted(d for h, d in D if h == g); free = {d for d in days if not any(c[2] for c in near(g, d, (-3, -2, -1)))}
        comp = [d for d in days if d in free and not D[g, d][2]]; num = sorted(D[g, d][0] for d in comp); W = {}; lo = 1; top = max(D[g, d][0] for d in days)
        while lo <= top:
            hi = lo
            while hi < top and (sum(lo <= x <= hi for x in num) < 30 or sum(x > hi for x in num) < 30): hi += 1
            h = [D[g, d][1] for d in comp if lo <= D[g, d][0] <= hi]
            for x in range(lo, hi + 1): W[x] = sum(h) / len(h)
            lo = hi + 1
        def cls(d):
            c = near(g, d, bk)
            return None if not c else 0 if not any(x[1] for x in c) else 1 if sum(x[1] for x in c) / len(c) <= .5 else 2
        k = {d: cls(d) for d in days}; res = {d: (sum(c[1] for c in near(g, d, ak)), sum(W[c[0]] for c in near(g, d, ak))) for d in days}
        for d in days:
            if d not in free or not D[g, d][2] or not k[d] or not near(g, d, ak): continue
            pool = [e for e in comp if 7 <= abs((e - d).days) <= 30 and near(g, e, ak)]; same = [e for e in pool if k[e] == k[d]]
            if len(same) < 5: same = [e for e in pool if k[e]]
            if len(same) < 5: continue
            n += 1; seen += res[d][0]; want += 1.035 * res[d][1] * sum(res[e][0] for e in same) / sum(res[e][1] for e in same)
    print(f'{name}: arrivals {n}, seen {seen}, expected {want:.1f}, missing {1 - seen / want:+.4f}')
