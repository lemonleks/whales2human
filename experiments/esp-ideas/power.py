"""How large a change of 5R1 with the sinking speed could we have found? Made-up studies on the 183 real calls. Public files only.
Usage: uv run --with numpy python -I power.py S19A.csv retag_context.csv      (seed 6, about a minute)

One made-up study: the calls keep their dive, whale, speed and depth. The forms (length, first gap) are turned round
inside their own dive, forwards or backwards, which breaks any real link. Then a change is added to each call from its own speed
or depth. Each whale has its own size of change: the planted one times a normal draw (mean 1, sd .5), kept between 0 and 2.
Nothing is added as a new call and no call changes its dive.
Two ways to call a change "found":
  turned   the plan's test: the slope against 150 turns of the same study, p .05 for the largest of the three slopes
  range    what the page prints: the 95% range over whales drawn again (400 draws) leaves out 0"""
import csv, math, sys
from collections import defaultdict
import numpy as np
STUDIES, TURNS, DRAWS = 2000, 150, 400
ctx = {int(r['row']): r for r in csv.DictReader(open(sys.argv[2]))}; T = defaultdict(list)
for k, r in enumerate(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')), 2):   # the same calls and dives as form_check.py
    c = ctx.get(k)
    if r['guy_coda_type'] != '5R1' or not c or c['dual_credit'] != '0' or c['motion'] != 'ok' or float(r['Focal'] or 0) != 1 or float(c['vertical_ms']) <= .2: continue
    g = [float(r[f'ICI{i}']) for i in range(1, 5)]; L = sum(g)
    T[r['Tag']].append((float(r['TsTo']), r['Name'].strip().upper(), float(c['vertical_ms']), float(c['depth_m']) / 100, 100 * math.log(L), 100 * g[0] / L))
D = []
for tag, x in sorted(T.items()):
    x.sort(); d = [x[0]]
    for a in x[1:]:
        if a[0] - d[-1][0] > 600: D.append(d); d = []
        d.append(a)
    D.append(d)
D = [d for d in D if len(d) >= 4]; C = [r for d in D for r in d]; run = np.repeat(np.arange(len(D)), [len(d) for d in D]); names = sorted({r[1] for r in C}); whale = np.array([names.index(r[1]) for r in C])
speed, depth, length, first = np.array([r[2:] for r in C]).T; where = [np.flatnonzero(run == k) for k in range(len(D))]
inside = lambda v: v - (np.bincount(run, v) / np.bincount(run))[run]
print(len(C), 'calls,', len(D), 'dives,', len(names), 'whales; spread inside a dive: speed %.3f m/s, length %.1f%%, first gap %.2f points' % (inside(speed).std(), inside(length).std(), inside(first).std()))
X = [inside(speed), inside(speed), inside(depth)]; XX = [np.bincount(whale, x * x) for x in X]; W = [np.sqrt(v) / np.sqrt(v).sum() for v in XX]; one = np.eye(len(names))[whale]
def slopes(Y):
    """Y: calls x studies for the three slopes; the slope of each whale (X is centred in each dive, so Y need not be)"""
    return [one.T @ (X[j][:, None] * Y[j]) / XX[j][:, None] for j in range(3)]
def turns(rng, m):
    P = np.empty((len(C), m), int)
    for i in where:
        n = len(i); step = rng.choice([1, -1], m); P[i] = i[(step * np.arange(n)[:, None] + rng.integers(0, n, m)) % n]
    return P
def test(S, Y, P):
    """the slopes, and p of each against the largest of three in the same turns"""
    Z = slopes([v[P] for v in Y]); t = np.array([(S[j][:, 0] * W[j]).sum() for j in range(3)]); N = np.stack([W[j] @ Z[j] for j in range(3)]); m, s = N.mean(1), N.std(1); top = np.abs((N - m[:, None]) / s[:, None]).max(0)
    return t, [(1 + (top >= abs(z)).sum()) / (P.shape[1] + 1) for z in (t - m) / s]
def study(rng, add, perfect):
    p = turns(rng, 1)[:, 0]; f = 1 if perfect else np.clip(rng.normal(1, .5, len(names)), 0, 2)[whale]; ln = length[p] + add[0] * f * speed; fg = first[p] + f * (add[1] * speed + add[2] * depth)
    Y = (ln, fg, fg); S = slopes([v[:, None] for v in Y]); turned = [p <= .05 for p in test(S, Y, turns(rng, TURNS))[1]]
    k = rng.integers(0, len(names), (DRAWS, len(names))); B = [(S[j][:, 0] * W[j])[k].sum(1) / W[j][k].sum(1) for j in range(3)]; lo, hi = np.percentile(B, [2.5, 97.5], 1); return turned, (lo > 0) | (hi < 0)
Y = (length, first, first); t, p = test(slopes([v[:, None] for v in Y]), Y, turns(np.random.default_rng(6), 4000)); print('the real calls, 4,000 turns, p for the largest of three:', '; '.join(f'{n} {a:+.2f}, p {b:.2f}' for n, a, b in zip(('length on speed', 'first gap on speed', 'first gap on depth'), t, p)))
print(f"{STUDIES} made-up studies a line. Share found: length on speed, first gap on speed, first gap on depth\n{'planted':32s} turned (the plan)     range (the page)")
for name, add in (('nothing', (0, 0, 0)), ('length 10% per m/s', (10, 0, 0)), ('length 20% per m/s', (20, 0, 0)), ('length 40% per m/s', (40, 0, 0)), ('first gap 5 points per m/s', (0, 5, 0)), ('first gap 10 points per m/s', (0, 10, 0)), ('first gap 1 point per 100 m', (0, 0, 1)), ('first gap 2 points per 100 m', (0, 0, 2)), ('perfect', (300, 0, 0))):
    rng = np.random.default_rng(6); R = np.array([study(rng, add, name == 'perfect') for _ in range(STUDIES)]).mean(0); print(f"{name:32s} " + '     '.join(' '.join(f'{v:.3f}' for v in r) for r in R))
