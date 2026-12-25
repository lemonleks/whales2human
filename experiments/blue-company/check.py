"""A second count, written from the text of plan.md and not from comeback.py. No numpy.   python3 -I check.py TABLE.jsonl [made-up seed]"""
import sys, json, math, random
from datetime import date
from collections import defaultdict
rows = []
for text in open(sys.argv[1]):
    r = json.loads(text); la, lo, t = r['decimalLatitude'], r['decimalLongitude'], r['eventDate']
    if not r['organismID'] or la is None: continue
    coarse = round(la*100) % 10 == 0 and round(lo*100) % 10 == 0          # places are given to a hundredth of a degree
    rows.append([r['organismID'], date(int(t[:4]), int(t[5:7]), int(t[8:10])), None if coarse or t[11:16] == '00:00' else int(t[11:13])*60+int(t[14:16]), la, lo])
if len(sys.argv) > 2:                                      # names thrown about at random, to test the program without seeing the answer
    names = [r[0] for r in rows]; random.Random(int(sys.argv[2])).shuffle(names)
    for r, n in zip(rows, names): r[0] = n
def area(la, lo):
    for name, top in (('San Diego', 33.3), ('Channel', 35), ('Big Sur', 36.3), ('Monterey', 37.2), ('Farallones', 39), ('north', 42.5)):
        if 30 <= la < top: return name
    return round(la/3), round(lo/8)
seen, by = defaultdict(set), defaultdict(lambda: defaultdict(list))
for who, day, m, la, lo in rows:
    seen[who].add(day)
    if m is not None: by[day][who].append((m, la, lo))
def km(p, q): return 111.2*math.sqrt((p[1]-q[1])**2+((p[2]-q[2])*math.cos(math.radians((p[1]+q[1])/2)))**2)
def link(P, Q):
    if any(abs(p[0]-q[0]) <= 30 and km(p, q) <= 3 for p in P for q in Q): return 'sighting' if set(P) & set(Q) else 'neighbour'
    if {area(*p[1:]) for p in P} == {area(*q[1:]) for q in Q} and min(km(p, q) for p in P for q in Q) >= 8: return 'far'
def count(lo, hi, sign=1, away=False, near=('sighting', 'neighbour')):
    top = [0., 0.]; under = 0.; n = 0; first = set()
    for day, W in by.items():
        later = {}
        for a in W:
            L = [e for e in seen[a] if lo <= sign*(e-day).days <= hi]
            if away: L = [e for e in L if a in by.get(e, {}) and min(km(p, q) for p in W[a] for q in by[e][a]) >= 8]
            if L: later[a] = L
        for a, L in later.items():
            N, F = [], []
            for b in W:
                k = link(W[a], W[b]) if b != a else None
                if k: (N if k in near else F if k == 'far' else []).append(sum(e in seen[b] for e in L)/len(L))
            if N and F: n += 1; first.add(day); under += 1/len(later); top[0] += sum(N)/len(N)/len(later); top[1] += sum(F)/len(F)/len(later)
    print(f'{n} cases, {len(first)} dates, near {top[0]/under:.4f}, far {top[1]/under:.4f}')
print(len(rows), 'rows', len(seen), 'whales', len({r[1] for r in rows}), 'dates')
for name, lo, hi in (('days', 1, 14), ('years', 251, 99999)):
    for lab, q in (('near', {}), ('one sighting', dict(near=('sighting',))), ('neighbours', dict(near=('neighbour',))), ('A away', dict(away=True)), ('mirror', dict(sign=-1))): print(name, lab, end=': '); count(lo, hi, **q)
