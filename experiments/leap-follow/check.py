"""Second count of the planned test, written from the text of plan.md, whole seconds instead of a 10 s grid, no numpy, no shared code.
python3 -I check.py DATA.csv"""
import csv, sys, math, bisect, collections
rows = list(csv.reader(open(sys.argv[1], encoding='latin-1', newline=''))); G = {}
for x in rows[1:]:
    h, m, s = map(int, x[22].split(':')); t = 3600 * h + 60 * m + s; b = x[24].strip().lower()
    g = G.setdefault(x[5], dict(day=x[1], all=[], loud=[], fix=[]))
    g['all'].append(t)
    if b in ('breach', 'half.breach', 'inverted.fluke.s', 'inverted.pec.sla', 'inverted.bilater') or 'slap' in b or 'throw' in b: g['loud'].append(t)
    if x[37] not in ('', 'NA'): g['fix'].append((t, float(x[37]), float(x[38])))
for g in G.values():
    g['all'].sort(); g['loud'].sort(); g['fix'].sort(key=lambda q: q[0]); g['ft'] = [q[0] for q in g['fix']]
    g['holes'] = [(a, b) for a, b in zip(g['all'], g['all'][1:]) if b - a > 1200]
def watched(g, a, b): return g['all'][0] <= a and b <= g['all'][-1] and not any(a < y and b > x for x, y in g['holes'])
def quiet(g, a, b): return bisect.bisect_left(g['loud'], a) == bisect.bisect_left(g['loud'], b)          # none in [a, b)
def place(g, t):
    f, T = g['fix'], g['ft']; i = bisect.bisect_left(T, t); c = [f[j] for j in (i - 1, i) if 0 <= j < len(f)]
    if not c or min(abs(q[0] - t) for q in c) > 600: return None
    if len(c) == 1 or c[0][0] == c[1][0] or c[1][0] == t: return c[-1][1:]
    u = (t - c[0][0]) / (c[1][0] - c[0][0]); return tuple(c[0][k] + u * (c[1][k] - c[0][k]) for k in (1, 2))
def km(a, b, t):
    p, q = place(a, t), place(b, t)
    return None if p is None or q is None else 111.2 * math.hypot(p[0] - q[0], (p[1] - q[1]) * math.cos(math.radians(26.45)))
names = sorted(G); D = {}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        A, B = G[a], G[b]
        if A['day'] != B['day']: continue
        d = [km(A, B, t) for t in range(max(A['all'][0], B['all'][0]), min(A['all'][-1], B['all'][-1]) + 1, 10) if watched(A, t, t) and watched(B, t, t)]
        d = sorted(q for q in d if q is not None)
        if len(d) >= 60: D[a, b] = d[0], d[len(d) // 2]
drop = {min(p, key=lambda n: len(G[n]['all'])) for p, d in D.items() if d[1] < .5}
pairs = [p for p, d in D.items() if d[0] >= 1 and not drop & set(p)]
near = collections.defaultdict(list); [(near[a].append(b), near[b].append(a)) for a, b in pairs]
day = collections.defaultdict(lambda: [0, 0., 0])
for a in near:
    A = G[a]
    for i, t in enumerate(A['loud']):
        if (i and t - A['loud'][i - 1] < 600) or not watched(A, t - 600, t): continue
        for b in near[a]:
            B = G[b]; d = km(A, B, t); ok = lambda s: watched(B, s - 600, s + 600) and quiet(B, s - 600, s)
            if d is None or not 1 <= d < 10 or not ok(t): continue
            c = [s for m in range(20, 46) for s in (t - 60 * m, t + 60 * m) if ok(s)]
            if len(c) < 10: continue
            e = day[A['day']]; e[0] += not quiet(B, t, t + 601); e[1] += sum(not quiet(B, s, s + 601) for s in c) / len(c); e[2] += 1
o, e, n = (sum(v[k] for v in day.values()) for k in range(3))
print(f'groups {len(G) - len(drop)}, pairs {len(pairs)}, chances {n} on {len(day)} days: started {o} ({o/n:.3f}), expected {e:.1f} ({e/n:.3f}), extra {(o-e)/n:+.3f}')
