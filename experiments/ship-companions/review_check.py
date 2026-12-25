"""Reviewer's own program, written from the text of plan.md; shares no code with companions.py or check.py.
usage: review_check.py global.csv
1 main counts and both ratios (exact conditional likelihood)  2 what the "none there" column holds  3 wider errors
4 chance level: the same ratio with the list of usual companions handed to other families  5 oddities of the table"""
import csv, sys, math
from datetime import datetime
import numpy as np
from scipy.optimize import minimize
EPOCH = datetime(2000, 1, 1)
rec = {}; whales = {}; photo_hauls = {}
with open(sys.argv[1], encoding='latin-1', newline='') as fh:
    for r in csv.DictReader(fh):
        c = r['Sighting.code']; t = datetime.strptime(r['date.time'], '%d/%m/%Y %H:%M')
        h = rec.setdefault(c, dict(ship=r['vessel.or.site'], t=t, lat=r['lat'], lon=r['long'], code=c, no=int(r['set.or.observation.number']), fam=set(), photos=set()))
        h['t'] = min(h['t'], t); h['fam'].add(r['Unit']); h['photos'].add(r['photo'])
        whales.setdefault(r['Unit'], set()).add(r['ID']); photo_hauls.setdefault(r['photo'], set()).add(c)
# two hauls of one ship at the same minute: by code (the plan names no rule; the other order gives 1,679 and 1,060 cases instead of 1,678 and 1,059)
H = sorted(rec.values(), key=lambda h: (h['t'], h['ship'], h['code'])); N = len(H); F = sorted(whales); G = len(F)
hours = np.array([(h['t']-EPOCH).total_seconds()/3600 for h in H]); ship = np.array([h['ship'] for h in H]); year = np.array([h['t'].year for h in H])
doy = np.array([h['t'].timetuple().tm_yday for h in H]); nph = np.array([len(h['photos']) for h in H]); seen = np.array([[f in h['fam'] for f in F] for h in H])
pos = np.full((N, 2), np.nan)
for i, h in enumerate(H):
    if h['lat'] and h['lon']: pos[i] = float(h['lat']), float(h['lon'])
known = np.flatnonzero(~np.isnan(pos[:, 0])); lost = N-len(known)
for i in np.flatnonzero(np.isnan(pos[:, 0])):
    s = known[ship[known] == ship[i]]; pos[i] = pos[s[np.argmin(np.abs(hours[s]-hours[i]))]]
# usual rate
share = seen.mean(0); rate = np.zeros((N, G))
for i in range(N):
    dt = np.abs(hours-hours[i]); m = np.abs(doy-doy[i]); m = np.minimum(m, 365-m)/30.4
    km = 111.2*np.sqrt((pos[:, 0]-pos[i, 0])**2+((pos[:, 1]-pos[i, 1])*math.cos(math.radians(46.3)))**2)
    w = np.exp(-.5*(m**2+(km/60)**2+(dt/8766/1.5)**2)); w[dt < 240] = 0
    rate[i] = (w@seen+5*share)/(w.sum()+5)
rate = np.clip(rate, .005, .95)
# usual companions, by scored year, from other years
key = {}; day = np.array([key.setdefault((h['ship'], h['t'].date()), len(key)) for h in H]); D = len(key); dy = np.array([k[1].year for k in key])
on = np.zeros((D, G), bool); no = np.ones((D, G))
for i in range(N): on[day[i]] |= seen[i]; no[day[i]] *= 1-rate[i]
due = 1-no; due = np.minimum(1, due*on.sum(0)/due.sum(0))
pal = {}
for y in np.unique(year):
    k = dy != y; o = on[k].astype(float); r = (o.T@o+2)/(due[k].T@due[k]+2); r = r >= 1.5; np.fill_diagonal(r, False); pal[y] = r
# steps
steps = []
for s in np.unique(ship):
    ix = np.flatnonzero(ship == s)
    for a, b in zip(ix, ix[1:]):
        if hours[b]-hours[a] <= 24: steps.append((b, [j for j in ix if j < b and hours[b]-hours[j] <= 24]))
steps.sort(key=lambda x: hours[x[0]])
runs = [i for i in range(N) if i not in {b for b, _ in steps}]; blocks = []; lab = {}
for i in sorted(runs, key=lambda i: hours[i]):
    if not blocks or hours[i]-blocks[-1][-1] > 120 or hours[i]-blocks[-1][0] > 360: blocks.append([])
    blocks[-1].append(hours[i]); lab[i] = len(blocks)-1
runof = {}
for b, back in steps: a = back[-1]; runof[b] = runof.get(a, a)
missx = np.log([5, 16, 35, 70, 150]); missp = [.58, .32, .20, .11, .12]; pm = np.interp(np.log(nph), missx, missp)
lgw = np.log([len(whales[f]) for f in F]); lgw -= lgw.mean()
def rows(lim, perm=None):
    out = []
    for b, back in steps:
        last = back[-1]
        comp = {j: (seen[j]@(pal[year[j]] if perm is None else pal[year[j]][np.ix_(perm, perm)])) > 0 for j in back}
        for f in range(G):
            if any(seen[j, f] for j in back): continue
            c = [j for j in back if comp[j][f]]
            if comp[last][f] and math.prod(pm[j] for j in c) > lim: continue
            out.append((b, f, int(seen[b, f]), int(comp[last][f]), int(bool(c) and not comp[last][f])))
    return np.array(out)
def strata(r):
    X = np.column_stack([r[:, 3], np.log(rate[r[:, 0], r[:, 1]]/(1-rate[r[:, 0], r[:, 1]])), lgw[r[:, 1]], r[:, 4]]).astype(float); S = []
    for b in np.unique(r[:, 0]):
        k = np.flatnonzero(r[:, 0] == b); m = r[k, 2].sum()
        if 0 < m < len(k): S.append((X[k], r[k, 2].astype(bool), int(m), k))
    return S
def fit(S, pen=.05):
    """exact conditional likelihood; value and gradient by the elementary symmetric recursion"""
    def f(b):
        v = pen*b@b; g = 2*pen*b
        for X, y, m, _ in S:
            w = np.exp(X@b); e = np.zeros(m+1); e[0] = 1; de = np.zeros((m+1, 4))
            for wi, xi in zip(w, X):
                de[1:] = de[1:]+wi*de[:-1]+wi*np.outer(e[:-1], xi); e[1:] = e[1:]+wi*e[:-1]
            v += math.log(e[m])-(X[y]@b).sum(); g = g+de[m]/e[m]-X[y].sum(0)
        return v, g
    return minimize(f, np.zeros(4), jac=True, method='BFGS').x
def approx(r, w=None, pen=.05):
    """Breslow form with row weights by haul, for errors and many repeats; plan's penalty"""
    X = np.column_stack([r[:, 3], np.log(rate[r[:, 0], r[:, 1]]/(1-rate[r[:, 0], r[:, 1]])), lgw[r[:, 1]], r[:, 4]]).astype(float); u, s = np.unique(r[:, 0], return_inverse=True); y = r[:, 2]
    m = np.bincount(s, y); n = np.bincount(s); q = ((m > 0) & (m < n))[s]; X, s, y, f, h = X[q], s[q], y[q], r[q, 1], r[q, 0]; hw = np.ones(len(u)) if w is None else w[u]; b = np.zeros(4)
    for _ in range(40):
        e = np.exp(X@b); p = e/np.bincount(s, e, len(u))[s]; Z = X-np.column_stack([np.bincount(s, p*x, len(u)) for x in X.T])[s]; c = p*m[s]*hw[s]
        A = Z.T@(Z*c[:, None])+2*pen*np.eye(4); st = np.linalg.solve(A, Z.T@(y*hw[s])-2*pen*b); b = b+np.clip(st, -1, 1)
        if np.abs(st).max() < 1e-9: break
    return b, Z*(y-p*m[s])[:, None], np.linalg.inv(A), h, f
def clus(E, V, g): g = np.unique(g, return_inverse=True)[1]; M = np.zeros((g.max()+1, 4)); np.add.at(M, g, E); k = len(M); return (V@(M.T@M)@V)[0, 0]*k/(k-1)
print(f'hauls {N}, dates {len({h["t"].date() for h in H})}, ships {len(set(ship))}, families {G}, steps {len(steps)}, blocks {len(blocks)}, hauls without a place {lost}, usual pairs per year {np.mean([p.sum()/2 for p in pal.values()]):.1f}')
rng = np.random.default_rng(12); allr = {}
blk = np.zeros(N, int)
for b, a in runof.items(): blk[b] = lab[a]
for lim in (1., .15):
    r = rows(lim); allr[lim] = r; k = r[:, 3] == 1; b = fit(strata(r)); a, E, V, h, f = approx(r)
    print(f'\nmiss chance <= {lim}: companion there {r[k, 2].sum()} of {k.sum()}, none at the last haul {r[~k, 2].sum()} of {(~k).sum()}; ratio exact {math.exp(b[0]):.2f}, tied-weights form {math.exp(a[0]):.2f}')
    e = r[:, 4] == 1; print(f'   of "none at the last haul": companion at an earlier haul of the 24 h {r[e, 2].sum()} of {e.sum()} (its own ratio {math.exp(a[3]):.2f}); no companion at all {r[~k & ~e, 2].sum()} of {(~k & ~e).sum()}')
    vb, vf, vi = clus(E, V, blk[h]), clus(E, V, f), clus(E, V, blk[h]*100+f); v2 = vb+vf-vi
    q = lambda s, z: f'{math.exp(a[0]-z*s):.2f} to {math.exp(a[0]+z*s):.2f}'
    print(f'   errors: blocks {vb**.5:.3f}, families {vf**.5:.3f}, both at once {max(v2, 0)**.5:.3f} -> {q(max(v2, vb, vf)**.5, 1.96)}; with 16 degrees of freedom {q(max(v2, vb, vf)**.5, 2.12)}')
    bs = []
    for _ in range(1000): c = np.bincount(rng.integers(0, len(blocks), len(blocks)), minlength=len(blocks)); bs.append(approx(r, c[blk].astype(float))[0][0])
    print(f'   blocks of dates drawn anew 1,000 times: {np.exp(np.quantile(bs, .025)):.2f} to {np.exp(np.quantile(bs, .975)):.2f}')
    pr = []
    for _ in range(400): pr.append(approx(rows(lim, rng.permutation(G)))[0][0])
    pr = np.array(pr); print(f'   chance level, companion list handed to other families, 400 times: median {np.exp(np.median(pr)):.2f}, 95% {np.exp(np.quantile(pr, .025)):.2f} to {np.exp(np.quantile(pr, .975)):.2f}; at or above the real one {np.mean(pr >= a[0]):.2f}')
gap = np.array([hours[b]-hours[bk[-1]] for b, bk in steps]); r = allr[1.]; g = dict(zip([b for b, _ in steps], gap)); gg = np.array([g[b] for b in r[:, 0]])
print(f'\nsteps shorter than 1 h {np.sum(gap < 1)}, 1 to 3 h {np.sum((gap >= 1) & (gap < 3))}, median {np.median(gap):.1f} h; photographs filed under two hauls {sum(len(v) > 1 for v in photo_hauls.values())} of {len(photo_hauls)}')
q = r[gg >= 1]; print(f'only steps of 1 h or more: {q[q[:, 3] == 1, 2].sum()} of {(q[:, 3] == 1).sum()} against {q[q[:, 3] == 0, 2].sum()} of {(q[:, 3] == 0).sum()}, ratio {math.exp(approx(q)[0][0]):.2f}')

tie = [(b, bk) for b, bk in steps if hours[b] == hours[bk[-1]]]
print(f'steps of 0 minutes (two hauls of one ship logged at the same minute): {len(tie)}')
dn = {b: H[b]['no']-H[bk[-1]]['no'] for b, bk in steps}; near = np.array([abs(dn[b]) == 1 for b in r[:, 0]]); ad = sum(abs(v) == 1 for v in dn.values())
print(f'line numbers of the two hauls of a step differ by exactly 1 in {ad} of {len(dn)} steps, by 2 or more in {sum(abs(v) > 1 for v in dn.values())}')
for nm, m in (('neighbouring line numbers', near), ('other steps', ~near)):
    q = r[m]; a, E, V, h, f = approx(q); s = max(clus(E, V, blk[h]), clus(E, V, f))**.5; k = q[:, 3] == 1
    print(f'   {nm}: {q[k, 2].sum()} of {k.sum()} against {q[~k, 2].sum()} of {(~k).sum()}, ratio {math.exp(a[0]):.2f} ({math.exp(a[0]-1.96*s):.2f} to {math.exp(a[0]+1.96*s):.2f})')
