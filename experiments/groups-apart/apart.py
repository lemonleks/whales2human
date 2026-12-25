"""Two crews of different firms meet sperm whales on the same day. Do they write down the same state more often
than the same two firms do on other days of the same season at the same hour?  Rules: plan.md.

  python3 -I apart.py supply  FOLDER            counts only, no agreement is printed
  python3 -I apart.py madeup  FOLDER RUNS SEED  made-up states on the real table of trips
  python3 -I apart.py score   FOLDER [SECOND]   the one score, SECOND = folder of the Futurismo archive for the last side check
FOLDER holds event.txt, occurrence.txt and extendedmeasurementorfact.txt of the MONICET archive."""
import csv, sys, os, math, hashlib, collections as C, datetime as D, itertools as I
import numpy as np
csv.field_size_limit(10**9)
STATES = ('foraging', 'travelling', 'resting', 'socialising')
HOURS = 2.0            # two encounters belong to one pair if they start within two hours
CLOCK = 2.0            # comparison encounters start within two hours of the clock time of the one they replace
NEAR_DAY, FAR_DAY = 8, 60   # comparison days lie 8 to 60 days away, same calendar year
MIN_DATES = 3          # at least three comparison dates on each side
SPREAD, SPEED = 3.0, 6.0    # km, km/h: closer than SPREAD + SPEED x hours may be the same whales
BOOT = 2000
CLASSES = ('same place', '1 to 3 km', 'may be the same', '3 to 10 km', '10 to 30 km', 'near', '30 to 100 km', 'far', 'over 30 km')

def read(path):
    with open(path, encoding='utf-8', errors='replace', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)

def km(a, b):
    return 111.2*math.hypot(b[0]-a[0], (b[1]-a[1])*math.cos(math.radians((a[0]+b[0])/2)))

def load(folder):
    ev = {e['eventID']: e for e in read(os.path.join(folder, 'event.txt'))}
    rows, firm = {}, {}
    for o in read(os.path.join(folder, 'occurrence.txt')):
        if o['scientificName'] == 'Physeter macrocephalus' and o['occurrenceStatus'] == 'present':
            rows[o['occurrenceID']] = o['eventID']; firm[o['eventID']] = o['recordedBy']
    st, sea = C.defaultdict(set), {}
    for m in read(os.path.join(folder, 'extendedmeasurementorfact.txt')):
        i = rows.get(m['occurrenceID'])
        if i is None: continue
        if m['measurementType'] == 'behavior': st[i].add(m['measurementValue'])
        if m['measurementType'] == 'Beaufort wind force' and m['measurementValue'].strip().isdigit(): sea[i] = int(m['measurementValue'])
    out, lost = [], C.Counter()
    for i in sorted(firm):
        e = ev[i]; lost['encounters'] += 1
        if len(st[i]) != 1 or next(iter(st[i])) not in STATES: lost['no single state'] += 1; continue
        if 'T' not in e['eventDate'] or not e['decimalLatitude']: lost['no time or place'] += 1; continue
        t = D.datetime.fromisoformat(e['eventDate'].split('/')[0][:16])
        if not 6 <= t.hour <= 21: lost['clock before 6 or after 21'] += 1; continue
        out.append(dict(id=i, trip=e['parentEventID'], t=t, day=t.date().toordinal(), h=t.hour+t.minute/60,
                        p=(float(e['decimalLatitude']), float(e['decimalLongitude'])), firm=firm[i],
                        s=STATES.index(next(iter(st[i]))), sea=sea.get(i, -1)))
    return out, lost

def classes(k, dt):
    """All classes a pair belongs to. 'near' joins 3 to 10 and 10 to 30 km, 'waters' everything below 30 km."""
    if k < 1: return ('same place', 'waters')
    if k < 3: return ('waters', '1 to 3 km')
    if k < SPREAD + SPEED*dt and k < 30: return ('waters', 'may be the same')
    if k < 10: return ('3 to 10 km', 'near', 'waters')
    if k < 30: return ('10 to 30 km', 'near', 'waters')
    if k < 100: return ('30 to 100 km', 'over 30 km')
    return ('far', 'over 30 km') if k < 400 else ()

def pairs(E):
    by = C.defaultdict(list)
    for n, e in enumerate(E): by[e['day']].append(n)
    P = C.defaultdict(list); doubles = 0
    for d, v in by.items():
        for a, b in I.combinations(v, 2):
            x, y = E[a], E[b]
            if x['firm'] == y['firm']: continue
            if x['firm'] > y['firm']: a, b, x, y = b, a, y, x
            dt = abs((x['t']-y['t']).total_seconds())/3600
            if dt > HOURS: continue
            k = km(x['p'], y['p'])
            if dt <= .05 and k < .1: doubles += 1; continue     # one encounter entered twice
            for c in classes(k, dt): P[c].append((a, b))
    return P, doubles

def compare(E, P, pool, near=NEAR_DAY, far=FAR_DAY, extra=None):
    """For every pair: weights over comparison encounters for its two sides. The comparison encounters
    of b come from the pairs (pool) of the same two firms, 8 to 60 days off, same year."""
    G = C.defaultdict(lambda: (set(), set()))
    for a, b in pool:
        g = G[E[a]['firm'], E[b]['firm'], E[a]['t'].year]; g[0].add(a); g[1].add(b)
    memo, rows, dropped = {}, [], 0
    def side(key, k, pool):
        if (key, k) not in memo:
            e, dates = E[k], C.defaultdict(list)
            for j in pool:
                f = E[j]
                if near <= abs(f['day']-e['day']) <= far and abs(f['h']-e['h']) <= CLOCK and (extra is None or extra(e, f)): dates[f['day']].append(j)
            memo[key, k] = [(j, 1/len(dates)/len(v)) for v in dates.values() for j in v] if len(dates) >= MIN_DATES else None
        return memo[key, k]
    for a, b in P:
        key = (E[a]['firm'], E[b]['firm'], E[a]['t'].year)
        A, B = side(key+(0,), a, G[key][0]), side(key+(1,), b, G[key][1])
        if A is None or B is None: dropped += 1; continue
        rows.append((a, b, A, B))
    return rows, dropped

class Table:
    """Rows of one class made ready, so that any set of states is scored fast."""
    def __init__(s, E, rows):
        s.a = np.array([r[0] for r in rows], int); s.b = np.array([r[1] for r in rows], int); s.n = len(rows)
        s.k, s.j, s.w = [], [], []
        for m in (2, 3):
            s.k.append(np.array([i for i, r in enumerate(rows) for _ in r[m]], int))
            s.j.append(np.array([q[0] for r in rows for q in r[m]], int))
            s.w.append(np.array([q[1] for r in rows for q in r[m]], float))
        day = np.array([E[a]['day'] for a in s.a], int)
        s.days, s.di = np.unique(day, return_inverse=True)
        s.dn = np.bincount(s.di) if s.n else np.zeros(0)
        s.week = (s.days - 1)//7                 # Monday to Sunday
        s.firms = [(E[r[0]]['firm'], E[r[1]]['firm']) for r in rows]
    def each(s, st):
        same = (st[s.a] == st[s.b]).astype(float)
        ea = np.bincount(s.k[0], s.w[0]*(st[s.j[0]] == st[s.b][s.k[0]]), s.n)
        eb = np.bincount(s.k[1], s.w[1]*(st[s.j[1]] == st[s.a][s.k[1]]), s.n)
        return same, (ea+eb)/2
    def daily(s, st):
        same, exp = s.each(st)
        return np.bincount(s.di, same)/s.dn, np.bincount(s.di, exp)/s.dn

def draws(tabs, rng, n):
    """Whole weeks drawn, the same weeks for every class."""
    weeks = np.unique(np.concatenate([t.week for t in tabs])); m = len(weeks)
    W = rng.multinomial(m, np.full(m, 1/m), n)
    return [W[:, np.searchsorted(weeks, t.week)] for t in tabs]

def boot(x, w):
    with np.errstate(all='ignore'): return (w @ x)/w.sum(1)

def ci(v):
    return np.nanpercentile(v, (2.5, 97.5))

LIMIT, BAR = .05, .01     # 'no' needs the high end under 5 points, 'yes' the low end over 1 point
def verdict(top, near, far, gap):
    """Each argument: (value, low, high)."""
    if top[1] <= 0: return 'CREWS DO NOT AGREE EVEN AT ONE PLACE: no answer'
    f = 'SHARED SITUATION' if far[1] > BAR else 'NO SHARED SITUATION OF 5 POINTS' if far[2] < LIMIT and far[2] < top[0]/3 else 'UNDECIDED FAR OFF'
    n = 'SOMETHING LOCAL' if near[1] > 0 and gap[1] > 0 else 'nothing local shown'
    return f + '; ' + n

def judge(T, st, rng, n=BOOT):
    use = ('same place', 'near', 'far')
    d = {c: np.subtract(*T[c].daily(st)) for c in use}
    w = dict(zip(use, draws([T[c] for c in use], rng, n)))
    b = {c: boot(d[c], w[c]) for c in use}
    r = {c: (d[c].mean(), *ci(b[c])) for c in use}
    r['gap'] = (d['near'].mean()-d['far'].mean(), *ci(b['near']-b['far']))
    r['share'] = (d['far'].mean()/d['same place'].mean() if d['same place'].mean() else np.nan, *ci(b['far']/b['same place']))
    return r, verdict(r['same place'], r['near'], r['far'], r['gap'])

def POOL(c): return c if c in ('30 to 100 km', 'far', 'over 30 km') else 'waters'

def prepare(folder):
    E, lost = load(folder); P, doubles = pairs(E); R, drop = {}, {}
    for c in CLASSES: R[c], drop[c] = compare(E, P[c], P[POOL(c)])
    return E, lost, P, doubles, R, drop

def supply(folder):
    for f in ('event.txt', 'occurrence.txt', 'extendedmeasurementorfact.txt'):
        print(f, hashlib.sha256(open(os.path.join(folder, f), 'rb').read()).hexdigest())
    E, lost, P, doubles, R, drop = prepare(folder)
    print(dict(lost), 'kept', len(E), 'dates', len({e['day'] for e in E}), 'doubles between firms left out', doubles)
    for c in CLASSES:
        T = Table(E, R[c])
        print(f"{c:12s} pairs {len(P[c])} on {len({E[a]['day'] for a, b in P[c]})} dates; without comparison {drop[c]}; scored {T.n} pairs, {len(T.days)} dates, {len(set(T.week))} weeks")
        if c in ('near', 'far', 'same place'):
            q = C.defaultdict(set)
            for k, f in enumerate(T.firms): q[f].add(T.di[k])
            print('    ', ', '.join(f'{a} + {b} {len(v)}' for (a, b), v in sorted(q.items(), key=lambda z: -len(z[1]))[:8]))
            print('     years', dict(sorted(C.Counter(D.date.fromordinal(int(d)).year for d in T.days).items())),
                  'months', dict(sorted(C.Counter(D.date.fromordinal(int(d)).month for d in T.days).items())))

# ---------------------------------------------------------------- made-up states on the real table of trips
def island(p):
    return 0 if p[1] > -26.3 else 1 if p[1] > -27.6 else 2

class World:
    """Real dates, hours, places and firms. States are drawn. The habits of a firm in a month are its own
    shares in the table; they are used and never printed."""
    def __init__(s, E):
        s.E = E; s.st = np.array([e['s'] for e in E])
        cnt = C.defaultdict(lambda: np.zeros(4)); yr = C.defaultdict(lambda: np.zeros(4))
        for e in E: cnt[e['firm'], e['t'].year, e['t'].month][e['s']] += 1; yr[e['firm'], e['t'].year][e['s']] += 1
        s.hab = np.array([(lambda y, c: (c+10*y/y.sum())/(c.sum()+10))(yr[e['firm'], e['t'].year]+.5, cnt[e['firm'], e['t'].year, e['t'].month]) for e in E])
        s.all = np.bincount(s.st, minlength=4)/len(E)
        s.order = sorted(range(len(E)), key=lambda k: E[k]['t'])
        # encounters that may show the same whales: under 3 km and two hours from an earlier member
        s.group = np.zeros(len(E), int); by = C.defaultdict(list); g = 0
        for k in s.order:
            e = E[k]
            for j in reversed(by[e['day']]):
                if (e['t']-E[j]['t']).total_seconds() <= 7200 and km(e['p'], E[j]['p']) < 3: s.group[k] = s.group[j]; break
            else: g += 1; s.group[k] = g
            by[e['day']].append(k)
        s.ng = g+1
        s.first = {}
        for k in s.order: s.first.setdefault(s.group[k], k)
        s.rough = np.array([e['sea'] >= 3 for e in E])
        s.firmyear = C.defaultdict(list)
        for k in s.order: s.firmyear[E[k]['firm'], E[k]['t'].year].append(k)
    def rolled(s, rng):
        """The real states, each firm's list of a year moved by its own 15 to 60 encounters: no link between firms is left."""
        st = s.st.copy()
        for v in s.firmyear.values():
            if len(v) >= 40: st[v] = np.roll(s.st[v], int(rng.integers(15, min(60, len(v)//2)+1))*int(rng.choice((-1, 1))))
            else: st[v] = s.st[rng.permutation(v)]
        return st
    def draw(s, rng, sea=0., local=0., lasting=.3, crew=.7, repeat=.4, eyes=0., clock=0.):
        E = s.E; days = np.array([e['day'] for e in E]); d0 = days.min(); nd = days.max()-d0+1
        pick = lambda p: (rng.random(len(p))[:, None] > p.cumsum(1)).sum(1).clip(0, 3)
        base = s.hab.copy()
        if clock:                                   # everybody rests and socialises more after 13 h and in July
            up = np.array([(e['h'] > 13) + (e['t'].month == 7) for e in E])*clock
            base = base*np.exp(np.outer(up, (0, 0, 1, 1))); base /= base.sum(1)[:, None]
        own, habit = pick(base), pick(base)
        day = rng.choice(4, nd, p=s.all); isl = rng.choice(4, (nd, 3), p=s.all)
        for i in range(3):                          # a state that lasts over days at one island group
            keep = rng.random(nd) < .7
            for n in range(1, nd):
                if keep[n]: isl[n, i] = isl[n-1, i]
        near = rng.choice(4, (nd, 3), p=s.all)
        truth = np.zeros(s.ng, int); u = rng.random((s.ng, 3))
        for g, k in s.first.items():
            d, i = days[k]-d0, island(E[k]['p'])
            truth[g] = day[d] if u[g, 0] < sea else near[d, i] if u[g, 1] < local else isl[d, i] if u[g, 2] < lasting else own[k]
        st = np.where(rng.random(len(E)) < crew, truth[s.group], habit)
        r, last = rng.random(len(E)) < repeat, {}
        for k in s.order:                           # a crew repeats what it wrote earlier on the same trip
            if r[k] and E[k]['trip'] in last: st[k] = last[E[k]['trip']]
            last[E[k]['trip']] = st[k]
        if eyes: st = np.where(s.rough & (rng.random(len(E)) < eyes), 1, st)   # on rough days crews write 'travelling'
        return st

WORLDS = (('no link, real lists moved', None), ('no link at all', dict(lasting=0.)), ('no link, state lasts at an island', {}), ('no link, strong clock and July', dict(clock=.7)), ('no link, long lasting states', dict(lasting=.7)),
          ('shared sea-wide .30', dict(sea=.30)), ('shared sea-wide .40', dict(sea=.40)), ('shared sea-wide .50', dict(sea=.50)),
          ('local .5', dict(local=.5)), ('local .7', dict(local=.7)), ('both .4 and .6', dict(sea=.4, local=.6)),
          ('crews agree badly, sea-wide .40', dict(sea=.4, crew=.4)), ('crews agree badly, no link', dict(crew=.4)),
          ('rough days written travelling .3', dict(eyes=.3)), ('rough days all written travelling', dict(eyes=1.)))

def sea_class(e): return -1 if e['sea'] < 0 else int(e['sea'] >= 3)
def same_sea(e, f): return sea_class(e) == sea_class(f)

def madeup(folder, runs, seed):
    E, lost, P, doubles, R, drop = prepare(folder)
    T = {c: Table(E, R[c]) for c in ('same place', 'near', 'far')}
    TS = dict(T, far=Table(E, compare(E, P['far'], P['far'], extra=same_sea)[0]))
    W = World(E); rng = np.random.default_rng(seed)
    print(f'{runs} tables a row. Points = agreement beyond other days. far yes / far no / local yes: share of tables with that verdict')
    print('world                                same place   near    far   sd far | far yes  far no  local yes  no answer | far, same sea: points  yes')
    for name, kw in WORLDS:
        v, z, q = [], C.Counter(), []
        for _ in range(runs):
            st = W.rolled(rng) if kw is None else W.draw(rng, **kw)
            r, w = judge(T, st, rng, 400)
            v.append([r[c][0] for c in ('same place', 'near', 'far')])
            z['yes'] += w.startswith('SHARED'); z['no'] += w.startswith('NO SHARED'); z['loc'] += 'SOMETHING' in w; z['none'] += w.startswith('CREWS')
            d = np.subtract(*TS['far'].daily(st)); lo, hi = ci(boot(d, draws([TS['far']], rng, 400)[0])); q.append((d.mean(), lo > BAR))
        v = 100*np.array(v); q = np.array(q, float)
        print(f"{name:36s} {v[:,0].mean():8.1f} {v[:,1].mean():8.1f} {v[:,2].mean():6.1f} {v[:,2].std():7.2f}  | {100*z['yes']/runs:6.1f} {100*z['no']/runs:7.1f} {100*z['loc']/runs:9.1f} {100*z['none']/runs:10.1f}  | {100*q[:,0].mean():10.1f} {100*q[:,1].mean():8.1f}", flush=True)

# ---------------------------------------------------------------- the score
FUT_DIVE = ('fluke', 'mid-water dive', 'foraging')
def load_second(folder, E):
    """Side check. The firm Futurismo keeps its own table in other words. Two states only: hunting dives seen or
    named (fluke, mid-water dive, foraging) or not. For the MONICET crews: foraging or not."""
    ev = {e['eventID']: e for e in read(os.path.join(folder, 'event.txt'))}; w = C.defaultdict(set); rows = {}
    for o in read(os.path.join(folder, 'occurrence.txt')):
        if o['scientificName'] == 'Physeter macrocephalus': rows[o['occurrenceID']] = o['eventID']
    for m in read(os.path.join(folder, 'extendedmeasurementorfact.txt')):
        if m['occurrenceID'] in rows and m['measurementType'] == 'behavior':
            w[rows[m['occurrenceID']]] |= {x.strip().lower() for x in m['measurementValue'].split('|') if x.strip()}
    out = [dict(e, s=int(e['s'] == 0)) for e in E if not e['firm'].startswith('Futurismo')]
    for i in sorted(w):
        e = ev[i]
        if not w[i] or 'T' not in e['eventDate'] or not e['decimalLatitude']: continue
        t = D.datetime.fromisoformat(e['eventDate'].split('/')[0][:16])
        if not 6 <= t.hour <= 21: continue
        out.append(dict(id=i, trip=e['parentEventID'], t=t, day=t.date().toordinal(), h=t.hour+t.minute/60, p=(float(e['decimalLatitude']), float(e['decimalLongitude'])),
                        firm='Futurismo', s=int(any(x in FUT_DIVE for x in w[i])), sea=-1))
    P, _ = pairs(out)
    return out, {c: [q for q in v if 'Futurismo' in (out[q[0]]['firm'], out[q[1]]['firm'])] for c, v in P.items()}

def row(name, E, rows, st, rng, keep=None):
    if keep is not None: rows = [r for r in rows if keep(r)]
    if not rows: print(f'{name:44s} no pairs'); return
    T = Table(E, rows); o, x = T.daily(st); d = o-x; lo, hi = ci(boot(d, draws([T], rng, BOOT)[0]))
    print(f'{name:44s} {T.n:6d} {len(T.days):5d} {len(set(T.week)):5d} {100*o.mean():7.1f} {100*x.mean():7.1f} {100*d.mean():+7.1f}  {100*lo:+6.1f} to {100*hi:+5.1f}', flush=True)
    return d.mean()

def moved(E, P, lags):
    """First firm on day d, second firm on day d + lag, both from far pairs of the same two firms."""
    G = C.defaultdict(lambda: (set(), set())); out = []
    for a, b in P: g = G[E[a]['firm'], E[b]['firm'], E[a]['t'].year]; g[0].add(a); g[1].add(b)
    for A, B in G.values():
        by = C.defaultdict(list)
        for b in B: by[E[b]['day']].append(b)
        for a in A:
            for l in lags: out += [(a, b) for b in by.get(E[a]['day']+l, ()) if abs(E[a]['h']-E[b]['h']) <= HOURS]
    return sorted(out)

def score(folder, second=None):
    E, lost, P, doubles, R, drop = prepare(folder); st = np.array([e['s'] for e in E]); rng = np.random.default_rng(20261225)
    T = {c: Table(E, R[c]) for c in CLASSES}
    r, w = judge(T, st, rng)
    print('VERDICT:', w)
    for c in ('same place', 'near', 'far', 'gap', 'share'): print(f'  {c:12s}', ' '.join(f'{100*v:+.1f}' for v in r[c]), '%' if c == 'share' else 'points')
    print(f"\n{'':44s}  pairs dates weeks   alike  other   excess  95% range\n{'':44s}                       %   days %   points")
    for c in CLASSES: row(c, E, R[c], st, rng)
    F = R['far']; year = lambda r: E[r[0]]['t'].year; month = lambda r: E[r[0]]['t'].month; two = lambda r: (E[r[0]]['firm'], E[r[1]]['firm'])
    print('\nfar pairs, planned side rows')
    row('comparison days in the same sea class', E, compare(E, P['far'], P['far'], extra=same_sea)[0], st, rng)
    row('comparison days 8 to 30 days off', E, compare(E, P['far'], P['far'], far=30)[0], st, rng)
    row('within one hour', E, F, st, rng, lambda r: abs((E[r[0]]['t']-E[r[1]]['t']).total_seconds()) <= 3600)
    row('resting or socialising against the rest', E, F, (st >= 2).astype(int), rng)
    for k in range(4): row(f'{STATES[k]} or not', E, F, (st == k).astype(int), rng)
    row('odd years', E, F, st, rng, lambda r: year(r) % 2 == 1); row('even years', E, F, st, rng, lambda r: year(r) % 2 == 0)
    for l in ((-7, -6, -5, -4), (-3, -2, -1), (1, 2, 3), (4, 5, 6, 7)):
        q = moved(E, P['far'], l); row(f'second firm {l[0]} to {l[-1]} days later', E, compare(E, q, P['far'])[0], st, rng)
    for name, f in (('month', month), ('two firms', two), ('year', year)):
        d = np.subtract(*T['far'].daily(st)); add = C.Counter()
        same, exp = T['far'].each(st)
        for i, q in enumerate(F): add[f(q)] += (same[i]-exp[i])/T['far'].dn[T['far'].di[i]]
        top = max(add, key=lambda k: add[k]*np.sign(d.mean())); row(f'without the {name} that carries most: {top}'.replace("'", '')[:44], E, F, st, rng, lambda q: f(q) != top)
    if second:
        E2, P2 = load_second(second, E); s2 = np.array([e['s'] for e in E2])
        print('\nthe firm Futurismo (other table) with the others, hunting or not')
        for c in ('same place', '1 to 3 km', 'near', 'far'): row(c, E2, compare(E2, P2[c], P2[POOL(c)])[0], s2, rng)

if __name__ == '__main__':
    if sys.argv[1] == 'supply': supply(sys.argv[2])
    if sys.argv[1] == 'madeup': madeup(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    if sys.argv[1] == 'score': score(*sys.argv[2:4])
