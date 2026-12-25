"""Attempts to break the result, all chosen AFTER the score.  python3 -I after.py TABLE goose.py"""
import csv, importlib.util, re, sys
from collections import Counter, defaultdict
import numpy as np
s = importlib.util.spec_from_file_location('goose', sys.argv[2]); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
rows = g.load(sys.argv[1]); ties = g.Ties(rows); rng = np.random.default_rng(3)
raw = list(csv.DictReader(open(sys.argv[1], 'rb').read().decode('utf-8-sig', 'replace').splitlines()))
raw = [{k.strip(): (v or '').strip() for k, v in r.items()} for r in raw]
d = g.records(rows, ties, 'A'); x = np.array([r['x'] for r in d]); y = np.array([r['y'] for r in d])
def tab(q): return g.table(q)
def held(name, extra, q=d):
    yy = np.array([r['y'] for r in q]); D, p, lo, hi = g.test(g.prep(q, 'A', extra), yy, 4000, rng)
    print('  %-58s %3d records %+.3f (%+.3f to %+.3f) p %.4f' % (name, len(q), D, lo, hi, p))

print('1. Which answer did the neighbour give?')
for name, f in (('common only', lambda r, b: b in r['common'] and b not in r['loud']), ('loud only', lambda r, b: b in r['loud'] and b not in r['common']), ('both', lambda r, b: b in r['loud'] and b in r['common']), ('silent', lambda r, b: b not in r['loud'] and b not in r['common'])):
    q = [r for r in d if f(rows[r['dep']], r['bird'])]; print('  %-12s flew %d of %d' % (name, sum(r['y'] for r in q), len(q)))
f1, f0 = x[y == 1].mean(), x[y == 0].mean()
print('2. Listed as answering: %.0f%% of those that flew, %.0f%% of those that stayed. With no link, %.0f%% of the answers of birds that stayed must have gone unnoted' % (100 * f1, 100 * f0, 100 * (1 - f0 / f1)))
print('3. More held equal')
held('as planned', None)
held('+ log of attempt length', np.array([np.log(float(raw[r['dep']]['DurationSec'])) for r in d]))
held('+ log of number of OTHER birds that flew', np.array([np.log1p(len(set(rows[r['dep']]['flew']) - {r['bird']})) for r in d]))
held('+ site', np.array([float(raw[r['dep']]['Location'] == 'Gamepark') for r in d]))
held('+ morning', np.array([float(raw[r['dep']]['Period'] == 'Morning') for r in d]))
print('4. Hidden companions?')
rel = defaultdict(Counter); mate = defaultdict(set)
for r in rows:
    if r['focal'] and r['first']:
        rel[frozenset((r['focal'], r['first']))][r['rel']] += 1
        if r['rel'] in ('Mate', 'Trio'): mate[r['focal']].add(r['first']); mate[r['first']].add(r['focal'])
sure = [r for r in d if rel[frozenset((r['focal'], r['bird']))]['Unrelated'] or (mate[r['bird']] and r['focal'] not in mate[r['bird']])]
print('  neighbour has its own named mate, or table says Unrelated:', len(sure), tab(sure)); held('  same', None, sure)
known = [r for r in d if ties.tie(r['focal'], r['bird'], r['date']) is not None]
print('  flown together on other dates known:', len(known), tab(known), '| mean tie, answered %.2f silent %.2f' % tuple(np.mean([r['tie'] for r in known if r['x'] == k]) for k in (1, 0)))
low = [r for r in known if r['tie'] < .2]; print('  and under a fifth of flocks shared:', len(low), tab(low))
own = [r for r in d if any(ties.close(r['bird'], b, r['date']) for b in rows[r['dep']]['flew'] if b != r['bird'])]
print('  a companion of the NEIGHBOUR flew: %d records, %s' % (len(own), tab(own))); no = [r for r in d if r not in own]; print('  none did: %d records, %s' % (len(no), tab(no)))
print('5. Same neighbour with and without an answer')
by = defaultdict(list)
for r in d: by[r['bird']].append(r)
bt = {b: q for b, q in by.items() if len({r['x'] for r in q}) == 2}
print('  birds with both', len(bt), 'records', sum(map(len, bt.values())), tab([r for q in bt.values() for r in q]))
u = np.array([sum((r['x'] - np.mean([t['x'] for t in q])) * r['y'] for r in q) for q in bt.values()]); w = sum(sum((r['x'] - np.mean([t['x'] for t in q])) ** 2 for r in q) for q in bt.values())
print('  difference within birds %+.2f, birds up %d down %d level %d' % (u.sum() / w, sum(u > 0), sum(u < 0), sum(u == 0)))
print('6. Answers shuffled within the date, 20,000 times')
dt = np.array([r['date'] for r in d]); P, xr, _ = g.prep(d, 'A'); obs = np.sum((y - P @ y) * x); c = 0
for _ in range(20000):
    z = x.copy()
    for k in dict.fromkeys(dt): i = np.where(dt == k)[0]; z[i] = z[rng.permutation(i)]
    c += np.sum((y - P @ y) * z) >= obs - 1e-9
print('  as high in %d' % c)
print('7. One record a departure, or one a date, drawn 2,000 times')
for key in ('dep', 'date', 'bird'):
    q = defaultdict(list)
    for i, r in enumerate(d): q[r[key]].append(i)
    v = []
    for _ in range(2000):
        i = [rng.choice(a) for a in q.values()]; v.append(y[i][x[i] == 1].mean() - y[i][x[i] == 0].mean())
    print('  one a %-5s %2d records, difference %+.2f (middle 95%% %+.2f to %+.2f)' % (key, len(q), np.mean(v), *np.percentile(v, [2.5, 97.5])))
print('8. Nearest neighbours against birds further off, same departures (starter flew, all named)')
deps = {r['dep'] for r in d if r['x']}; nn = {(r['dep'], r['bird']) for r in d}
B = [r for r in g.records(rows, ties, 'B') if rows[r['dep']]['focalflew']]
print('  common call given by: nearest neighbour ', tab([r for r in B if (r['dep'], r['bird']) in nn]))
print('  common call given by: any other bird    ', tab([r for r in B if (r['dep'], r['bird']) not in nn]))
o = [r for r in B if (r['dep'], r['bird']) not in nn and r['dep'] in deps]; print('  the same, only departures whose neighbour answered: %d of %d flew' % (sum(r['y'] for r in o), len(o)))
print('9. Every other bird known to be there (it flew then or later that session), named as caller or not; distance unknown')
W = []
for r in rows:
    if not (r['focal'] and r['heard'] and r['full'] and r['ok'] and r['focalflew']): continue
    later = {b for q in rows if q['session'] == r['session'] and q['id'] > r['id'] for b in q['flew']}
    for b in sorted(later | set(r['flew'])):
        if b == r['focal'] or (r['id'], b) in nn or ties.close(r['focal'], b, r['date']): continue
        W.append(dict(dep=r['id'], date=r['date'], bird=b, x=float(b in r['loud'] or b in r['common']), y=float(b in r['flew'])))
print('  %d records: %s' % (len(W), tab(W)))
print('10. Failed attempts, no companions: ', Counter(('answered' if r['x'] else 'silent') for r in g.every(rows, ties) if not r['close'] and not rows[r['dep']]['ok']))
print('11. The gain by date'); u = []
for k in dict.fromkeys(dt):
    te = dt == k; Z = np.array([[1., r['others'], r['tie']] for r in d]); e = []
    for M in (Z, np.c_[Z, x]): co = np.linalg.lstsq(M[~te], y[~te], rcond=None)[0]; e.append(np.sum((np.clip(M[te] @ co, 0, 1) - y[te]) ** 2))
    u.append((k, e[0] - e[1], int(te.sum())))
print('  ' + '; '.join('%s %+.2f (%d)' % t for t in sorted(u, key=lambda t: t[1])), '| better on %d of %d dates' % (sum(t[1] > 0 for t in u), len(u)))
m = np.array([y[dt != k].mean() for k in dt]); print('  base forecast error %.3f; only the share on other dates %.3f; answer alone %.3f' % tuple(np.mean((f - y) ** 2) for f in (
    np.array([0]) if False else np.clip(np.array([(lambda M, t: M[t] @ np.linalg.lstsq(M[dt != dt[t]], y[dt != dt[t]], rcond=None)[0])(np.array([[1., r['others'], r['tie']] for r in d]), i) for i in range(len(d))]), 0, 1),
    m, np.array([y[(dt != dt[i]) & (x == x[i])].mean() for i in range(len(d))]))))
print('12. Pairs the note of the SAME date calls one pair, family or two unpaired birds, with starter and neighbour in it, taken out')
q = [r for r in d if not (r['y'] and (rows[r['dep']]['unit'] or raw[r['dep']]['Notes'].strip().lower() == '2 unpaired'))]
print('  taken out %d; %s' % (len(d) - len(q), tab(q))); held('  rest', None, q)
print('13. Plain recount: is the neighbour\'s name, as typed or mended, in the typed lists?')
c = Counter()
back = defaultdict(set)
for a, b in g.SPELL.items(): back[b].add(a)
for r in d:
    t = raw[r['dep']]; pat = '|'.join(re.escape(k) for k in sorted({r['bird'], *back[r['bird']]}, key=len, reverse=True)).replace('lauffuss', 'lauffu')
    h = lambda s: bool(re.search(r'(?<![a-z])(' + pat + ')', s.lower())); c[h(t['DepCallsRes'] + ', ' + t['RecCallsRes']), h(t['Fliers'])] += 1
print('  answered and flew %d, answered and stayed %d, silent and flew %d, silent and stayed %d' % (c[True, True], c[True, False], c[False, True], c[False, False]))
# ---- rows 14 and 15 were added on 24 December 2026 after a second agent's review ----
print('14. Without the five neighbours that other columns show to be mate or family (check.py, 2a): did another bird fly that is no companion of the starter?')
KIN = {frozenset(p) for p in (('besenstiel', 'olga'), ('einstein', 'emu'), ('semibear', 'kokosnuss'), ('hedwig', 'sturmwind'))}
K = [r for r in d if frozenset((r['focal'], r['bird'])) not in KIN]; print('  left %d; %s' % (len(K), tab(K)))
def another(r, own):   # own: a companion of the NEIGHBOUR counts as another bird too
    return any(b not in (r['bird'], r['focal']) and frozenset((r['focal'], b)) not in KIN and not ties.close(r['focal'], b, r['date'])
               and (own or not ties.close(r['bird'], b, r['date'])) for b in rows[r['dep']]['flew'])
for own, name in ((True, 'the neighbour\'s own companions counted'), (False, 'the neighbour\'s own companions not counted')):
    for v in (True, False): q = [r for r in K if another(r, own) == v]; print('  %-46s %-4s %d records, %s' % (name, 'yes' if v else 'no', len(q), tab(q)))
    held('  this yes or no held equal', np.array([float(another(r, own)) for r in K]), K)
print('15. A small study: n answering and n silent listeners, all independent, shares as in test A; how often is Fisher\'s two-sided p < .05?')
from math import comb
def fisher(a, b, n):
    w = [comb(n, i) * comb(n, a + b - i) if 0 <= a + b - i <= n else 0 for i in range(n + 1)]; return sum(v for v in w if v <= w[a]) / sum(w)
for n in (5, 6, 7, 10, 13):
    print('  %2d and %2d: %.0f%%' % (n, n, 100 * sum(comb(n, a) * (22 / 28) ** a * (6 / 28) ** (n - a) * comb(n, b) * (5 / 32) ** b * (27 / 32) ** (n - b) for a in range(n + 1) for b in range(n + 1) if fisher(a, b, n) < .05)))
