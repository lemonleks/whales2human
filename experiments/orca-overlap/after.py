#!/usr/bin/env python3
"""Checks chosen AFTER the score. python -I after.py ICE DCLDE [runs]"""
import collections, csv, glob, importlib.util, os, re, sys
import numpy as np
spec = importlib.util.spec_from_file_location('overlap', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlap.py'))
o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
rng = np.random.default_rng(7)
ice, res = o.iceland(sys.argv[1]), o.residents(sys.argv[2]); I, R = o.Table(ice), o.Table(res)
runs = int(sys.argv[3]) if len(sys.argv) > 3 else 200

def show(label, sets, against=1, keep=None):
    r, lo, hi, t = o.ratio(sets, rng, against, keep)
    print(f'{label:52s} same {t[0]:.0f} of {t[2]:.0f}, expected {t[1]:.1f}, ratio {r:.2f} ({lo:.3f} to {hi:.3f})', flush=True)
S = lambda T, q=None: (q or T.over, o.shares(q or T.over, T.type))
both = [S(I), S(R)]

print('-- 1. One unit left out at a time: the three highest and lowest upper ends')
u = sorted({x for q, _ in both for x in q['unit']}); L = []
for x in u: r = o.ratio(both, rng, 1, lambda q, x=x: q['unit'] != x); L.append((r[2], r[0], r[1], x))
for h, r, l, x in sorted(L)[-3:] + sorted(L)[:3]: print(f'   without {x}: {r:.2f} ({l:.3f} to {h:.3f})')
print(f'   upper end at 1.2 or more in {sum(h >= 1.2 for h, *_ in L)} of {len(L)}')

print('-- 2. Same-type calls put in one box (Residents)')
two = re.compile(r'^(S\d\d(?:i|ii|iii|iv)?)\??\s*&\s*(S\d\d(?:i|ii|iii|iv)?)\??$'); boxes = []; noted = []; notes = collections.Counter(); tot = collections.Counter()
for name, pat, tab in (('smru', 'smru/annotations/*Encounters*', 0), ('bp', 'vfpa/annotations/*_BP_*', 0), ('rb', 'vfpa/annotations/*_RB_*', 0), ('simres', 'simres/annotations/*', 1)):
    for p in sorted(glob.glob(sys.argv[2].rstrip('/') + '/' + pat)):
        for r in csv.DictReader(open(p, encoding='utf-8-sig', errors='replace', newline=''), delimiter='\t' if tab else ','):
            t = (r.get('Call Type' if tab else 'call_type') or '').strip(); c = (r.get('Comments' if tab else 'comments') or '').lower(); one = bool(o.ONE.match(t))
            tot[name] += one
            if one and re.search(r'\b(two|2|three|3|several|multiple)\b[^.]*\b(consecutive|s\d\d|same)', c): 
                notes[name] += 1; f = r['Begin File' if tab else 'filename']; d = re.search(r'(20\d{6})[T_]\d{6}', f); k = o.ONE.match(t)[1]
                noted.append((name + d[1], f, float(r['Begin Time (s)' if tab else 'start']), float(r['End Time (s)' if tab else 'end']), k, k))
            m = two.match(t)
            if m:
                f = r['Begin File' if tab else 'filename']; d = re.search(r'(20\d{6})[T_]\d{6}', f)
                boxes.append((name + d[1], f, float(r['Begin Time (s)' if tab else 'start']), float(r['End Time (s)' if tab else 'end']), m[1], m[2]))
print('   single-type boxes whose note speaks of several calls of a type:', dict(notes), 'of', dict(tot))
print(f'   boxes labelled with two types: {len(boxes)}, both the same: {sum(b[4] == b[5] for b in boxes)}')
def extra(boxes):
  g = []
  for un, f, s, e, x, y in boxes:
    k = (R.file == f) & ((R.s >= e) | (R.e <= s)); d = np.abs(R.s - s); k &= (d >= 10) & (d <= 120)
    if k.sum() >= 5:
        nm = np.array(R.names)[R.type[k]]; g.append((un, x == y, .5 * (nm == x).mean() + .5 * (nm == y).mean()))
  q = dict(R.over); q['unit'] = np.r_[R.over['unit'], [a[0] for a in g]]; x = o.shares(R.over, R.type)
  return g, (q, [np.r_[x[0], [float(a[1]) for a in g]], np.r_[x[1], [a[2] for a in g]]])
g, add = extra(boxes)
print(f'   of these with five far calls: {len(g)}, same {sum(a[1] for a in g)}, expected {sum(a[2] for a in g):.1f}')
show('   Residents with the two-type boxes added', [add]); show('   both tables with them', [S(I), add])
g, most = extra(boxes + noted)
show('   Residents, and every noted box as a same-type pair', [most]); show('   both tables with them (the most it can be)', [S(I), most])
x0 = both[1][1]
for miss in (.1, .2, .3, .5):   # had this share of same-type pairs been boxed as one, the true number would be higher
    w = x0[0] / (1 - miss); show(f'   both, if {miss:.0%} of the Residents\' same-type pairs were lost', [S(I), (R.over, [w, x0[1], x0[2]])])

print('-- 3. Other cuts')
for n, T, s in (('Iceland', I, both[0]), ('Residents', R, both[1])):
    a, b = T.over['P'].T; gap = T.s[b] - T.s[a]
    for lo, hi in ((.2, .7), (.7, 1.), (1., 9.)): show(f'   {n}, second starts {lo} to {hi} s after the first', [s], 1, lambda q, k=(gap >= lo) & (gap < hi): k)
base = lambda C: o.Table([(*c[:4], re.sub(r'\.\d+$|i+v?$', '', c[4])) for c in C])
show('   both, subtypes joined', [S(base(ice)), S(base(res))])
show('   Iceland, subtypes joined', [S(base(ice))])

print('-- 4. Next calls against overlapping calls, difference of the two ratios, units drawn together')
for n, T, drop in (('Iceland', I, None), ('Residents', R, None), ('Residents without rb20150929', R, 'rb20150929')):
    X, Y = S(T), S(T, T.next); us = sorted(set(X[0]['unit']) - {drop}); A = []
    for s in (X, Y): A.append(np.array([[s[1][0][s[0]['unit'] == k].sum(), s[1][1][s[0]['unit'] == k].sum()] for k in us]))
    B = [a[(j := np.random.default_rng(3).integers(0, len(us), (4000, len(us))))].sum(1) for a in A]; d = B[1][:, 0] / B[1][:, 1] - B[0][:, 0] / np.maximum(B[0][:, 1], 1e-9)
    f = [a.sum(0)[0] / a.sum(0)[1] for a in A]; print(f'   {n}, units with overlaps: next {f[1]:.2f}, overlapping {f[0]:.2f}, difference {f[1]-f[0]:+.2f} ({np.quantile(d,.025):+.2f} to {np.quantile(d,.975):+.2f})')

print(f'-- 5. How firm is a "no"? {runs} made-up tables a row: "no" by the planned rule, and by Iceland alone, in %; middle ratio both / Iceland')
for label, k in (('10% copied, as planned', dict(copy=.1)), ('10% copied, strong habit', dict(copy=.1, habit=.85)), ('10% copied, own types', dict(copy=.1, own=True)), ('10% copied, 2 whales', dict(copy=.1, whales=2)),
                 ('20% copied, strong habit', dict(copy=.2, habit=.85)), ('20% copied, own types', dict(copy=.2, own=True)), ('no link', {})):
    c = np.zeros(2); rr = []
    for _ in range(runs):
        t = [o.invent(T, rng, **k) for T in (I, R)]; s = [(T.over, o.shares(T.over, y)) for T, y in zip((I, R), t)]; a, b = o.ratio(s, rng), o.ratio(s[:1], rng); c += [a[2] < 1.2, b[2] < 1.2]; rr.append((a[0], b[0]))
    m = np.median(rr, 0); print(f'   {label:28s} {100*c[0]/runs:4.0f} {100*c[1]/runs:4.0f}   {m[0]:.2f} / {m[1]:.2f}', flush=True)
