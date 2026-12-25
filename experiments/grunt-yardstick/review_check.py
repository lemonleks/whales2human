"""Reviewer's count of T-2763, written from the text of plan.md. No code shared with grunt.py or check.py.
python -I review_check.py "INPUTS/silk-2016-chacma-grunts/Dryad data.txt"      numpy only"""
import collections, csv, math, sys
import numpy as np
rng = np.random.default_rng(2763)
raw = list(csv.DictReader(open(sys.argv[1], encoding='latin-1'), delimiter='\t'))
use = [r for r in raw if r['firstact'] not in ('GRUNT3', 'GRUNT4', 'GRUNTS')]
call = np.array([r['firstact'] == 'GRUNT1' for r in use])
act = np.array([r['nextact'] if c else r['firstact'] for r, c in zip(use, call)])
LINES = [('other friendly', ['NICE_2', 'BABY_2']), ('other gives way', ['DISP_1', 'SUBM_2', 'SUBMV2']), ('caller friendly', ['NICE_1', 'BABY_1'])]
Y = {n: np.isin(act, c).astype(float) for n, c in LINES}
ra = np.array([float(r['actrank']) for r in use]); rb = np.array([float(r['prtrank']) for r in use])
unknown = (ra == 9.99) | (rb == 9.99) | (ra == rb); above = (ra > rb) & ~unknown
names = sorted({r['bab1'] for r in use} | {r['bab2'] for r in use}); no = {f: i for i, f in enumerate(names)}
A = np.array([no[r['bab1']] for r in use]); B = np.array([no[r['bab2']] for r in use])
print(f'rows {len(raw)}, used {len(use)}, with a grunt {call.sum()}, females {len(names)}, callers {len(set(A))}, directed pairs {len(set(zip(A, B)))}, pairs {len(set(zip(np.minimum(A, B), np.maximum(A, B))))}')

# ---- same caller, listener, infants, rank order, bond index
sit = collections.defaultdict(list)
for i, r in enumerate(use): sit[A[i], B[i], r['actorrepro'], r['prtrepro'], int(above[i]) - int(unknown[i]), r['dsi']].append(i)
sit = [np.array(v) for v in sit.values()]
mixed = [v for v in sit if 0 < call[v].sum() < len(v)]
print(f'situations with and without a grunt {len(mixed)}, rows {sum(map(len, mixed))}, grunts {sum(int(call[v].sum()) for v in mixed)}')

def same(y, keep=None, deals=4999, boots=1000):
    g = [v if keep is None else v[keep[v]] for v in mixed]; g = [v for v in g if 0 < call[v].sum() < len(v)]
    n1 = np.array([call[v].sum() for v in g]); n0 = np.array([len(v) for v in g]) - n1
    k1 = np.array([y[v][call[v]].sum() for v in g]); k0 = np.array([y[v][~call[v]].sum() for v in g])
    w = n1 * n0 / (n1 + n0); d = k1 / n1 - k0 / n0; D = (w * d).sum() / w.sum(); up = dn = 0
    for _ in range(deals):
        h = rng.hypergeometric((k1 + k0).astype(int), (n1 + n0 - k1 - k0).astype(int), n1.astype(int))
        q = (w * (h / n1 - (k1 + k0 - h) / n0)).sum() / w.sum(); up += q >= D - 1e-12; dn += q <= D + 1e-12
    a = np.array([A[v[0]] for v in g]); b = np.array([B[v[0]] for v in g]); bs = []
    for _ in range(boots):
        c = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)); m = c[a] * c[b]
        if (m * w).sum() > 0: bs.append((m * w * d).sum() / (m * w).sum())
    odds = (k1 * (n0 - k0) / (n1 + n0)).sum() / (k0 * (n1 - k1) / (n1 + n0)).sum(); base = (w * k0 / n0).sum() / w.sum()
    return dict(D=D, base=base, p=min(1, 2 * (1 + min(up, dn)) / (deals + 1)), ci=np.percentile(bs, [2.5, 97.5]), odds=odds, acts=int((k1 + k0).sum()), n=int((n1 + n0).sum()))

# ---- forecasts on unseen pairs: ridge logistic, 30 on females, 1 on the rest, intercept free
def dummies(v, base): return [np.array([x == u for x in v], float) for u in sorted(set(v)) if u != base]
ia, ib = [r['actorrepro'] for r in use], [r['prtrepro'] for r in use]; baby = np.array([x != 'OTHER' for x in ib], float)
da, db = dummies(ia, 'OTHER'), dummies(ib, 'OTHER')
kin = ['m' if r['kinship'] in ('KID/MO', 'MOM/KI') else 's' if r['kinship'] == 'SIBLIN' else '-' if r['kinship'] == 'NONKIN' else 'o' for r in use]
z = lambda v: (v - v.mean()) / v.std()
miss = (ra == 9.99) | (rb == 9.99)
fix = [np.ones(len(use))] + da + db + [p * q for p in da for q in db] + [above * 1., unknown * 1., np.where(miss, 0, ra - rb), above * baby] + dummies(kin, '-') + \
      [z(np.log(.05 + np.array([float(r[c] or 0) for r in use]))) for c in ('dsi', 'aggr_rate')]
F = np.column_stack(fix); E = np.zeros((len(use), 2 * len(names))); E[np.arange(len(use)), A] = 1; E[np.arange(len(use)), len(names) + B] = 1
def fit(X, y, pen):
    w = np.zeros(X.shape[1]); w[0] = math.log(y.mean() / (1 - y.mean()))
    for _ in range(30):
        p = 1 / (1 + np.exp(-X @ w)); s = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen + 1e-9), X.T @ (y - p) - pen * w); w += s
        if abs(s).max() < 1e-6: break
    return w
pair = collections.defaultdict(list)
for i in range(len(use)): pair[min(A[i], B[i]), max(A[i], B[i])].append(i)
keys = list(pair)
def gain(y, g, seed):
    order = np.random.default_rng(seed).permutation(len(keys)); fold = np.zeros(len(use), int)
    for j, k in enumerate(order): fold[pair[keys[k]]] = j % 10
    G = np.column_stack([g, g * baby, g * above]).astype(float); e = []
    for X, pen in ((np.hstack([F, E]), [0.] + [1.] * (F.shape[1] - 1) + [30.] * E.shape[1]), (np.hstack([F, E, G]), [0.] + [1.] * (F.shape[1] - 1) + [30.] * E.shape[1] + [1.] * 3)):
        pen = np.array(pen); err = np.zeros(len(use))
        for f in range(10):
            t = fold != f; err[~t] = (1 / (1 + np.exp(-X[~t] @ fit(X[t], y[t], pen))) - y[~t]) ** 2
        e.append(err)
    return e
stay = Y['other gives way'] == 0
for n, _ in LINES:
    y = Y[n]; s = same(y); print(f'\n{n}: {y[call].mean():.4f} with, {y[~call].mean():.4f} without')
    print(f'  same situation {100*s["base"]:.2f} to {100*(s["base"]+s["D"]):.2f}%, {100*s["D"]:+.2f} points ({100*s["ci"][0]:+.2f} to {100*s["ci"][1]:+.2f}), p {s["p"]:.4f}, odds x{s["odds"]:.2f}, {s["acts"]} acts')
    if n == 'other friendly':
        k = same(y, stay); print(f'  the same if the other did not give way {100*k["D"]:+.2f} points ({100*k["ci"][0]:+.2f} to {100*k["ci"][1]:+.2f}), p {k["p"]:.4f}, {k["n"]} rows')
    v = []
    for seed in range(3):
        e0, e1 = gain(y, call, seed); v.append(1 - e1.sum() / e0.sum())
        if seed == 0:
            q = []
            for _ in range(1000):
                c = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)); m = c[A] * c[B]; q.append(1 - (m * e1).sum() / (m * e0).sum())
    print('  taken off on unseen pairs, three ways of making the ten parts:', ', '.join(f'{100*x:+.2f}%' for x in v), f'(first: {100*np.percentile(q, 2.5):+.2f} to {100*np.percentile(q, 97.5):+.2f})', flush=True)
