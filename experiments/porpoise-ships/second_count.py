#!/usr/bin/env python3
"""A second count of the T-2757 score, written from the text of plan.md without the two rule programs. Plain Python, no numpy.   python3 -I second_count.py DATA YEARS"""
import bisect, csv, datetime as dt, os, sys
from collections import defaultdict
F, Y = sys.argv[1], sys.argv[2].split(','); PRE = 'Benhemma-Le_Gall_2021_MMMP_'; rd = lambda n: csv.DictReader(open(os.path.join(F, PRE + n), encoding='latin-1'), delimiter='\t')
E0 = dt.datetime(2017, 1, 1); H = lambda s: int((dt.datetime.strptime(s, '%d/%m/%Y %H:%M') - E0).total_seconds() // 3600)
ship, por, dep, pile = defaultdict(set), defaultdict(dict), defaultdict(dict), set()
for y in Y:
    o = (dt.datetime(int(y), 1, 1) - E0).days * 24; here = set()
    for r in rd(f'Hourly_summary_Buffer_5km_POD_location_{y}.txt'):
        if r['n_boat'] not in ('0', 'NA'): ship[r['Location.ID']].add(o + (int(r['julday']) - 1) * 24 + int(r['hour']) - 1); here.add(r['Location.ID'])
    for r in rd(f'DPM_per_hour_{y}.txt'):
        s = r['Location.ID']
        if s in here and r['Date'] and r['tot_min'] == '60':
            h, d = H(r['Date']), int(r['Deployment.no'])
            if h not in dep[s] or d < dep[s][h]: dep[s][h] = d; por[s][h] = int(r['porposmin'])
    if y != '2018':
        for r in rd({'2017': 'Piling_summary_by_piling_bout_2017.txt', '2019': 'Piling_summary_by_piling_bout_2019-20.txt'}[y]):
            a, b = r.get('start_time') or r.get('sttime'), r.get('end_time') or r.get('endtime')
            if a not in (None, '', 'NA') and b not in (None, '', 'NA'): pile.update(range(H(a), H(b) + 1))
for s in por:                                                                            # deployments without a ship
    by = defaultdict(list)
    for h, d in dep[s].items(): by[d].append(h)
    for d, hh in by.items():
        if not ship[s].intersection(hh):
            for h in hh: del por[s][h]
al = sorted(h for h in set().union(*ship.values())); hole = set(range(al[0]))
for a, b in zip(al, al[1:]):
    if b - a > 24: hole.update(range(a + 1, b))
por = {s: {h: v for h, v in q.items() if h not in hole and h <= al[-1]} for s, q in por.items()}
z = sorted(v for q in por.values() for v in q.values() if v > 0)
def pct(x, p): k = (len(x) - 1) * p; i = int(k); return x[i] + (x[min(i + 1, len(x) - 1)] - x[i]) * (k - i)
c1, c2, md = pct(z, 1 / 3), pct(z, 2 / 3), pct(z, .5); cls = lambda v: bisect.bisect_left([c1, c2], v); cl2 = lambda v: 0 if v <= 0 else 1 + (v > md)
O = Q = n = no = few = 0
for s, q in por.items():
    sh = ship[s]; full = {h for h in q if all(h + j in q for j in range(-4, 5))}; free = {h for h in full if not any(h + j in sh or h + j in pile for j in range(-4, 5))}
    for r in sorted(full):
        if r not in sh or any(r - j in sh for j in (1, 2, 3, 4)) or any(r + j in pile for j in range(-4, 5)): continue
        if q[r - 1] <= 0: no += 1; continue
        cand = [i for k in range(-30, 31) if abs(k) >= 2 for i in (r + 24 * k - 1, r + 24 * k, r + 24 * k + 1) if i in free and q[i - 1] > 0 and cls(q[i - 1]) == cls(q[r - 1])]
        for test in (lambda i: cl2(q[i - 2]) == cl2(q[r - 2]), lambda i: True):
            j = [i for i in cand if test(i)]
            if len({(i - r + 12) // 24 for i in j}) >= 5: n += 1; O += sum(q[r + x] for x in range(1, 5)); Q += sum(q[i + x] for i in j for x in range(1, 5)) / len(j); break
        else: few += 1
print(f'{"+".join(Y)}: scored {n}, no porpoises before {no}, too few days {few}; heard {O}, expected {Q:.0f}, missing {1 - O / Q:+.3f}')
