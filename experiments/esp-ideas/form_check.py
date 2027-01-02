"""Written in review: does the form of 5R1 follow sinking speed or depth inside a dive? Standard library, public files only.
Usage: python3 -I form_check.py S19A.csv retag_context.csv      A dive here = a wearer's 5R1 calls while sinking, without a pause over 10 minutes."""
import csv, math, random, sys
from collections import defaultdict
ctx = {int(r['row']): r for r in csv.DictReader(open(sys.argv[2]))}; T = defaultdict(list)
for k, r in enumerate(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')), 2):
    c = ctx.get(k)
    if r['guy_coda_type'] != '5R1' or not c or c['dual_credit'] != '0' or c['motion'] != 'ok' or float(r['Focal'] or 0) != 1 or float(c['vertical_ms']) <= .2: continue
    g = [float(r[f'ICI{i}']) for i in range(1, 5)]; L = sum(g)
    T[r['Tag']].append((float(r['TsTo']), r['Name'].strip().upper(), float(c['vertical_ms']), float(c['depth_m']) / 100, 100 * math.log(L), 100 * g[0] / L))
D = []
for tag, x in T.items():
    x.sort(); d = [x[0]]
    for a in x[1:]:
        if a[0] - d[-1][0] > 600: D.append(d); d = []
        d.append(a)
    D.append(d)
D = [d for d in D if len(d) >= 4]; print(sum(map(len, D)), '5R1 calls,', len(D), 'dives,', len({d[0][1] for d in D}), 'whales')
def fit(D, a, b):
    N, V = defaultdict(float), defaultdict(float)
    for d in D:
        mx = sum(r[a] for r in d) / len(d)
        for r in d: N[d[0][1]] += (r[a] - mx) * r[b]; V[d[0][1]] += (r[a] - mx) ** 2
    return [(N[w] / V[w], V[w] ** .5) for w in V]
avg = lambda E: sum(e * w for e, w in E) / sum(w for _, w in E); rng = random.Random(2)
for name, a, b, u in (('length on speed', 2, 4, '% per 1 m/s'), ('first gap on speed', 2, 5, 'points per 1 m/s'), ('first gap on depth', 3, 5, 'points per 100 m'), ('length on depth', 3, 4, '% per 100 m')):
    E = fit(D, a, b); B = sorted(avg(rng.choices(E, k=len(E))) for _ in range(5000)); print(f'{name:19s} {avg(E):+.2f} ({B[125]:+.2f} to {B[4874]:+.2f}) {u}')
