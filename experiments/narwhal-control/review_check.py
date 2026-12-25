#!/usr/bin/env python3
"""Reviewer's recount for T-2797. Written from plan.md and from reading the five rules; imports none of them and nothing of notice.py. Needs numpy.
  python3 -I review_check.py DATA
Part 1 the loss and the events; part 2 what each rule scores; part 3 how often a rule could score a moment that has NO ship near it."""
import sys
import numpy as np

KM12, H = 12000., 3600
names, col = [], [[], [], [], []]
with open(sys.argv[1]) as f:
    next(f)
    for l in f:
        w, b, a, d, s = l.split(); names.append(w); col[0].append(b == '1'); col[1].append(a == '1'); col[2].append(np.nan if d == 'NA' else float(d)); col[3].append(s == '1')
names = np.array(names); col = [np.array(c) for c in col]; whales = list(dict.fromkeys(names)); R = {}


def spans(x):
    x = np.r_[False, x, False]; e = np.flatnonzero(x[1:] != x[:-1]); return e.reshape(-1, 2)


for w in whales:
    i = names == w; buzz, gun, dist, los = (c[i] for c in col); n = len(buzz)
    for j in np.flatnonzero(los & np.isnan(dist)): dist[j] = dist[j - 1]
    near = los & (dist <= KM12); idx = np.arange(n); s = np.flatnonzero(los)
    k = np.searchsorted(s, idx); before = np.where(k > 0, idx - s[np.maximum(k - 1, 0)], 10 ** 9); after = np.where(k < len(s), s[np.minimum(k, len(s) - 1)] - idx, 10 ** 9)
    far = (np.minimum(before, after) > 2 * H) & (idx >= 24 * H); long_run = [a for a, b in spans(gun) if abs(b - a - 13.7 * H) < 600][0]
    R[w] = dict(buzz=buzz, near=near, los=los, dist=dist, far=far, gun=long_run, n=n)
zero = R['Asgeir']['gun']
for q in R.values(): q['off'] = zero - q['gun'] + 2 * H

print('PART 1. The loss'); O = X = T = 0
for w, q in R.items():
    u = q['near'].copy(); u[:24 * H] = False; o = q['buzz'][u].sum(); x = u.sum() * q['buzz'][q['far']].mean(); O += o; X += x; T += u.sum() / H
    print(f'  {w:9s} near {u.sum() / H:5.1f} h, buzzes {o:3d}, expected {x:6.1f}, missing {1 - o / x:.2f}; approaches in sight {len(spans(q["los"]))}, within 12 km {sum(q["near"][a:b].any() for a, b in spans(q["los"]))}')
print(f'  all: {O} buzzes in {T:.1f} h, expected {X:.0f}, missing {1 - O / X:.3f}')
every = np.zeros(210 * H, bool)
for q in R.values(): every[np.flatnonzero(q['near']) + q['off']] = True
per = []
for a, b in spans(every):
    if per and a - per[-1][1] < 4 * H: per[-1][1] = b
    else: per.append([a, b])
edges = [(a[1] + b[0]) / 2 for a, b in zip(per, per[1:])]; which = lambda t: int(np.searchsorted(edges, t, 'right')); print('  ship periods', len(per), [f'{(a - 2 * H) / H:.1f}-{(b - 2 * H) / H:.1f}' for a, b in per])


def grid(q, step, how):
    """pieces of the common clock that lie wholly inside the used record"""
    a, b = -(-(q['off'] + 24 * H) // step), (q['off'] + q['n']) // step; s = lambda x: x[a * step - q['off']:b * step - q['off']].reshape(-1, step); return a, s(q['buzz']).sum(1) if how == 'sum' else s(q['buzz']).any(1), s(q['near']).any(1), s(q['los']).any(1), s(q['far']).all(1)


print('PART 2. What each rule scores')
# before and after the closest point, against the own usual rate, with ship periods drawn again
C = []
for w, q in R.items():
    m = q['buzz'][q['far']].mean()
    for a, b in spans(q['los']):
        if q['near'][a:b].any(): c = a + int(np.argmin(q['dist'][a:b])); C.append((which(c + q['off']), q['buzz'][c - 6300:c - 2700].sum(), q['buzz'][c + 2700:c + 6300].sum(), H * m, w))
C5 = np.array([c[:4] for c in C], float); g = np.array([C5[C5[:, 0] == p][:, 1:].sum(0) for p in np.unique(C5[:, 0])]); tot = g.sum(0); d = np.random.default_rng(5).multinomial(len(g), np.full(len(g), 1 / len(g)), 20000) @ g; diff = (d[:, 0] - d[:, 1]) / d[:, 2]
print(f'  45 to 105 min before {1 - tot[0] / tot[2]:.2f} missing, after {1 - tot[1] / tot[2]:.2f}; after minus before, 95% over ship periods {np.percentile(diff, 2.5):+.2f} to {np.percentile(diff, 97.5):+.2f}; share of draws with the larger loss after {np.mean(diff > 0):.2f}')

# T-89: first minute near a ship, a buzz in the 5 minutes before, none in the first 10
cues = elig = 0; scored = []; free = []
for w, q in R.items():
    a, b, near, los, far = grid(q, 60, 'any'); L = len(b); lab = np.where(near, 2, np.where(los, 1, 0)); start = [i for i in range(1, L) if near[i] and not near[i - 1]]; cues += len(start)
    ok = lambda i: i >= 5 and i + 10 <= L and b[i - 5:i].any(); stop = lambda i: not b[i:i + 10].any()
    for i in start:
        if not ok(i): continue
        elig += 1; base = [stop(j) for j in range(max(0, i - 120), min(L, i + 121)) if lab[j] == 0 and all(abs(j - s) > 10 for s in start) and ok(j)]
        if len(base) >= 10: scored.append((str(w), bool(stop(i)), round(float(np.mean(base)), 2)))
    f = np.flatnonzero(far); free.append((len(start), np.mean([ok(i) for i in f])))
print(f'  T-89: {cues} events, buzz just before {elig}, scored {len(scored)} {scored}'); F89 = free

# T-2757: hours, minutes with a buzz
starts = act = sc = 0; free = []; rows = []; pool = []
for w, q in R.items():
    a, b, *_ = grid(q, 60, 'any'); s = (-a) % 60; m = (len(b) - s) // 60; pool.append(b[s:s + m * 60].reshape(-1, 60).sum(1))
pool = np.concatenate(pool); pool = pool[pool > 0]      # the rule sets its classes on all whales together
for w, q in R.items():
    a, b, near, los, far = grid(q, 60, 'any'); s = (-a) % 60; m = (len(b) - s) // 60; h = b[s:s + m * 60].reshape(-1, 60).sum(1).astype(float); N = near[s:s + m * 60].reshape(-1, 60).any(1); L = len(h); h0 = (a + s) // 60
    full_near = np.zeros(300, bool); t = np.flatnonzero(q['near']) + q['off']; full_near[t // H] = True; y = np.full(300, np.nan); y[h0:h0 + L] = h
    pos = pool; third = np.percentile(pos, [100 / 3, 200 / 3]); half = np.percentile(pos, 50)
    st = lambda r, d: None if np.isnan(y[r - d] + y[r - 2 * d]) else (0, 0) if y[r - d] == 0 else (1 + int(np.searchsorted(third, y[r - d])), 0 if y[r - 2 * d] == 0 else 1 + int(y[r - 2 * d] > half))
    whole = lambda r: r >= 4 and not np.isnan(y[r - 4:r + 5]).any(); quiet = lambda r: whole(r) and not full_near[r - 4:r + 5].any()
    ev = [r for r in range(1, 290) if full_near[r] and not full_near[r - 1]]; starts += len(ev); act += sum(bool(y[r - 1] > 0) for r in ev)
    for r in ev:
        if not whole(r) or full_near[r - 4:r].any(): continue
        s0 = st(r, 1)
        if s0 is None or s0[0] == 0: continue
        like = [r + 24 * k + e for k in range(-8, 9) if k for e in (-1, 0, 1)]; like = [j for j in like if 0 <= j < 290 and quiet(j)]
        for same in (lambda j: st(j, 1) == s0, lambda j: st(j, 1)[0] == s0[0]):
            z = [j for j in like if same(j)]
            if len({(j - r + 12) // 24 for j in z}) >= 2: rows.append((str(w), which(r * H), y[r + 1:r + 5].sum(), np.mean([y[j + 1:j + 5].sum() for j in z]))); break
    ff = [r for r in range(5, 290) if quiet(r)]; free.append((len(ev), np.mean([y[r - 1] > 0 for r in ff])))
o, e = sum(r[2] for r in rows), sum(r[3] for r in rows); print(f'  T-2757: {starts} starts, buzz in the hour before {act}, scored {len(rows)}: ' + '; '.join(f'{r[0]} period {r[1]}, {r[2]:.0f} minutes against {r[3]:.1f}' for r in rows) + f'; missing {1 - o / e:.2f}'); F2757 = free

# T-2706 and T-2752: 5-minute pieces
v6 = p6 = s6 = 0; F2706 = []; F2752 = []; V = {1: [], -1: []}; nv = pv = 0
for w, q in R.items():
    a, b, near, los, far = grid(q, 300, 'sum'); Z = 2700; y = np.full(Z, np.nan); y[a:a + len(b)] = b; bz = np.zeros(Z, bool); bz[(np.flatnonzero(q['near']) + q['off']) // 300] = True; fr = np.zeros(Z, bool); fr[a:a + len(b)] = far
    mid = [(x + int(np.argmin(q['dist'][x:z])) + q['off']) // 300 for x, z in spans(q['los']) if q['near'][x:z].any()]; act6 = lambda r: np.nansum(y[r - 20:r - 8]) > 0
    v6 += len(mid); p6 += sum(act6(r) for r in mid); f = np.flatnonzero(fr); F2706.append((len(mid), np.mean([act6(r) for r in f])))
    k = np.flatnonzero(bz); cut = np.flatnonzero(np.diff(k) > 36); vis = [(s, l) for s, l, n in zip(k[np.r_[0, cut + 1]], k[np.r_[cut, len(k) - 1]], np.diff(np.r_[0, cut + 1, len(k)])) if n >= 2 and l - s < 72]; nv += len(vis); acth = lambda r: np.nansum(y[r - 24:r]) > 0; pv += sum(acth(s) for s, l in vis); F2752.append((len(vis), np.mean([acth(r) for r in f])))
    for d in (1, -1):
        Y, B = (y, bz) if d > 0 else (y[::-1], bz[::-1]); E = vis if d > 0 else [(Z - 1 - l, Z - 1 - s) for s, l in vis]
        def part(i, j): x = Y[i:j]; g = ~np.isnan(x); return np.mean(x[g] > 0) if g.sum() >= .75 * (j - i) else None
        def cl(r): x = [part(r - 12, r), part(r - 24, r - 12)]; return None if None in x else tuple(0 if v <= 0 else 1 if v <= .5 else 2 for v in x)
        for s, l in E:
            c, o = cl(s), part(l + 4, l + 28); D = l - s
            if c is None or o is None or c == (0, 0): continue
            like = [(j, s + 288 * j + e) for j in range(-8, 9) if j for e in range(-12, 13, 2)]; like = [(j, i) for j, i in like if i >= 36 and i + D + 37 < Z and not B[i - 36:i + D + 37].any() and not np.isnan(Y[i - 36] + Y[i + D + 36])]; like = [(j, i, cl(i), part(i + D + 4, i + D + 28)) for j, i in like]; like = [x for x in like if None not in x[2:] and x[2] != (0, 0)]
            for same in (lambda x: x == c, lambda x: x[0] == c[0]):
                z = [x for x in like if same(x[2])]
                if len({x[0] for x in z}) >= 2: V[d].append((o, np.mean([x[3] for x in z]))); break
print(f'  T-2706: {v6} passages, any buzz 45 to 105 min before {p6}')
print(f'  T-2752: {nv} visits, any buzz in the 2 h before {pv}; ' + ', '.join(f'{"after" if d > 0 else "mirror"} scored {len(x)}, missing {1 - sum(i[0] for i in x) / sum(i[1] for i in x):.3f}' for d, x in V.items()))

print('PART 3. Share of moments FAR FROM SHIPS that have a buzz "just before", so that the rule could score them; weighted by each whale\'s events')
for name, F, tot_, got in (('T-2706', F2706, v6, p6), ('T-2757', F2757, starts, act), ('T-89', F89, cues, elig), ('T-2752', F2752, nv, pv)):
    e = sum(n * s for n, s in F); print(f'  {name}: without a ship {e / tot_:.2f}, so {e:.1f} of {tot_} events expected; at the ships {got} of {tot_} ({got / tot_:.2f})')
