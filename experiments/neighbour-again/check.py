"""Second count of the main shares, written from the words of plan.md with sets and loops, without numpy and without neighbour.py.
  python3 -I check.py PHOTOS FAMILIES
"""
import sys, zipfile, datetime
from xml.dom import pulldom
from collections import defaultdict as dd

def sheet(path):
    z = zipfile.ZipFile(path); words, table = [], []
    text = lambda n, tag: ''.join(c.data for t in n.getElementsByTagName(tag) for c in t.childNodes if c.nodeType == 3)
    for name, tag in (('xl/sharedStrings.xml', 'si'), ('xl/worksheets/sheet1.xml', 'row')):
        ev = pulldom.parse(z.open(name))
        for what, node in ev:
            if what == pulldom.START_ELEMENT and node.tagName == tag:
                ev.expandNode(node)
                if tag == 'si': words.append(text(node, 't')); continue
                r = {}
                for c in node.getElementsByTagName('c'):
                    v = text(c, 'v'); k = c.getAttribute('r').rstrip('0123456789')
                    if v: r[k] = words[int(v)] if c.getAttribute('t') == 's' else v
                table.append(r)
    head = table[0]; return [{head[k]: v for k, v in r.items() if k in head} for r in table[1:]]

rows = sheet(sys.argv[1]); family = {r['ID#']: r['Social Unit'] for r in sheet(sys.argv[2]) if r.get('Social Unit')}; listed = set(family)
date = lambda n: datetime.date(1899, 12, 30)+datetime.timedelta(int(n))
P = []                                                                     # date, hour, whale or None, cluster or None, class letter
for r in rows:
    w = r.get('IDN', '').strip(); P.append((date(r['Date']), float(r['TrueTime'])*24, w if w.isdigit() and int(w) else None, r.get('Cluster'), r.get('Class', '')[:1].upper()))
letters = dd(list)
for d, h, w, c, k in P:
    if w: letters[w, d.year].append(k)
grown = {a for a, v in letters.items() if v.count('C') <= len(v)/2 and v.count('M') <= len(v)/2}
seen = dd(lambda: dd(list))
for d, h, w, c, k in P:
    if w: seen[d][w].append(h)
years = dd(set)
for d, v in seen.items():
    for w in v:
        for l in listed & set(v):
            if w not in listed and any(abs(a-b) <= 2 for a in v[w] for b in v[l]): years[w, family[l]].add(d.year)
for w in {w for w, _ in years}:
    s = sorted(((len(y), f) for (x, f), y in years.items() if x == w), reverse=True)
    if s[0][0] > 1 and (len(s) == 1 or s[1][0] < s[0][0]): family[w] = s[0][1]
groups = dd(list)
for p in P:
    if p[3]: groups[p[0], p[3]].append(p)
clusters = dd(list)
for (d, c), v in groups.items():
    v.sort(key=lambda p: p[1]); last = None
    for p in v:
        if last is None or p[1]-last > 2: clusters[d].append(set())
        last = p[1]
        if p[2] in family and (p[2], d.year) in grown: clusters[d][-1].add(p[2])
there = {d: set().union(*v) for d, v in clusters.items()}
beside = {d: {frozenset((a, b)) for c in v for a in c for b in c if a != b} for d, v in clusters.items()}
mean = lambda v: sum(v)/len(v)
for name, lo, hi in (('days', 1, 14), ('years', 251, 10**6)):
    firsts = {}
    for d in there:
        got = []
        for a in there[d]:
            mates = {b for b in there[d] if b != a and family[b] == family[a]}; near = {b for b in mates if frozenset((a, b)) in beside[d]}; far = mates-near; later = []
            for e in there:
                if lo <= (e-d).days <= hi and a in there[e] and near & there[e] and far & there[e]:
                    later.append([mean([frozenset((a, b)) in beside[e] for b in g & there[e]]) for g in (near, far)])
            if later: got.append((mean([x[0] for x in later]), mean([x[1] for x in later])))
        if got: firsts[d] = got
    n, f = (mean([mean([x[k] for x in v]) for v in firsts.values()]) for k in (0, 1))
    print(f"{name}: cases {sum(map(len, firsts.values()))}, first dates {len(firsts)}, near {100*n:.2f}%, far {100*f:.2f}%, difference {100*(n-f):+.2f}")
