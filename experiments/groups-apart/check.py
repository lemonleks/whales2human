"""Second program for the three main numbers, written from plan.md. Shares no code with apart.py.
python3 -I check.py FOLDER"""
import sys, datetime, math
from collections import defaultdict
F = sys.argv[1]
def table(name):
    with open(F+'/'+name, encoding='utf-8') as f:
        head = f.readline().rstrip('\n').split('\t')
        for line in f: yield dict(zip(head, line.rstrip('\n').split('\t')))
whale = {}                                   # event -> (firm, occurrence ids)
for r in table('occurrence.txt'):
    if r['scientificName'] == 'Physeter macrocephalus': whale.setdefault(r['eventID'], (r['recordedBy'], set()))[1].add(r['occurrenceID'])
said = defaultdict(set)
for r in table('extendedmeasurementorfact.txt'):
    if r['measurementType'] == 'behavior': said[r['occurrenceID']].add(r['measurementValue'])
enc = defaultdict(list)                      # date -> encounters
for r in table('event.txt'):
    if r['eventID'] in whale:
        firm, ids = whale[r['eventID']]; w = set().union(*(said[i] for i in ids))
        if len(w) != 1: continue
        t = datetime.datetime.strptime(r['eventDate'].split('/')[0], '%Y-%m-%dT%H:%M')
        if t.hour < 6 or t.hour > 21: continue
        enc[t.date()].append((firm, t, float(r['decimalLatitude']), float(r['decimalLongitude']), w.pop(), r['eventID']))
def dist(a, b):                              # great circle, not the flat formula of apart.py
    p, q = math.radians(a[2]), math.radians(b[2]); dl = math.radians(a[3]-b[3])
    return 6371*2*math.asin(math.sqrt(math.sin((p-q)/2)**2+math.cos(p)*math.cos(q)*math.sin(dl/2)**2))
kind = {'same': [], 'near': [], 'far': []}; pool = {'waters': defaultdict(set), 'far': defaultdict(set)}
for d, v in enc.items():
    for x in v:
        for y in v:
            if x[0] >= y[0]: continue
            m = abs((x[1]-y[1]).total_seconds())/60; k = dist(x, y)
            if m > 120 or (m <= 3 and k < .1): continue
            if k < 30:
                pool['waters'][x[0], y[0], d.year, 0].add(x); pool['waters'][x[0], y[0], d.year, 1].add(y)
                if k < 1: kind['same'].append((x, y))
                elif k >= 3 and k >= 3+6*m/60: kind['near'].append((x, y))
            elif 100 <= k < 400:
                pool['far'][x[0], y[0], d.year, 0].add(x); pool['far'][x[0], y[0], d.year, 1].add(y); kind['far'].append((x, y))
def others(e, state, bag):
    day = defaultdict(list)
    for o in bag:
        if 8 <= abs((o[1].date()-e[1].date()).days) <= 60 and abs(o[1].hour*60+o[1].minute-e[1].hour*60-e[1].minute) <= 120: day[o[1].date()].append(o[4] == state)
    return sum(sum(v)/len(v) for v in day.values())/len(day) if len(day) >= 3 else None
for name, v in kind.items():
    p = pool['far' if name == 'far' else 'waters']; out = defaultdict(list)
    for x, y in v:
        k = (x[0], y[0], x[1].year); a, b = others(x, y[4], p[k+(0,)]), others(y, x[4], p[k+(1,)])
        if a is not None and b is not None: out[x[1].date()].append((x[4] == y[4])-(a+b)/2)
    print(f'{name:5s} {sum(map(len, out.values()))} pairs, {len(out)} dates, excess {100*sum(sum(q)/len(q) for q in out.values())/len(out):+.2f} points')
