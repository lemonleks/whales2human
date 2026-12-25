"""Second program: plain loops, own geometry, own expectation. Shares only the reader of the .rda file with the first.
Expected here = km searched x one even rate per survey (no sea state, no other years), pieces at the ship, whales at the ship too.
usage: check.py noaa_10km_1986_2020.rda rows.jsonl"""
import sys, os, json, math, random, collections as C, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rread
E = [0, 5, 10, 20, 50, 100, 200]

def km(a, b):
    p, q = math.radians(a[0]), math.radians(b[0]); h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))
def bin_(x): return next((i for i in range(6) if E[i] <= x < E[i + 1]), None)

def pacific(path):
    d = rread.load(path)['noaa_10km_1986_2020']['cohorts']['all']; das, si = d['das'], d['sightings']; days = C.defaultdict(lambda: [[], []])
    n = len(das['Lat']); last = None
    for i in range(n):
        k = (das['Cruise'][i], das['year'][i], das['DateTime'][i] // 86400); p = (das['Lat'][i], das['Lon'][i]); t = das['DateTime'][i]; on = das['OnEffort'][i] == 1
        if last and last[0] == k and on and last[3] and t - last[2] <= 3600:
            x = km(last[1], p)
            if 0 < x <= 40 and x <= max(t - last[2], 60) / 90: days[k][0].append((last[1], p, last[2], t, x))
        last = (k, p, t, on)
    code = si['species']
    for i in range(len(si['Lat'])):
        if code[2][code[1][i]] == '046' and si['OnEffort'][i] == 1:
            days[si['Cruise'][i], si['year'][i], si['DateTime'][i] // 86400][1].append((si['DateTime'][i], (si['Lat'][i], si['Lon'][i])))
    return days
def atlantic(path):
    g = C.defaultdict(list); days = C.defaultdict(lambda: [[], []])
    for l in open(path):
        q = json.loads(l)
        if q['t'] and len(q['t']) >= 16 and q['lat'] is not None: g[q['ds'], 0, q['t'][:10]].append((dt.datetime.fromisoformat(q['t']).timestamp(), q['id'], (q['lat'], q['lon']), q['sp']))
    for k, v in g.items():
        v.sort()
        for a, b in zip(v, v[1:]):
            x = km(a[2], b[2])
            if b[0] - a[0] <= 7200 and 0 < x <= max(b[0] - a[0], 60) / 120: days[k][0].append((a[2], b[2], a[0], b[0], x))
        days[k][1] = [(a[0], a[2]) for a in v if a[3] == 'Physeter macrocephalus']
    return days

for name, days in (('pacific', pacific(sys.argv[1])), ('atlantic', atlantic(sys.argv[2]))):
    L = C.Counter(); M = C.Counter(); Y = C.defaultdict(lambda: [0] * 6); K = C.defaultdict(lambda: [0.] * 6)
    for k, (seg, s) in days.items():
        s.sort(); m = []
        for q in s:
            if not m or km(m[-1][1], q[1]) >= 2: m.append(q)
        L[k[:2]] += sum(x[4] for x in seg); M[k[:2]] += len(m)
        for i, (t, p) in enumerate(m):
            for q in m[i + 1:]:
                b = bin_(km(p, q[1]))
                if b is not None: Y[k[:2]][b] += 1
            for a, z, t0, t1, x in seg:
                if t1 <= t: continue
                c = max(1, math.ceil(x))
                for j in range(c):
                    u = (j + .5) / c
                    if t0 + (t1 - t0) * u <= t: continue
                    b = bin_(km(p, (a[0] + (z[0] - a[0]) * u, a[1] + (z[1] - a[1]) * u)))
                    if b is not None: K[k[:2]][b] += x / c
    S = sorted(L, key=str); y = [sum(Y[s][b] for s in S) for b in range(6)]; km_ = [sum(K[s][b] for s in S) for b in range(6)]
    def rates(draw):
        e = [sum(K[s][b] * M[s] / L[s] for s in draw if L[s]) for b in range(6)]; v = [sum(Y[s][b] for s in draw) for b in range(6)]
        far = v[5] / e[5] if e[5] and v[5] else float('nan'); r = lambda *b: sum(v[i] for i in b) / sum(e[i] for i in b) / far
        return [r(1, 2), r(3), r(4)]
    R = random.Random(1); B = [rates([R.choice(S) for _ in S]) for _ in range(1000)]
    print(name, 'searched km %d, meetings %d' % (sum(L.values()), sum(M.values()))); print('  later meetings by ring', y); print('  km searched later by ring', [round(x) for x in km_]); print('  meetings per 1000 km', [round(1000 * a / b, 1) for a, b in zip(y, km_)])
    for n, v, c in zip(('5-20', '20-50', '50-100'), rates(S), zip(*B)): c = sorted(x for x in c if x == x); print('  %s km over 100-200 km: %.2f (%.2f to %.2f)' % (n, v, c[int(.025 * len(c))], c[int(.975 * len(c))]))
