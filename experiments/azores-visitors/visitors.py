#!/usr/bin/env python3
"""Off the Azores, are sperm whales met on fewer of the three days after pilot whales or false killer whales turned up? Needs numpy.

  python3 -I visitors.py MONICET_DIR FUTURISMO_DIR count            trips, doubles, arrivals, exclusions, number of trips. Nothing about sperm whales after an arrival
  python3 -I visitors.py MONICET_DIR FUTURISMO_DIR trials N SEED    made-up arrivals on days without a visitor
  python3 -I visitors.py MONICET_DIR FUTURISMO_DIR score            the planned score

Each folder holds event.txt and occurrence.txt of the unpacked archive. Whole days are the unit of time.
"""
import csv, datetime as dt, math, os, sys
from collections import Counter, defaultdict
import numpy as np

W, FREE = 3, 3                          # days looked at before and after; days without the visitor that make an arrival
NEAR, FAR, MIND = 7, 30, 5              # comparison days 7 to 30 days away, at least 5
ZERO = 1.035                            # made-up arrivals without any link see 3.5% more than their comparison days (busy weeks); all expected numbers are raised by it
BAND = .20                              # "no" means: no change by a fifth
SAME_MIN, SAME_KM = 10, 2.0             # one encounter in both tables: within 10 minutes and 2 km
BOOT = 4000
PLACES = ('Sao Miguel', 'Pico and Faial', 'Terceira')
SPERM = ('Physeter',)
KIND = {'pilot or false killer whales': ('Globicephala', 'Pseudorca'), 'pilot whales': ('Globicephala',), 'false killer whales': ('Pseudorca',),
        "Risso's dolphins": ('Grampus',), 'striped dolphins': ('Stenella coeruleoalba',)}
MAIN = 'pilot or false killer whales'
D0, D1 = dt.date(2008, 1, 1).toordinal(), dt.date(2021, 3, 1).toordinal(); N = D1 - D0
MONTH = np.array([(dt.date.fromordinal(D0 + i).year - 2008) * 12 + dt.date.fromordinal(D0 + i).month - 1 for i in range(N)]); YEAR = 2008 + MONTH // 12


def rows(p):
    csv.field_size_limit(10 ** 9)
    with open(p, encoding='utf-8', errors='replace', newline='') as f: yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)


def place(lon): return 0 if lon > -26.4 else 2 if lon > -27.7 else 1
def km(a, b): return 111.2 * math.hypot(b[0] - a[0], (b[1] - a[1]) * math.cos(math.radians(a[0])))
def minute(s): return int(s[11:13]) * 60 + int(s[14:16]) if len(s) >= 16 else None


def trips(folder):
    """{trip number: dict(dates, places, firm, enc=[(minute, (lat, lon), kinds)])}. A trip is the part of eventID before the colon: many Futurismo encounters lack the parent field"""
    kinds, firm, T = defaultdict(set), {}, {}
    for o in rows(os.path.join(folder, 'occurrence.txt')):
        if o['occurrenceStatus'] == 'present': kinds[o['eventID']].add(o['scientificName'])
        firm[o['eventID'].split(':')[0]] = o['recordedBy']
    for e in rows(os.path.join(folder, 'event.txt')):
        t = T.setdefault(e['eventID'].split(':')[0], dict(dates=set(), places=set(), enc=[])); start = e['eventDate'].split('/')[0]
        t['dates'].add(start[:10])
        pos = (float(e['decimalLatitude']), float(e['decimalLongitude'])) if e['decimalLongitude'] else None
        if pos: t['places'].add(place(pos[1]))
        if ':' in e['eventID']: t['enc'].append((minute(start), pos, frozenset(kinds[e['eventID']])))
    for k, t in T.items(): t['firm'] = firm.get(k, '')
    return T


def load(mon, fut, say=False):
    """list over places of dict: n trips per day, and per kind of animal the number of trips that met it"""
    M, F = trips(mon), trips(fut); C = Counter(); byday = defaultdict(list)
    ok = lambda t: len(t['dates']) == 1 and len(t['places']) == 1
    for t in F.values():
        if ok(t): byday[min(t['dates'])].append(t)
    same = lambda a, b: a[0] is not None and b[0] is not None and a[1] and b[1] and abs(a[0] - b[0]) <= SAME_MIN and km(a[1], b[1]) <= SAME_KM
    keep = []
    for name, T in (('MONICET', M), ('Futurismo', F)):
        for t in T.values():
            C[name, 'trips'] += 1
            if not ok(t): C[name, 'two dates or two places, left out'] += 1; continue
            if name == 'MONICET' and t['firm'].startswith('Futurismo'):
                C[name, 'of the firm Futurismo'] += 1
                if any(same(a, b) for u in byday[min(t['dates'])] for a in t['enc'] for b in u['enc']): C[name, 'doubles, left out'] += 1; continue
            C[name, 'kept'] += 1; keep.append(t)
    out = [dict(n=np.zeros(N, int), sperm=np.zeros(N, int), **{k: np.zeros(N, int) for k in KIND}) for _ in PLACES]
    for t in keep:
        o = out[min(t['places'])]; i = dt.date.fromisoformat(min(t['dates'])).toordinal() - D0; names = [s for e in t['enc'] for s in e[2]]
        o['n'][i] += 1; o['sperm'][i] += any(s.startswith(SPERM) for s in names)
        for k, v in KIND.items(): o[k][i] += any(s.startswith(v) for s in names)
    if say:
        for k, v in C.items(): print(f'{k[0]:10s} {k[1]:36s} {v}')
        for p, o in zip(PLACES, out): d = o['n'] > 0; print(f"{p:15s} days with trips {d.sum()}, trips {o['n'].sum()}, share of days with sperm whales {(o['sperm'][d] > 0).mean():.2f}")
    return out


def side(x, back):
    """sum of x over the W days before (back) or after each day"""
    c = np.concatenate([np.zeros(W + 1), np.cumsum(x), np.full(W + 1, x.sum())]); i = np.arange(len(x)) + W + 1      # c[i] = sum of x[:i-W]
    return c[i - 1] - c[i - 1 - W] if back else c[i + W] - c[i]


def arrivals(o, kind, also=None):
    """days on which the kind was met after FREE days without it, and the days that can serve as comparison"""
    v = o[kind] > 0; quiet = side(v, True) == 0; on = o['n'] > 0
    if also is not None: quiet &= (side(o[also] > 0, True) == 0) & ~(o[also] > 0)
    return on & v & quiet, on & ~v & quiet


def group(on, met, back):
    """0 no sperm whale on the W days on that side, 1 on up to half of the days with trips, 2 on more; -1 no trips"""
    d, s = side(on, back), side(met, back)
    return np.where(d == 0, -1, np.where(s == 0, 0, np.where(2 * s <= d, 1, 2)))


def chance(on, m, n, q):
    """effort: share of comparison days with sperm whales for each number of trips a day, 1, 2, ... A number with under 30 such days is joined with the smaller ones next to it"""
    w = np.zeros(len(n)); lo = 1; top = n.max()
    while lo <= top:
        hi = lo
        while hi < top and (((n >= lo) & (n <= hi) & q).sum() < 30 or ((n > hi) & q).sum() < 30): hi += 1
        k = (n >= lo) & (n <= hi); w[k] = m[k & q].mean(); lo = hi + 1
    return np.where(on, w, 0)


def table(S, A, mirror=False, use='days', cut=None, met=None, allv=False, lag=0):
    """one line per arrival: place, day, days looked at, observed, expected, number of comparison days. Second value: why the others fell out.
    use 'days': days with sperm whales; 'trips': share of the trips of a day that met them. cut: per place, days not to be counted. lag: look lag days later"""
    out, why = [], Counter()
    for p, o in enumerate(S):
        on = o['n'] > 0; m = (o['sperm'] > 0) if met is None else met[p]; a, q = A[p]
        y = m.astype(float) if use == 'days' else np.divide(o['sperm'], o['n'], out=np.zeros(N), where=on)
        good = on if cut is None else on & ~cut[p]
        c = chance(on, y, o['n'], q) if use == 'days' else on.astype(float)
        g = group(on, m, not mirror); d, s, e = side(good, mirror), side(np.where(good, y, 0), mirror), side(np.where(good, c, 0), mirror)
        if lag: d, s, e = (np.append(x[lag:], np.zeros(lag)) for x in (d, s, e))
        for i in np.flatnonzero(a):
            why['arrivals'] += 1
            if g[i] < 0: why['no trip in the three days before'] += 1; continue
            if g[i] == 0 and not allv: why['no sperm whale in the three days before'] += 1; continue
            if d[i] == 0: why['no trip in the three days after'] += 1; continue
            j = np.arange(max(0, i - FAR), min(N, i + FAR + 1)); j = j[(abs(j - i) >= NEAR) & q[j] & (d[j] > 0)]
            k = j[g[j] == g[i]]
            if len(k) < MIND and g[i] > 0: k = j[g[j] > 0]
            if len(k) < MIND: why['under 5 comparison days'] += 1; continue
            why['scored'] += 1; out.append((p, i, d[i], s[i], ZERO * e[i] * s[k].sum() / e[k].sum(), len(k)))
    return np.array(out, float).reshape(-1, 6), why


loss = lambda t: 1 - t[:, 3].sum() / t[:, 4].sum() if len(t) else float('nan')


def draw(ts, rng, n):
    """whole calendar months drawn again, all places and all given tables together: n x len(ts) losses"""
    ms = [MONTH[t[:, 1].astype(int)] for t in ts]; u = np.unique(np.concatenate(ms)); w = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), n)
    r = []
    for t, m in zip(ts, ms):
        k = np.searchsorted(u, m); o, e = (np.bincount(k, t[:, c], len(u)) for c in (3, 4)); r.append(1 - (w @ o) / np.maximum(w @ e, 1e-9))
    return np.array(r).T


def judge(S, A, V, rng, n, met=None):
    """the planned rule. V: per place, days on which the visitor was met"""
    t, why = table(S, A, met=met); b, _ = table(S, A, True, met=met); c, _ = table(S, A, met=met, cut=V)
    r = draw([t, b], rng, n); x, mir = loss(t), loss(b); lo, hi = np.percentile(r[:, 0], [2.5, 97.5]); dlo, dhi = np.percentile(r[:, 0] - r[:, 1], [5, 95])
    parts = [loss(t[t[:, 0] != p]) for p in np.unique(t[:, 0]) if (t[:, 0] != p).any()] + [loss(t[YEAR[t[:, 1].astype(int)] != y]) for y in np.unique(YEAR[t[:, 1].astype(int)])]
    def yes(z): return (lo > 0 if z > 0 else hi < 0) and z * x >= .10 and (dlo > 0 if z > 0 else dhi < 0) and min(z * v for v in parts) >= .05 and z * loss(c) >= z * x / 2
    word = 'fewer' if yes(1) else 'more' if yes(-1) else 'no change by a fifth' if lo > -BAND and hi < BAND else 'undecided'
    return dict(word=word, x=x, lo=lo, hi=hi, mir=mir, dlo=dlo, dhi=dhi, parts=(min(parts), max(parts)), cut=loss(c), t=t, b=b, why=why)


def main():
    S = load(sys.argv[1], sys.argv[2], sys.argv[3] == 'count'); cmd = sys.argv[3]; A = {k: [arrivals(o, k, None if k in (MAIN, 'pilot whales', 'false killer whales') else MAIN) for o in S] for k in KIND}
    V = {k: [o[k] > 0 for o in S] for k in KIND}
    if cmd == 'count':
        for k in KIND:
            t, why = table(S, A[k]); i = t[:, 1].astype(int); print(f'\n{k}: days met', *[int(v.sum()) for v in V[k]]); print('  ', dict(why))
            _, w2 = table(S, A[k], True); print('   mirror scored', w2['scored'])
            print('   scored by place', dict(Counter(PLACES[int(p)] for p in t[:, 0])), 'months', len(np.unique(MONTH[i])), 'days looked at', int(t[:, 2].sum()), 'median comparison days', np.median(t[:, 5]))
            print('   by year', dict(sorted(Counter(YEAR[i].tolist()).items())))
            # trips a day after arrivals and at comparison days: effort, not outcome
            e = [dict(n=o['n'], sperm=o['sperm']) for o in S]; r = []
            for p, a, *_ in t:
                p, a = int(p), int(a); o = S[p]; j = np.arange(max(0, a - FAR), min(N, a + FAR + 1)); q = A[k][p][1]; j = j[(abs(j - a) >= NEAR) & q[j]]; s, d = side(o['n'], False), side(o['n'] > 0, False); j = j[d[j] > 0]
                r.append((s[a] / d[a], (s[j] / d[j]).mean(), o['n'][a], o['n'][j].mean(), side(V[k][p], False)[a] / d[a], (side(V[k][p], False)[j] / d[j]).mean()))
            r = np.array(r).mean(0); print(f'   trips a day: after arrivals {r[0]:.2f}, after comparison days {r[1]:.2f}; on the day itself {r[2]:.2f} and {r[3]:.2f}; share of the days after with the visitor {r[4]:.2f} and {r[5]:.2f}')
    if cmd == 'trials': trials(S, A[MAIN], V[MAIN], int(sys.argv[4]), int(sys.argv[5]))
    if cmd == 'score': score(S, A, V)


def trials(S, A, V, n, seed):
    """every real arrival is replaced by a random comparison day of its own (same place, 7 to 30 days away). No outcome after a real arrival is used"""
    met0 = [o['sperm'] > 0 for o in S]; slow = [side3(m, o['n'] > 0) for m, o in zip(met0, S)]
    print(f'{"planted":62s} fewer  more    no  undec | mean loss  sd   mirror | in {n} made-up sets')
    def silence(rng, met, F, whole=0, part=0, first=0, wake=0, thin=0):
        met = [m.copy() for m in met]
        for p, i in F:
            hit = rng.random() < whole; few = rng.random() < thin
            for d in range(1, W + 1):
                if i + d >= N or S[p]['n'][i + d] == 0: continue
                if few: met[p][i + d] = rng.binomial(S[p]['sperm'][i + d], .5) > 0
                if hit and (not first or d <= first): met[p][i + d] = False
                if rng.random() < part: met[p][i + d] = False
                if rng.random() < wake: met[p][i + d] = True
        return met
    R = [('nothing', {}, None), ('found in proportion to the trips of the day', {}, 'trips'), ('visitors come in weeks poor in sperm whales', {}, 'poor'), ('visitors come in weeks rich in sperm whales', {}, 'rich'),
         ('on a fifth of the days after, boats stay with the visitor', dict(stay=.2), None),
         ('15% of the days with sperm whales lost', dict(part=.15), None), ('20% of the days lost', dict(part=.20), None), ('25% of the days lost', dict(part=.25), None), ('33% of the days lost', dict(part=.33), None),
         ('25% of arrivals empty all three days', dict(whole=.25), None), ('33% of arrivals empty all three days', dict(whole=.33), None), ('50% of arrivals empty the first day', dict(whole=.5, first=1), None),
         ('after a third of arrivals half of the trips miss them', dict(thin=1 / 3), None), ('after every arrival half of the trips miss them', dict(thin=1), None),
         ('30% of the days without sperm whales get them', dict(wake=.3), None)]
    for name, plant, how in R:
        rng = np.random.default_rng(seed); words = Counter(); xs = []
        for _ in range(n):
            F, FA, FV = [], [], []
            for p, o in enumerate(S):
                a, q = A[p]; f = np.zeros(N, bool); d = side(o['n'] > 0, False)
                for i in np.flatnonzero(a):
                    j = np.arange(max(0, i - FAR), min(N, i + FAR + 1)); j = j[(abs(j - i) >= NEAR) & q[j]]
                    if not len(j): continue
                    w = np.ones(len(j)) if how is None else o['n'][j].astype(float) if how == 'trips' else (slow[p][j] < np.median(slow[p][j])) * 3 + 1.0 if how == 'poor' else (slow[p][j] > np.median(slow[p][j])) * 3 + 1.0
                    f[rng.choice(j, p=w / w.sum())] = True
                FA.append((f, q & ~f)); F += [(p, i) for i in np.flatnonzero(f)]; FV.append(f.copy())
            met = met0
            if 'stay' in plant:                                           # the visitor is met again and that day's sperm whales are missed
                met = [m.copy() for m in met0]
                for p, i in F:
                    for d in range(1, W + 1):
                        if i + d < N and rng.random() < plant['stay']: FV[p][i + d] = S[p]['n'][i + d] > 0; met[p][i + d] = False
            elif plant: met = silence(rng, met0, F, **plant)
            r = judge(S, FA, FV, rng, 500, met); words[r['word']] += 1; xs.append((r['x'], r['mir']))
        xs = np.array(xs); print(f'{name:62s}' + ''.join(f'{words[w] / n:6.2f}' for w in ('fewer', 'more', 'no change by a fifth', 'undecided')) + f' | {xs[:, 0].mean():+.3f} {xs[:, 0].std():.3f} {xs[:, 1].mean():+.3f}', flush=True)


def side3(m, on, h=10):
    """share of trip days with sperm whales within h days either side"""
    k = np.ones(2 * h + 1); return np.convolve(m, k, 'same') / np.maximum(np.convolve(on, k, 'same'), 1)


def score(S, A, V):
    P = lambda name, t, rng: print(f'  {name:58s} visits {len(t):4d}  expected {t[:, 4].sum():6.1f}  seen {t[:, 3].sum():6.1f}  missing {loss(t):+.3f}  ({", ".join(f"{v:+.3f}" for v in np.percentile(draw([t], rng, BOOT)[:, 0], [2.5, 97.5]))})')
    for k in (MAIN, "Risso's dolphins", 'striped dolphins'):
        rng = np.random.default_rng(1); r = judge(S, A[k], V[k], rng, BOOT); print(f"\n== {k}{' (PLANNED SCORE)' if k == MAIN else ' (for comparison)'}\n  {dict(r['why'])}"); P('after the arrival', r['t'], rng); P('mirror, before the arrival', r['b'], rng)
        print(f"  after minus mirror {r['x'] - r['mir']:+.3f} (90% {r['dlo']:+.3f} to {r['dhi']:+.3f}); without one place or year {r['parts'][0]:+.3f} to {r['parts'][1]:+.3f}; without days on which the visitor was met {r['cut']:+.3f}\n  ANSWER BY THE RULE: {r['word']}")
        if k == MAIN: keep = r['t']
        else: d = draw([keep, r['t']], rng, BOOT); d = d[:, 0] - d[:, 1]; print(f'  main visitors minus these: {loss(keep) - loss(r["t"]):+.3f} (90% {np.percentile(d, 5):+.3f} to {np.percentile(d, 95):+.3f})')
    print('\n== without a verdict'); rng = np.random.default_rng(2)
    P('pilot whales alone', table(S, A['pilot whales'])[0], rng); P('false killer whales alone', table(S, A['false killer whales'])[0], rng)
    P('share of trips, not of days', table(S, A[MAIN], use='trips')[0], rng); t = table(S, A[MAIN], allv=True)[0]; P('all arrivals, with or without sperm whales before', t, rng)
    g = [group(o['n'] > 0, o['sperm'] > 0, True) for o in S]; P('only arrivals without sperm whales before', t[[g[int(p)][int(i)] == 0 for p, i in t[:, :2]]], rng)
    t = keep; P('three days later still (days 4 to 6)', table(S, A[MAIN], lag=3)[0], rng)
    for p, name in enumerate(PLACES):
        if (t[:, 0] == p).any(): P(name, t[t[:, 0] == p], rng)
    y = YEAR[t[:, 1].astype(int)]; print('  by year: seen / expected', '; '.join(f'{q} {t[y == q, 3].sum():.0f}/{t[y == q, 4].sum():.1f}' for q in np.unique(y)))


if __name__ == '__main__': main()
