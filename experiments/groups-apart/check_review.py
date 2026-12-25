"""Reviewer's program, written from the text of plan.md. Standard library only, shares no code with apart.py or check.py.
python3 -I check_review.py MONICET_FOLDER
Part 1 recounts the plan. Part 2 holds the reviewer's own questions, chosen after the score."""
import csv, sys, math, random, datetime as dt
from collections import defaultdict, Counter
from statistics import mean
csv.field_size_limit(10**8); folder = sys.argv[1]
def rows(n):
    with open(f'{folder}/{n}.txt', encoding='utf-8', newline='') as f: yield from csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)

# rule 1
firm, word, sperm = defaultdict(set), defaultdict(set), {}
for r in rows('occurrence'):
    if r['scientificName'] == 'Physeter macrocephalus': sperm[r['occurrenceID']] = r['eventID']; firm[r['eventID']].add(r['recordedBy'])
for r in rows('extendedmeasurementorfact'):
    if r['measurementType'] == 'behavior' and r['occurrenceID'] in sperm: word[sperm[r['occurrenceID']]].add(r['measurementValue'])
class Enc: __slots__ = 'id firm when day clock lat lon state trip'.split()
encs, out = [], Counter()
for r in rows('event'):
    i = r['eventID']
    if i not in firm: continue
    if len(word[i]) != 1: out['no single state'] += 1; continue
    if len(firm[i]) != 1: out['several firms'] += 1
    w = dt.datetime.fromisoformat(r['eventDate'].split('/')[0])
    if not 6 <= w.hour <= 21: out['night clock'] += 1; continue
    e = Enc(); e.id, e.firm, e.when, e.day, e.clock = i, min(firm[i]), w, w.toordinal(), w.hour*60+w.minute
    e.lat, e.lon, e.state, e.trip = float(r['decimalLatitude']), float(r['decimalLongitude']), min(word[i]), r['parentEventID']; encs.append(e)
print('rule 1: sperm whale events', len(firm), 'kept', len(encs), dict(out), 'years', min(e.when.year for e in encs), max(e.when.year for e in encs))
def km(a, b):
    f, g = math.radians(a.lat), math.radians(b.lat)
    c = math.sin(f)*math.sin(g)+math.cos(f)*math.cos(g)*math.cos(math.radians(a.lon-b.lon)); return 6371*math.acos(min(1, c))
# rules 2 and 3
by = defaultdict(list)
for e in encs: by[e.day].append(e)
P, twice, bagW, bagF = defaultdict(list), 0, defaultdict(dict), defaultdict(dict)
for v in by.values():
    v.sort(key=lambda e: (e.firm, e.id))
    for i, a in enumerate(v):
        for b in v[i+1:]:
            m = abs(a.when-b.when).total_seconds()/60
            if a.firm == b.firm or m > 120: continue
            d = km(a, b)
            if m <= 3 and d < .1: twice += 1; continue
            y = a.when.year
            if d < 30:
                for x, o in ((a, b), (b, a)): bagW[x.firm, o.firm, y][x.id] = x
                if d < 1: P['same'].append((a, b))
                elif d >= 3 and d >= 3+6*m/60: P['near'].append((a, b))
            elif 100 <= d < 400:
                P['far'].append((a, b))
                for x, o in ((a, b), (b, a)): bagF[x.firm, o.firm, y][x.id] = x
# rule 4
def others(x, o, bag, ok=None):
    """Chance that the firm of x, met with the firm of o on other days, writes the state of o."""
    g = defaultdict(list)
    for z in bag[x.firm, o.firm, x.when.year].values():
        if 8 <= abs(z.day-x.day) <= 60 and abs(z.clock-x.clock) <= 120 and (ok is None or ok(z, x)): g[z.day].append(z.state == o.state)
    return mean(mean(q) for q in g.values()) if len(g) >= 3 else None
def scored(c, ok=None):
    bag, res = bagF if c == 'far' else bagW, []
    for a, b in P[c]:
        p, q = others(a, b, bag, ok), others(b, a, bag, ok)
        if p is not None and q is not None: res.append((a, b, float(a.state == b.state), (p+q)/2))
    return res
# rules 5 and 6
def excess(R, how='date'):
    """[(week, weighted sum, weight)] by date"""
    g = defaultdict(list)
    for a, b, s, e in R: g[a.day].append(s-e)
    return [((d-1)//7, mean(v), 1) if how == 'date' else ((d-1)//7, sum(v), len(v)) for d, v in g.items()]
def rng95(X, n=2000, seed=7):
    w = defaultdict(lambda: [0, 0]); r = random.Random(seed)
    for k, s, m in X: w[k][0] += s; w[k][1] += m
    w = list(w.values()); t = []
    for _ in range(n):
        q = r.choices(w, k=len(w)); t.append(sum(a for a, _ in q)/sum(b for _, b in q))
    t.sort(); return t[int(.025*n)], t[int(.975*n)]
def show(name, R, how='date'):
    if not R: print(f'  {name}: none'); return
    X = excess(R, how); lo, hi = rng95(X); m = sum(s for _, s, _ in X)/sum(k for *_, k in X)
    g = defaultdict(list)
    for a, b, s, e in R: g[a.day].append((s, e))
    al = mean(mean(q[0] for q in v) for v in g.values()); ex = mean(mean(q[1] for q in v) for v in g.values())
    print(f'  {name:62s} {len(R):5d} pairs {len(g):4d} dates {len({x[0] for x in X}):4d} weeks {100*al:6.1f} {100*ex:6.1f} {100*m:+6.2f} ({100*lo:+.1f} to {100*hi:+.1f})')
print('entered twice', twice, {c: len(v) for c, v in P.items()}); S = {c: scored(c) for c in P}
print('main table: alike, expected, excess by date')
for c in ('same', 'near', 'far'): show(c, S[c])
for c in ('same', 'near', 'far'): show(c+', every pair weighs the same', S[c], 'pair')

print('\nA. Units: different encounters and trips behind the scored pairs')
for c in S:
    n = Counter(x.id for q in S[c] for x in q[:2]); print(f'  {c}: {len(n)} encounters, {len({x.trip for q in S[c] for x in q[:2]})} trips, one encounter in up to {max(n.values())} pairs')
print('\nB. Are the crews of the ceiling the crews of the far pairs?')
for c in ('same', 'far'):
    n = defaultdict(set)
    for q in S[c]: n[q[0].firm, q[1].firm].add(q[0].day)
    print(f'  {c}:', ', '.join(f'{a}+{b} {len(v)}' for (a, b), v in sorted(n.items(), key=lambda z: -len(z[1]))))
farp = {(q[0].firm, q[1].firm) for q in S['far']}; farf = {x for q in farp for x in q}
print('  pairs of firms with both classes:', len({(q[0].firm, q[1].firm) for q in S['same']} & farp))
print('\nC. Words of each firm (foraging, travelling, resting, socialising, %)')
for f, n in Counter(e.firm for e in encs).most_common():
    c = Counter(e.state for e in encs if e.firm == f); print(f'  {f:28s} {n:5d}', ' '.join(f'{100*c[k]/n:5.0f}' for k in ('foraging', 'travelling', 'resting', 'socialising')))
print('\nD. The minus at 3 to 30 km. Same pairs, two comparisons: all waters, and within 5 km of each spot')
N5 = scored('near', lambda z, x: km(z, x) < 5); have = {(q[0].id, q[1].id) for q in N5}
show('near, compared within 5 km', N5); show('the SAME pairs, planned comparison', [q for q in S['near'] if (q[0].id, q[1].id) in have]); show('all other near pairs, planned comparison', [q for q in S['near'] if (q[0].id, q[1].id) not in have])
print('\nE. Far, by the number of pairs on the date')
g = Counter(q[0].day for q in S['far'])
for lo, hi in ((1, 3), (4, 10), (11, 25), (26, 999)): show(f'dates with {lo} to {hi} pairs', [q for q in S['far'] if lo <= g[q[0].day] <= hi])
print('   the five dates with most pairs:', [v for _, v in g.most_common(5)])
print('\nF. Far, by pair of firms')
for k, v in Counter((q[0].firm, q[1].firm) for q in S['far']).most_common(6): show(' + '.join(k), [q for q in S['far'] if (q[0].firm, q[1].firm) == k])
print('\nG. Same place, by pair of firms')
for k, v in Counter((q[0].firm, q[1].firm) for q in S['same']).most_common(5): show(' + '.join(k), [q for q in S['same'] if (q[0].firm, q[1].firm) == k])
print('\nH. Is the turn from quiet to busy dates more than luck? Firm lists of a year moved against each other, 200 times')
def turn(R):
    X = excess(R); q = defaultdict(list)
    for (_, m, _), d in zip(X, dict.fromkeys(r[0].day for r in R)): q['few' if g[d] <= 3 else 'many' if g[d] > 10 else 'mid'].append(m)
    al = [m for v in q.values() for m in v]; pw = mean(s-e for *_, s, e in R)
    return 100*mean(q['few']), 100*mean(q['many']), 100*(mean(q['many'])-mean(q['few'])), 100*mean(al), 100*pw
real = turn(S['far']); print('  real: dates with 1 to 3 pairs %+.1f, with over 10 pairs %+.1f, difference %+.1f, all dates %+.1f, all pairs %+.1f' % real)
plan = []                                    # weights of the comparison, so that moved states score fast
for a, b, *_ in S['far']:
    w = []
    for x, o in ((a, b), (b, a)):
        h = defaultdict(list)
        for z in bagF[x.firm, o.firm, x.when.year].values():
            if 8 <= abs(z.day-x.day) <= 60 and abs(z.clock-x.clock) <= 120: h[z.day].append(z)
        w.append([(z, 1/len(h)/len(v)) for v in h.values() for z in v])
    plan.append((a, b, *w))
lists = defaultdict(list)
for e in sorted(encs, key=lambda e: (e.when, e.id)): lists[e.firm, e.when.year].append(e)
r, T = random.Random(11), []
for _ in range(200):
    st = {}
    for v in lists.values():
        k = r.randrange(len(v)) if len(v) < 40 else r.choice((-1, 1))*r.randint(15, min(60, len(v)//2))
        for i, e in enumerate(v): st[e.id] = v[(i+k) % len(v)].state
    T.append(turn([(a, b, float(st[a.id] == st[b.id]), (sum(w for z, w in A if st[z.id] == st[b.id])+sum(w for z, w in B if st[z.id] == st[a.id]))/2) for a, b, A, B in plan]))
for i, n in enumerate(('few pairs', 'many pairs', 'difference', 'all dates', 'all pairs')):
    v = sorted(t[i] for t in T); print(f'  moved, {n:11s}: mean {mean(v):+.1f}, middle 95% {v[5]:+.1f} to {v[194]:+.1f}, as high as real in {sum(x >= real[i] for x in v)} of 200, as low in {sum(x <= real[i] for x in v)}')
print('\nI. What the busy dates may be. A firm\'s day with many meetings against its days with few')
n = Counter((e.firm, e.day) for e in encs)
for lo, hi in ((1, 1), (2, 3), (4, 6), (7, 99)):
    v = [e for e in encs if lo <= n[e.firm, e.day] <= hi]; c = Counter(e.state for e in v)
    print(f'  {lo} to {hi} meetings of one firm that day: {len(v)} meetings, foraging {100*c["foraging"]/len(v):.0f}, travelling {100*c["travelling"]/len(v):.0f}, resting {100*c["resting"]/len(v):.0f}, socialising {100*c["socialising"]/len(v):.0f} %')
many, few = [q for q in S['far'] if g[q[0].day] > 10], [q for q in S['far'] if g[q[0].day] <= 3]
show('far, dates with over 10 pairs', many); show('far, dates with 1 to 3 pairs', few)
for y in (1, 0): show(f'far, over 10 pairs, {"odd" if y else "even"} years', [q for q in many if q[0].when.year % 2 == y])
def size(k): return 0 if k == 1 else 1 if k <= 3 else 2
M = scored('far', lambda z, x: size(n[z.firm, z.day]) == size(n[x.firm, x.day]))
print('  comparison days only with a like number of meetings of that firm (1, 2 to 3, 4 and more):')
show('all far', M); show('all far, every pair weighs the same', M, 'pair')
show('dates with over 10 pairs', [q for q in M if g[q[0].day] > 10]); show('dates with 1 to 3 pairs', [q for q in M if g[q[0].day] <= 3])
kept = {(q[0].id, q[1].id) for q in M}; K = [q for q in S['far'] if (q[0].id, q[1].id) in kept]
print('  the same pairs with the planned comparison:'); show('all far', K); show('all far, every pair weighs the same', K, 'pair')
show('dates with over 10 pairs', [q for q in K if g[q[0].day] > 10])
top = g.most_common(1)[0][0]; show('all pairs the same, without the date with most pairs', [q for q in S['far'] if q[0].day != top], 'pair')
print('  Horta Cetaceos is in', sum('Horta_Cetaceos' in (q[0].firm, q[1].firm) for q in S['far']), 'of', len(S['far']), 'far pairs and', sum('Horta_Cetaceos' in (q[0].firm, q[1].firm) for q in S['same']), 'of', len(S['same']), 'same-place pairs')
print('\nJ. Picos de Aventura on Sao Miguel and on Terceira are one company (data paper, doi 10.3897/BDJ.11.e106991, Table 1)')
own = [q for q in S['far'] if q[0].firm.startswith('Picos') and q[1].firm.startswith('Picos')]
show('far pairs of this company with itself', own); show('far without them', [q for q in S['far'] if q not in own])
