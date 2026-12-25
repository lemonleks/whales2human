"""After the review of 25 December 2026: the odd surveys, single whales, and single surveys left out.
usage: recheck.py FOLDER_WITH_NPZ rows.jsonl noaa_10km_1986_2020.rda"""
import sys, os, json, collections as C, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
from prepare import xyz, chord, atlantic, merge
import rread
HERE = os.path.dirname(os.path.abspath(__file__)); f = lambda c: '%.2f (%.2f-%.2f)' % tuple(c)
LIST = [l.split(' | ') for l in open(os.path.join(HERE, 'atlantic-surveys.txt')).read().splitlines()[1:]]; NAME = {l[0]: l[2] for l in LIST}

rows = [q for q in map(json.loads, open(sys.argv[2])) if q['t'] and len(q['t']) >= 16 and q['lat'] is not None]
for q in rows: q['s'] = (dt.datetime.fromisoformat(q['t']) - dt.datetime(1970, 1, 1)).total_seconds()
rows.sort(key=lambda q: (q['ds'], q['s'], q['id'])); by = C.defaultdict(list); [by[q['ds']].append(q) for q in rows]
print('Steps between two rows of one day, 5 km or more apart, that need more than 30 km/h (2 h at most between the rows)'); jump = {}
for k, v in by.items():
    X = xyz(np.array([q['lat'] for q in v]), np.array([q['lon'] for q in v])); t = np.array([q['s'] for q in v]); km = chord(X[:-1], X[1:]); h = np.diff(t); far = (km >= 5) & (h <= 7200) & (np.diff(t // 86400) == 0)
    jump[k] = int((far & (km / (np.maximum(h, 60) / 3600) > 30)).sum()), int(far.sum())
top = sorted(jump, key=lambda k: -jump[k][0] / max(1, jump[k][1]))
for k in top[:6]: print('  %-60s %d of %d' % (NAME[k], *jump[k]))
odd = [k for k in jump if 'GoMMAPPS' in NAME[k] or NAME[k] == 'AMAPPS Southeast Shipboard Cruise Summer 2016']; print('  all surveys but the four odd ones: %d of %d' % tuple(np.sum([jump[k] for k in jump if k not in odd], 0)))

print('Pairs of surveys with ten or more dates in common: dates, median and largest of the least distance on a date')
days = {k: C.defaultdict(list) for k in by}; [days[q['ds']][q['s'] // 86400].append(xyz(q['lat'], q['lon'])) for q in rows]; K = sorted(by)
for i, a in enumerate(K):
    for b in K[i + 1:]:
        both = sorted(set(days[a]) & set(days[b]))
        if len(both) >= 10: m = [min(chord(p, np.array(days[b][z])).min() for p in days[a][z]) for z in both]; print('  %s + %s: %d dates, %.1f and %.1f km' % (NAME[a], NAME[b], len(both), np.median(m), max(m)))

def score(d, drop=()):
    d = dict(d); names = sorted(by); bad = [names.index(k) for k in drop]; m = ~np.isin(d['cru'], bad); s = ~np.isin(d['scru'], bad)
    for k in ('P', 'w', 'T', 'H', 'day', 'year', 'cru', 'sea', 'Q', 'Q2'): d[k] = d[k][m]
    for k in ('sX', 'sP', 'sT', 'sday', 'syear', 'scru', 'ssea', 'kind', 'son', 'rel', 'dist'): d[k] = d[k][s]
    sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); return len(S['T']), *verdict(count(sea, S, O), np.random.default_rng(7), 1000)
A = dict(np.load(os.path.join(sys.argv[1], 'atlantic.npz'))); find = lambda *w: [k for k in NAME if any(q in NAME[k] for q in w)]
print('Atlantic by the rule of the plan')
for t, drop in (('as planned', []), ('without the second copy of the 2011 cruise', find('NEFSCBoat2011')), ('without the sperm whale cruise of 2000', find('Gomex Sperm Whale Survey 2000')), ('without both', find('NEFSCBoat2011', 'Gomex Sperm Whale Survey 2000')), ('without the four odd surveys', odd), ('without all six', odd + find('NEFSCBoat2011', 'Gomex Sperm Whale Survey 2000'))):
    n, c, V = score(A, drop); print('  %-46s meetings %d | 5-20 %s | over fixed places %s | 20-50 %s | 50-100 %s | near %s, steep %s, separate from %s' % (t, n, f(c['N']), f(c['N/fixed']), f(c['M']), f(c['P']), 'yes' if V['yes'] else 'not yes', V['steep'], V['apart'] or 'none'), flush=True)

print('One survey left out at a time')
for name in ('pacific', 'atlantic'):
    d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S, O = attach(sea, pick(d, 1)), attach(sea, pick(d, 2)); o = count(sea, S, O); nc = len(sea.crus); bad = C.defaultdict(list)
    for q in range(nc):
        c, V = verdict({k: [np.delete(a, q, 0) for a in v] for k, v in o.items()}, np.random.default_rng(8), 1000); lab = str(int(sea.crus[q])) if name == 'pacific' else NAME[K[int(sea.crus[q])]]
        for k, x in (('near not yes', not V['yes']), ('not steep', not V['steep']), ('no wide clump', not V['wide clump']), ('a distance is named', V['apart'])):
            if x: bad[k].append(lab + (' (%d km)' % V['apart'] if k[0] == 'a' else ''))
    print('  %s, %d surveys:' % (name, nc), ' | '.join('%s %d%s' % (k, len(v), ' ' + str(v) if len(v) < 4 else '') for k, v in bad.items()))
    key = S['cru'].astype(np.int64) * 100000 + S['day']; D = C.Counter()
    for i in range(len(key)):
        j = np.flatnonzero(key == key[i]); j = j[(S['T'][j] > S['T'][i]) | ((S['T'][j] == S['T'][i]) & (j > i))]; x = chord(S['X'][i], S['X'][j]); D[key[i]] += int(((x >= 5) & (x < 20)).sum())
    v = sorted(D.values())[::-1]; print('    pairs 5 to 20 km apart: %d on %d days, the five busiest days give %d (%d%%)' % (sum(v), sum(q > 0 for q in v), sum(v[:5]), round(100 * sum(v[:5]) / sum(v))))

print('Whales written in one row'); n = np.array([q['n'] or 0 for q in rows if q['sp'] == 'Physeter macrocephalus']); print('  Atlantic, rows with a number: %d | one whale %d%%, one or two %d%%, five or more %d%%' % ((n > 0).sum(), *(round(100 * x[n > 0].mean()) for x in (n == 1, n <= 2, n >= 5))))
s = rread.load(sys.argv[3])['noaa_10km_1986_2020']['cohorts']['all']['sightings']; g = lambda k: np.array(['' if q is None else q for q in s[k][2]])[s[k][1]] if isinstance(s[k], tuple) else s[k]
m = (g('species') == '046') & (g('OnEffort') == 1); b = g('best')[m]; b = b[b > 0]; b = np.round(b); print('  Pacific, sightings with a best estimate: %d of %d | one whale %d%%, one or two %d%%, five or more %d%%' % (len(b), m.sum(), *(round(100 * x.mean()) for x in (b == 1, b <= 2, b >= 5))))
