"""A second count of the main table, written apart from mates.py (no shared code).  python3 -I recount.py PHOTOS"""
import sys, re, zipfile, itertools
from collections import defaultdict, Counter
def sheet(path):
    z = zipfile.ZipFile(path); raw = z.read('xl/sharedStrings.xml').decode('utf8')
    words = [re.sub('<[^>]+>', '', x) for x in re.findall(r'<si>(.*?)</si>', raw, re.S)]
    body = z.read('xl/worksheets/sheet1.xml').decode('utf8'); head = None
    for row in re.finditer(r'<row [^>]*>(.*?)</row>', body, re.S):
        d = {}
        for c in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row[1], re.S):
            v = re.search(r'<v>(.*?)</v>', c[3] or ''); v = v and v[1]
            if v is not None: d[c[1]] = words[int(v)] if 't="s"' in c[2] else v
        if head is None: head = d
        else: yield {head[k]: v for k, v in d.items() if k in head}
rows = list(sheet(sys.argv[1])); left = re.compile(r'^(F|FF|FFF|EF|RDF|LDF|DORSAL F|DORSAL FLUKE|F - DORSAL SIDE|F- LOB|F - LOB|F - NOPIC)$|NNF|ESCF|ESF|NN\dF|SLOWF')
kind = defaultdict(list); P = []
for r in rows:
    w = (r.get('IDN') or '').strip(); w = w if w.isdigit() and w != '0' else ''; day = int(r['Date']); y = r['Year']
    if w: kind[w, y].append((r.get('Class') or '-')[0].upper())
    if r.get('Cluster'): P.append([day, r['Cluster'], float(r['TrueTime'])*1440, w, y, bool(left.search(r.get('Part') or ''))])
grown = {k for k, v in kind.items() if v.count('C') <= len(v)/2 and v.count('M') <= len(v)/2}
P.sort(key=lambda p: (p[0], p[1], p[2])); n = 0; last = None
for p in P:
    if last is None or last[:2] != p[:2] or p[2]-last[2] > 15: n += 1
    last = p; p.append(n)                                                 # running number of the cluster
runs = defaultdict(list)
for p in sorted((p for p in P if p[3] and (p[3], p[4]) in grown), key=lambda p: (p[0], p[3], p[2])):
    L = runs[p[0], p[3]]
    if not L or p[2]-L[-1][-1][2] > 15: L.append([])
    L[-1].append(p)
dives = defaultdict(list)
for (day, w), L in runs.items():
    for i, v in enumerate(L):
        t = [(p[2], p[6]) for p in v if p[5]]
        if t: nx = L[i+1] if i+1 < len(L) else None; dives[day].append((t[-1][0], t[-1][1], {p[6] for p in v}, w, nx and nx[0][2], nx and {p[6] for p in nx}))
tab = Counter(); votes = defaultdict(list); wide = defaultdict(list)
for day, L in dives.items():
    for a, b in itertools.combinations(L, 2):
        if a[3] == b[3] or abs(a[0]-b[0]) > 5: continue
        k = 'mates' if a[1] == b[1] else 'non-mates'
        if k == 'non-mates' and a[2] & b[2]: continue
        if a[4] is None or b[4] is None:
            c = a if b[4] is None else b
            if c[4] is not None and 25 <= c[4]-c[0] < 90: wide[k, day].append(0)
            continue
        c, e = (a, b) if a[4] <= b[4] else (b, a)
        if not 25 <= c[4]-c[0] < 90: continue
        near = e[4]-c[4] <= 20; z = near and bool(a[5] & b[5]); wide[k, day].append(z)
        if near and 25 <= e[4]-e[0] < 90: votes[k, day].append(z)
for name, V in (('both seen again', votes), ('first seen again', wide)):
    for k in ('mates', 'non-mates'):
        v = [x for (q, _), x in V.items() if q == k]; print(name, k, sum(map(len, v)), 'pairs on', len(v), 'dates, together', sum(map(sum, v)), '| each date one vote %.1f%%' % (100*sum(sum(x)/len(x) for x in v)/len(v)))
