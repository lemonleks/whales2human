#!/usr/bin/env python3
"""Checks asked for in review of 24 December 2026: encounters, calls listed by two tags, ratios without a link, unusable overlaps.
python3 -I units.py MOESM1.csv DCLDE_FOLDER [runs]"""
import collections, csv, datetime as dt, glob, importlib.util, os, re, sys
import numpy as np
spec = importlib.util.spec_from_file_location('overlap', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlap.py'))
o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
rng = np.random.default_rng(2747)
I, R = o.Table(o.iceland(sys.argv[1])), o.Table(o.residents(sys.argv[2])); runs = int(sys.argv[3]) if len(sys.argv) > 3 else 200

# Tags of the paper's Table 1 in its order: name (year, day of the year), calls found. The supplement keeps only the calls with a type.
TAGS = [x.split(':') for x in ('09_194a:655 09_200a:1751 09_201a:344 09_209a:17 13_068a:64 13_071a:14 13_072a:166 14_048a:28 21_175a:220 21_182a:134 21_183a:1267 '
        '21_184a:683 21_186a:592 21_188a:24 21_189a:93 21_199a:182 21_202b:211 22_166a:336 22_170a:402 22_171a:472 22_195a:377 22_228a:13').split()]
TWO = {7: 2, 9: 2, 11: 2}      # blocks that must hold two tags for the sizes to fit
print('-- 1. Blocks of the Iceland table and the tags of Table 1 that fit in order'); k = 0; days = {}
size = collections.Counter(I.unit); pairs = collections.Counter(I.over['unit'])
for b in range(19):
    t = TAGS[k:k + TWO.get(b, 1)]; k += len(t); u = f'ice{b:02d}'
    days[u] = [dt.date(2000 + int(n[:2]), 1, 1) + dt.timedelta(int(n[3:6]) - 1) for n, _ in t]
    print(f"   {u}: {size[u]:4d} typed calls, {pairs[u]:3d} pairs; {' + '.join(n for n, _ in t):17s} {sum(int(c) for _, c in t):4d} calls found; {', '.join(map(str, days[u]))}")
for u in set(R.unit): d = re.search(r'\d{8}$', u)[0]; days[u] = [dt.date(int(d[:4]), int(d[4:6]), int(d[6:]))]
c = collections.Counter(d for u in days for d in days[u]); print('   dates that occur in two units:', [str(d) for d in c if c[d] > 1] or 'none')

print('-- 2. Do two blocks or dates list the same calls? Most calls of one type and length (.1 s) that fit one shift in time')
def files(T): return [(f, np.flatnonzero(T.file == f)) for f in sorted(set(T.file)) if (T.file == f).sum() >= 5]
def fit(sa, ea, ta, sb, eb, tb):
    ok = (ta[:, None] == tb[None]) & (np.abs((ea - sa)[:, None] - (eb - sb)[None]) <= .1); d = np.sort((sb[None] - sa[:, None])[ok])
    return int((np.searchsorted(d, d + .2, 'right') - np.arange(len(d))).max()) if len(d) else 0
def near(a, b): return min(abs((x - y).days) for x in days[a] for y in days[b])
for name, T in (('Iceland', I), ('Residents', R)):
    F = files(T); best = collections.defaultdict(list)
    for i, (f, a) in enumerate(F):
        for g, b in F[i + 1:]:
            u, v = T.unit[a[0]], T.unit[b[0]]; m = fit(T.s[a], T.e[a], T.type[a], T.s[b], T.e[b], T.type[b])
            kind = ('one block, two files' if u == v else 'units 0 or 1 day apart' if near(u, v) <= 1 else 'units 2 to 30 days apart' if near(u, v) <= 30 else 'units further apart (cannot share)')
            best[kind].append((m, m / min(len(a), len(b)), min(len(a), len(b)), u, v))
    for kind in sorted(best): m = max(best[kind]); print(f'   {name}, {kind}: {len(best[kind])} file pairs, most {m[0]} calls, where the shorter file has {m[2]} ({m[3]}, {m[4]})')
    for part in (.1, .3):
        z = []
        for f, a in F:
            if len(a) < 20: continue
            b = a[rng.random(len(a)) < part]
            if len(b): z.append(fit(T.s[a], T.e[a], T.type[a], T.s[b] + 100 + rng.normal(0, .03, len(b)), T.e[b] + 100, T.type[b]) / len(a))
        print(f'   {name}, planted: a second list with {part:.0%} of the calls of a file gives a middle of {np.median(z):.0%} of that file')

print('-- 3. The result with days joined into encounters')
def joined(gap):
    g = {}
    for pre in ('ice', 'res'):
        us = sorted((d, u) for u in days if u.startswith('ice') == (pre == 'ice') for d in days[u]); n, last = 0, None
        for d, u in us:
            if last and (d - last).days > gap: n += 1
            g.setdefault(u, f'{pre}{n}'); last = d
            if g[u] != f'{pre}{n}':                      # a block with two tags ties their encounters
                old, new = f'{pre}{n}', g[u]; g.update({x: new for x in g if g[x] == old}); n = int(new[3:])
    return g
def groups(g): return [({**T.over, 'unit': np.array([g[u] for u in T.over['unit']])}, o.shares(T.over, T.type)) for T in (I, R)]
def show(label, S):
    r, lo, hi, t = o.ratio(S, rng); n = [len(set(q['unit'])) for q, _ in S]
    print(f'   {label:52s} {n[0]:2d} + {n[1]:2d} groups, same {t[0]:.0f} of {t[2]:.0f}, expected {t[1]:.1f}, ratio {r:.2f} ({lo:.3f} to {hi:.3f})', flush=True)
show('as planned', groups({u: u for u in days}))
for gap in (1, 3, 7, 14): show(f'days up to {gap} apart are one encounter', groups(joined(gap)))
show('every year is one group', groups({u: u[:3] + str(days[u][0].year) for u in days}))
j1 = joined(1)
for pre in ('ice', 'res'):
    m = collections.defaultdict(list)
    for u in sorted(days): m[j1[u]].append(u)
    print(f'   joined with days up to 1 apart, {pre}:', '; '.join('+'.join(v) for k, v in m.items() if k.startswith(pre) and len(v) > 1))

print('-- 4. Overlapping Resident boxes of killer whales, by how many of the two have one catalogue type')
box = collections.defaultdict(list)
for pat, tab in (('smru/annotations/*Encounters*', 0), ('vfpa/annotations/*_BP_*', 0), ('vfpa/annotations/*_RB_*', 0), ('simres/annotations/*', 1)):
    for p in sorted(glob.glob(sys.argv[2].rstrip('/') + '/' + pat)):
        for r in csv.DictReader(open(p, encoding='utf-8-sig', errors='replace', newline=''), delimiter='\t' if tab else ','):
            f, s, e, t, k = ((r['Begin File'], r['Begin Time (s)'], r['End Time (s)'], r['Call Type'], r['Sound ID Species']) if tab else (r['filename'], r['start'], r['end'], r['call_type'], r['sound_id_species']))
            s, e = o.num(s), o.num(e)
            if s is not None and e is not None and (k or '').strip().upper().startswith('KW'): box[p.split('/')[-1][:12] + f].append((s, e, bool(o.ONE.match((t or '').strip()))))
n = collections.Counter()
for L in box.values():
    L.sort()
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            if b[0] >= a[1]: break
            if b[0] - a[0] >= o.GAP and min(a[1], b[1]) - b[0] >= o.OVER: n[a[2] + b[2]] += 1
print(f'   {sum(n.values())} pairs: both {n[2]}, one {n[1]}, none {n[0]}')

print(f'-- 5. What the ratio is without a link: {runs} made-up tables a row. Middle and middle 95% of the ratio, middle of each table, middle of next calls')
print('   in each table; share of tables with a ratio of .99 or more; share with a planned "no"')
print('   real tables: both .99, Iceland 1.07, Residents .84; next calls Iceland .82, Residents 1.34; "no"')
MIX = (dict(habit=0), dict(habit=.85))     # chosen after the score: next calls repeat more than expected among the Residents only
for label, k in (('no link, no habit of repeating', dict(habit=0)), ('no link, habit .3', dict(habit=.3)), ('no link, habit .6 (planned)', {}), ('no link, strong habit .85', dict(habit=.85)),
                 ('no link, each whale its own types', dict(own=True)), ('no link, 2 whales', dict(whales=2)), ('no link, 8 whales', dict(whales=8)), ('no link, habit only in Residents (.85)', MIX),
                 ('10% copied, no habit', dict(copy=.1, habit=0)), ('10% copied, habit .6 (planned)', dict(copy=.1)), ('10% copied, strong habit', dict(copy=.1, habit=.85)),
                 ('10% copied, habit only in Residents', tuple(dict(copy=.1, **m) for m in MIX)), ('20% copied, habit only in Residents', tuple(dict(copy=.2, **m) for m in MIX))):
    v, w, no = [], [], 0; k = k if isinstance(k, tuple) else (k, k)
    for _ in range(runs):
        t = [o.invent(T, rng, **a) for T, a in zip((I, R), k)]; S = [(T.over, o.shares(T.over, y)) for T, y in zip((I, R), t)]
        N = [o.shares(T.next, y) for T, y in zip((I, R), t)]; r = o.ratio(S, rng); no += r[2] < 1.2
        v.append([r[0]] + [x[0].sum() / x[1].sum() for _, x in S]); w.append([x[0].sum() / x[1].sum() for x in N])
    v = np.array(v); m = np.median(v, 0); lo, hi = np.quantile(v[:, 0], (.025, .975)); z = np.median(w, 0)
    print(f'   {label:40s} {m[0]:.2f} ({lo:.2f} to {hi:.2f})  Iceland {m[1]:.2f} Residents {m[2]:.2f}  next {z[0]:.2f} {z[1]:.2f}  .99 or more {100 * np.mean(v[:, 0] >= .99):3.0f}%  no {100 * no / runs:3.0f}%', flush=True)

print('-- 6. Residents alone, with every box noted as several calls of one type counted as a same-type pair (as in after.py and check.py)')
NOTE = re.compile(r'\b(two|2|three|3|several|multiple)\b[^.]*\b(consecutive|s\d\d|same)', re.I); g = []
for name, pat, tab in (('smru', 'smru/annotations/*Encounters*', 0), ('bp', 'vfpa/annotations/*_BP_*', 0), ('rb', 'vfpa/annotations/*_RB_*', 0), ('simres', 'simres/annotations/*', 1)):
    for p in sorted(glob.glob(sys.argv[2].rstrip('/') + '/' + pat)):
        for r in csv.DictReader(open(p, encoding='utf-8-sig', errors='replace', newline=''), delimiter='\t' if tab else ','):
            f, s, e, t, c = ((r['Begin File'], r['Begin Time (s)'], r['End Time (s)'], r['Call Type'], r['Comments']) if tab else (r['filename'], r['start'], r['end'], r['call_type'], r['comments']))
            m = o.ONE.match((t or '').strip())
            if not m or not NOTE.search(c or ''): continue
            s, e = float(s), float(e); d = np.abs(R.s - s); k = (R.file == f) & ((R.s >= e) | (R.e <= s)) & (d >= 10) & (d <= 120)
            if k.sum() >= 5: g.append((name + re.search(r'(20\d{6})[T_]\d{6}', f)[1], (R.type[k] == R.names.index(m[1])).mean()))
x = o.shares(R.over, R.type); q = {**R.over, 'unit': np.r_[R.over['unit'], [a for a, _ in g]]}
r, lo, hi, t = o.ratio([(q, [np.r_[x[0], np.ones(len(g))], np.r_[x[1], [b for _, b in g]]])], np.random.default_rng(6))
print(f'   {len(g)} boxes added: same {t[0]:.0f} of {t[2]:.0f}, expected {t[1]:.1f}, ratio {r:.2f} ({lo:.2f} to {hi:.2f})')
