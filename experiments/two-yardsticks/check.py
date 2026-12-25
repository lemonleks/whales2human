"""A second count, written from the text of plan.md and not from comeback.py. No numpy.   python3 -I check.py TABLE.jsonl KIND [made-up seed]"""
import sys, json, datetime, math, random
from collections import defaultdict
path, kind = sys.argv[1:3]; seen, spots, photos = defaultdict(set), defaultdict(set), []
def area(la, lo):
    if kind == 'humpback':
        ice = 65 <= la <= 67.5
        return 1 if ice and -20 <= lo < -16 else 2 if ice and -25 <= lo < -20 else 3 if 66 <= la <= 71 and 25 <= lo <= 42 else 4 if la >= 74 and 5 <= lo <= 35 else ('block', round(la/3), round(lo/8))
    for name, border in (('Baja', 31), ('south California', 35.4), ('Monterey', 38.5), ('outer', 47)):
        if la < border: return name
    if la < 49.6 and lo > -125: return 'Salish'
    if lo > -140 and 54.5 <= la < 60: return 'south' if la < 57.2 else 'north'
    return 'Kenai' if 58 <= la < 62 and -154 <= lo < -146 else ('block', round(la/2), round(lo/3))
rows = []
for text in open(path):
    row = json.loads(text); note = row['occurrenceRemarks'] or ''; cut = note.find('"organism_id":"')
    who = note[cut+15:note.index('"', cut+15)] if cut >= 0 else ''
    if who in ('', '(unknown)') or row['decimalLatitude'] is None: continue
    rows.append([who, datetime.date(*map(int, row['eventDate'][:10].split('-'))), row['eventDate'][11:19], row['decimalLatitude'], row['decimalLongitude']])
if len(sys.argv) > 3:                                      # names thrown about at random, to test the program without seeing the answer
    names = [r[0] for r in rows]; random.Random(int(sys.argv[3])).shuffle(names)
    for r, n in zip(rows, names): r[0] = n
for who, day, clock, la, lo in rows: seen[who].add(day); spots[la, lo].add(day)
by = defaultdict(lambda: defaultdict(list))
for who, day, clock, la, lo in rows:
    if clock and len(spots[la, lo]) == 1:
        t = [int(x) for x in clock.split(':')]; by[day][who].append((t[0]*60+t[1]+(t[2]/60 if len(t) > 2 else 0), la, lo, area(la, lo)))
def km(p, q): return 111.2*math.sqrt((p[1]-q[1])**2+((p[2]-q[2])*math.cos(math.radians((p[1]+q[1])/2)))**2)
def link(P, Q):
    if any(abs(p[0]-q[0]) <= 30+1e-9 and km(p, q) <= 3 for p in P for q in Q): return 'near'
    if {p[3] for p in P} == {q[3] for q in Q} and min(km(p, q) for p in P for q in Q) >= 8: return 'far'
def count(lo, hi, sign, away=False):
    top = {'near': 0., 'far': 0.}; under = 0.; n = 0; first = set()
    for day, W in by.items():
        later = {}
        for a in W:
            L = [e for e in seen[a] if lo <= sign*(e-day).days <= hi]
            if away: L = [e for e in L if a in by.get(e, {}) and min(km(p, q) for p in W[a] for q in by[e][a]) >= 8]
            if L: later[a] = L
        for a, L in later.items():
            G = defaultdict(list)
            for b in W:
                if b != a: G[link(W[a], W[b])].append(sum(e in seen[b] for e in L)/len(L))
            if G['near'] and G['far']:
                n += 1; first.add(day); under += 1/len(later)
                for k in top: top[k] += sum(G[k])/len(G[k])/len(later)
    print(f'{n} cases, {len(first)} dates, near {top["near"]/under:.4f}, far {top["far"]/under:.4f}')
print(kind, len(rows), 'named rows', len(seen), 'animals', len({r[1] for r in rows}), 'dates')
for name, lo, hi in (('days', 1, 14), ('years', 251, 99999)):
    for lab, sg, aw in (('later', 1, False), ('later, A away', 1, True), ('earlier', -1, False)): print(name, lab, end=': '); count(lo, hi, sg, aw)
