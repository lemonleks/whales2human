"""Written AFTER the review of 25 December 2026. grunt.py, plan.md, noes.csv and all earlier outputs are kept as they were.
python -I after_review.py INPUTS --whales    the yardstick again, with what the whale tests saw themselves and with few dates or tag pairs taken out
python -I after_review.py INPUTS --tables    who acts in the infant codes, and olive grunts against silent approaches of the same age
python -I after_review.py INPUTS --made-up   made-up.txt with the fault mended (a fixed seed did not fix the pairs' habits)
python -I after_review.py INPUTS --rate      sections 5 and 7 of after.txt with the fault mended, three seeds
python -I after_review.py INPUTS --stays     asked by @DenisSergeevitch: every line only where the other did not give way, and the olive sizes on the yardstick
"""
import collections as C, csv, math, os, re, sys, types, zipfile
import xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = open(os.path.join(HERE, 'grunt.py')).read()
def load(*swaps):
    s = SRC
    for a, b in swaps: assert s.count(a) == 1, a; s = s.replace(a, b)
    m = types.ModuleType('grunt'); m.__file__ = os.path.join(HERE, 'grunt.py'); exec(compile(s, 'grunt.py', 'exec'), m.__dict__); return m
MEND = ('for k in {tuple(x[:2]) for x in t.keys}}', 'for k in sorted({tuple(x[:2]) for x in t.keys})}')   # a set of names has another order in every run
G = load(MEND); root, mode = sys.argv[1:3]

def whales():
    T = list(csv.DictReader(open(os.path.join(HERE, 'whale-tests.csv')))); rows = G.chacma(root); Y = G.ys(rows); t = G.Table(rows)
    for r in T:
        for k in ('units', 'with_cue', 'with_cue_yes', 'without_cue', 'without_cue_yes'): r[k] = int(r[k])
        a, n, b, m = r['with_cue_yes'], r['with_cue'], r['without_cue_yes'], r['without_cue']
        f = (a + b) / (n + m); r['z'] = (a / n - b / m) / math.sqrt(f * (1 - f) * (1 / n + 1 / m))
        o = math.log((a + .5) * (m - b + .5) / ((n - a + .5) * (b + .5))); s = 1.96 * math.sqrt(sum(1 / (v + .5) for v in (a, n - a, b, m - b)))
        r['odds'], r['lo'], r['hi'] = math.exp(o), math.exp(o - s), math.exp(o + s); r['few'] = .5 ** r['units'] > .05
    lines = (('gives way', -1), ('caller', 1))
    for part in ('24', 'more'):
        Q = [r for r in T if r['list'] == part]; sizes = [(r['with_cue'], r['without_cue']) for r in Q]
        rng = np.random.default_rng(G.SEED + 6); own = {}
        for l in ('friendly', 'gives way', 'caller'):              # same order of draws as in grunt.py --thin
            o = G.same_pair(t, Y[l], B=10, R=9)['odds']; own[l] = []
            for r in Q: own[l].append(base_rate(rng, r, o))
        r159 = [base_rate(rng, r, 1.59) for r in Q]
        for l, sign in lines:
            G.SIGN = sign
            for r, v, w in zip(Q, G.thin(rows, Y[l], sizes), own[l]): r[l], r[l + ' own'] = v[0], w
        print(f'\nLIST "{part}", {len(Q)} tests\n| Test | Page | Units | With the cue | Without | Odds seen (95% range, cases as independent) | z | Giving way noticed: draws / own base rate | Caller: draws / own base rate |\n| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |')
        for r in Q: print(f"| {r['test']} | {r['page']} | {r['units']}{' (too few)' if r['few'] else ''} | {r['with_cue_yes']}/{r['with_cue']} | {r['without_cue_yes']}/{r['without_cue']} | x{r['odds']:.2f} ({r['lo']:.2f} to {r['hi']:.2f}) | {r['z']:+.2f}{' *' if abs(r['z']) > 1.645 else ''} | " + ' | '.join(f"{100*r[l]:.0f} / {100*r[l + ' own']:.0f}%" for l, _ in lines) + ' |')
        for l, _ in lines:
            for k, w in ((l, 'by draws'), (l + ' own', 'at the own base rate')):
                q = [r for r in Q if r[k] >= .8]; print(f'{l}, {w}: noticed in 80% or more by {len(q)} of {len(Q)}; with at least five dates, tag pairs or other units {sum(not r["few"] for r in q)}')
        print(f'odds x1.59 at the own base rate: {sum(v >= .8 for v in r159)} of {len(Q)}, median {100*np.median(r159):.0f}%')
        print('fewer than five units, so that no link of any size can reach one-sided .05 when whole units are turned round:', sum(r['few'] for r in Q))
        q = [r for r in Q if abs(r['z']) > 1.645]; print(f'saw a raw difference themselves, one way or the other (|z| above 1.645): {len(q)}, more yeses with the cue in {sum(r["z"] > 0 for r in q)}')
        for r in q: print(f"  {r['page']}: {r['note']}")
        print(f'the range of the odds seen still holds x4.53 in {sum(r["hi"] >= 4.53 for r in Q)}, x0.30 in {sum(r["lo"] <= .30 for r in Q)}, either in {sum(r["hi"] >= 4.53 or r["lo"] <= .30 for r in Q)}')

def base_rate(rng, r, o):                                          # as in grunt.py: cases independent, 20,000 draws, one-sided .05
    n1, n0 = r['with_cue'], r['without_cue']; p0 = max(r['without_cue_yes'], .5) / n0; q = p0 / (1 - p0) * o; p1 = q / (1 + q)
    k1, k0 = rng.binomial(n1, p1, 20000), rng.binomial(n0, p0, 20000); f = (k1 + k0) / (n1 + n0)
    z = (k1 / n1 - k0 / n0) / np.sqrt(np.maximum(f * (1 - f) * (1 / n1 + 1 / n0), 1e-12)); return ((z if o > 1 else -z) > 1.645).mean()

def tables():
    R = list(csv.DictReader(open(G.path(root, G.CH), encoding='latin-1'), delimiter='\t')); baby = lambda v: v != 'OTHER'
    print('chacma, all acts coded BABY, first or second, where only ONE of the two females has a young infant')
    for c in ('BABY_1', 'BABY_2'):
        q = [r for r in R for a in ('firstact', 'nextact') if r[a] == c]
        print(f"  {c}: {sum(baby(r['prtrepro']) and not baby(r['actorrepro']) for r in q)} on the infant of the other, {sum(baby(r['actorrepro']) and not baby(r['prtrepro']) for r in q)} on the infant of the one who came")
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'; z = zipfile.ZipFile(G.path(root, G.OL))
    ss = [''.join(t.text or '' for t in s.iter(ns + 't')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]; out = []
    for r in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(ns + 'row'):
        d = {}
        for c in r:
            v = c.find(ns + 'v')
            if v is not None: d[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
        out.append(d)
    R = [{h: d.get(c, '') for c, h in out[0].items()} for d in out[1:]]; R = [r for r in R if r['actorinfcat'] and r['recipinfcat']]
    sec = lambda k: np.array([float(r[k]) if r[k] else np.nan for r in R]); t1, t2, end = sec('timeact1'), sec('timeact2'), sec('boutdur')
    g = np.array([r['apprcall'] == '1' for r in R]); Y = {'other friendly': np.array([r['act2affil_2'] == '1' or r['act2baby_2'] == '1' for r in R]), 'caller friendly': np.array([r['act2affil_1'] == '1' or r['act2baby_1'] == '1' for r in R])}
    print(f'olive, {len(R)} approaches. Grunts coded at 0 s: {(t1[g] == 0).sum()} of {g.sum()}. Approaches over at 0 s: silent {(end[~g] == 0).sum()} of {(~g).sum()}, with a grunt {(end[g] == 0).sum()} of {g.sum()}')
    v = t2[~g & Y['other friendly']]; print(f'  friendly second act of the other in silent approaches: at 0 s {(v == 0).sum()} of {len(v)}, median {np.nanmedian(v):.0f} s; after a grunt at 0 s {(t2[g & Y["other friendly"]] == 0).sum()} of {(g & Y["other friendly"]).sum()}')
    S = C.defaultdict(list)
    for i, r in enumerate(R): S[r['actor_id'], r['recip_id'], r['actorinfcat'], r['recipinfcat'], r['rankdiffcat']].append(i)
    for nm, y in Y.items():
        for aged in (False, True):
            n = a = b = 0
            for v in S.values():
                v = np.array(v); s = v[~g[v]]
                for i in v[g[v]]:                                  # aged: silent approaches still going on, and without a second act, when this grunt fell
                    k = s[~(end[s] < t1[i]) & ~(t2[s] < t1[i])] if aged else s
                    if len(k): n += 1; a += y[k].mean(); b += y[i]
            a, b = a / n, b / n; print(f'  {nm}, {"silent approaches of the same age" if aged else "all silent approaches"} of the same situation: {100*a:.2f}% without, {100*b:.2f}% with, odds x{b/(1-b)/(a/(1-a)):.2f}, {n} grunts')

def rate():
    low = load(MEND, ('fr = L(.02,', 'fr = L(.0065,')); t = G.Table(G.chacma(root)); real = G.same_pair(t, G.ys(G.chacma(root))['friendly'], B=10, R=9)['odds']
    for f in (1., 1.5, 2., 3.):
        for seed in (7, 8, 9):
            s, od, u = [], [], []
            for i in range(200):
                g, y = low.made_up(t, np.random.default_rng([seed, i]), f=f); d = G.same_pair(t, y['friendly'], g, B=400, R=999); e = G.same_pair(t, y['friendly'], g, B=400, R=999, keep=y['gives way'] == 0)
                s.append(G.shown(d) and G.shown(e) and d['D'] * e['D'] > 0); od.append(d['odds'])
                if i < 20: u.append(G.gain(t, y['friendly'], g, B=0)['gain'])
            print(f'steady pace, friendly acts x{f}, seed {seed}: SHOWN {100*np.mean(s):.1f}% of 200, odds x{np.median(od):.2f}, as low as the real x{real:.2f} in {100*np.mean(np.array(od) <= real):.1f}%; error taken off in 20 of them {100*np.mean(u):+.2f}% ({100*min(u):+.2f} to {100*max(u):+.2f})', flush=True)

def stays():
    T = list(csv.DictReader(open(os.path.join(HERE, 'whale-tests.csv'))))
    for r in T:
        for k in ('units', 'with_cue', 'without_cue', 'without_cue_yes'): r[k] = int(r[k])
    print('1. made-up chacma approaches without any link of the grunt, 200 tables a row: odds of the caller\'s friendly act with a grunt, same pair and situation')
    M = load(MEND, ("'gives way': (first == 1).astype(int)}", "'gives way': (first == 1).astype(int), 'caller': (first == 2).astype(int)}")); allrows = G.chacma(root); t = G.Table(allrows)
    for nm, kw in (('steady pace', {}), ('giving way early', dict(early=True))):
        o, e = [], []
        for i in range(200):
            g, y = M.made_up(t, np.random.default_rng([11, i]), **kw); o.append(G.same_pair(t, y['caller'], g, B=2, R=9)['odds']); e.append(G.same_pair(t, y['caller'], g, B=2, R=9, keep=y['gives way'] == 0)['odds'])
        print(f'  {nm}: all approaches x{np.median(o):.2f} ({np.percentile(o, 2.5):.2f} to {np.percentile(o, 97.5):.2f}), only where the other did not give way x{np.median(e):.2f} ({np.percentile(e, 2.5):.2f} to {np.percentile(e, 97.5):.2f})')
    print('2. real chacma approaches')
    size = {}
    for nm, rows in (('all approaches', allrows), ('only where the other did not give way', [r for r in allrows if not r['next'][1]])):
        Y = G.ys(rows); t = G.Table(rows)
        for l in ('friendly', 'caller'):
            d, q = G.same_pair(t, Y[l]), G.gain(t, Y[l]); size[nm, l] = d['odds']
            print(f"  {nm}, {l}: {len(rows)} approaches, {t.g.sum()} with a grunt; same pair and situation {100*d['silent']:.1f} to {100*d['grunt']:.1f}%, {100*d['D']:+.2f} points ({100*d['lo']:+.2f} to {100*d['hi']:+.2f}), p {d['p']:.4f}, odds x{d['odds']:.2f}, {d['strata']} situations, {d['rows']} rows; unseen pairs {100*q['gain']:+.2f}% ({100*q['ci'][0]:+.2f} to {100*q['ci'][1]:+.2f})", flush=True)
        G.SIGN = 1
        for part in ('24', 'more'):
            Q = [r for r in T if r['list'] == part]; v = [x[0] for x in G.thin(rows, Y['caller'], [(r['with_cue'], r['without_cue']) for r in Q])]
            print(f"  {nm}, caller, by draws: noticed in 80% or more by {sum(x >= .8 for x in v)} of {len(Q)}, with at least five units {sum(x >= .8 and r['units'] >= 5 for x, r in zip(v, Q))}")
    print('3. sizes on the yardstick, at the own base rate of each whale test')
    for nm, o in (('olive listener, as published', 1.59), ('olive listener, same pair, rows of the paper', 1.73), ('olive listener, same pair, all rows (table inflates it)', 2.89),
                  ('chacma caller, the other did not give way', size['only where the other did not give way', 'caller']), ('chacma caller, all approaches', size['all approaches', 'caller'])):
        for part in ('24', 'more'):
            Q = [r for r in T if r['list'] == part]; rng = np.random.default_rng(17); v = [base_rate(rng, r, o) for r in Q]
            print(f'  {nm}, x{o:.2f}: {sum(x >= .8 for x in v)} of {len(Q)}, with at least five units {sum(x >= .8 and r["units"] >= 5 for x, r in zip(v, Q))}, median {100*np.median(v):.0f}%')

if mode == '--stays': stays()
if mode == '--whales': whales()
if mode == '--tables': tables()
if mode == '--made-up': G.trials(G.Table(G.chacma(root)), 200)
if mode == '--rate': rate()
