"""Second count of the main numbers, sharing no code with grunt.py. python -I check.py FILE (Dryad data.txt)
Plain rows instead of cells, scipy's optimiser, other parts, standard library for the same-pair count."""
import sys, random, math
from collections import defaultdict
import numpy as np
from scipy.optimize import minimize
rows = [l.rstrip('\r\n').split('\t') for l in open(sys.argv[1], encoding='latin-1')][1:]
rows = [r for r in rows if r[7] not in ('GRUNT3', 'GRUNT4', 'GRUNTS')]
grunt = [r[7] == 'GRUNT1' for r in rows]; act = [r[8] if g else r[7] for r, g in zip(rows, grunt)]
sets = {'friendly': {'NICE_2', 'BABY_2'}, 'gives way': {'DISP_1', 'SUBM_2', 'SUBMV2'}, 'caller': {'NICE_1', 'BABY_1'}}
def rank(r):
    a, b = float(r[4]), float(r[5]); return '?' if a == 9.99 or b == 9.99 or a == b else '+' if a > b else '-'
print(len(rows), sum(grunt))
random.seed(11)
groups = defaultdict(list)
for i, r in enumerate(rows): groups[(r[0], r[1], r[2], r[3], rank(r), float(r[9] or 0))].append(i)
mixed = [v for v in groups.values() if 0 < sum(grunt[i] for i in v) < len(v)]
print('situations', len(mixed), 'rows', sum(map(len, mixed)))
def diff(y, g):
    a = b = 0.
    for v in mixed:
        n1 = sum(g[i] for i in v); n0 = len(v) - n1; w = n1 * n0 / len(v)
        a += w * (sum(y[i] for i in v if g[i]) / n1 - sum(y[i] for i in v if not g[i]) / n0); b += w
    return a / b
fem = sorted({f for r in rows for f in r[:2]}); fi = {f: i for i, f in enumerate(fem)}
F = []
for r in rows:
    a, b = float(r[4]), float(r[5]); k = rank(r); inf = r[3] != 'OTHER'
    F.append([1, r[2] == 'LACT1', r[2] == 'LACT2', r[3] == 'LACT1', r[3] == 'LACT2', (r[2] != 'OTHER') and inf, k == '+', k == '?', 0 if 9.99 in (a, b) else a - b, k == '+' and inf,
              r[6] in ('KID/MO', 'MOM/KI'), r[6] == 'SIBLIN', r[6] not in ('KID/MO', 'MOM/KI', 'SIBLIN', 'NONKIN'), math.log(.05 + float(r[9] or 0)), math.log(.05 + float(r[10] or 0))])
F = np.array(F, float); g = np.array(grunt, float); A = np.zeros((len(rows), 2 * len(fem)))
for i, r in enumerate(rows): A[i, fi[r[0]]] = 1; A[i, len(fem) + fi[r[1]]] = 1
X0 = np.hstack([F, A]); X1 = np.hstack([F, A, np.c_[g, g * (F[:, 3] + F[:, 4]), g * F[:, 6]]])
pen = lambda X: np.array([0.] + [1.] * 14 + [30.] * A.shape[1] + [1.] * (X.shape[1] - 15 - A.shape[1]))
part = {}; P = []
for r in rows:
    k = frozenset(r[:2]); part.setdefault(k, random.randrange(8)); P.append(part[k])
P = np.array(P)
def fit(X, y):
    l = pen(X)
    def f(w): e = X @ w; return np.logaddexp(0, e).sum() - y @ e + .5 * (l * w * w).sum(), X.T @ (1 / (1 + np.exp(-e)) - y) + l * w
    return minimize(f, np.zeros(X.shape[1]), jac=True, method='L-BFGS-B', options=dict(maxiter=400)).x
for nm, s in sets.items():
    y = np.array([a in s for a in act], float); d = diff(y, grunt); more = 0
    for _ in range(300):
        h = list(grunt)
        for v in mixed:
            z = [grunt[i] for i in v]; random.shuffle(z)
            for i, q in zip(v, z): h[i] = q
        more += abs(diff(y, h)) >= abs(d) - 1e-12
    L = []
    for X in (X0, X1):
        e = 0.
        for q in range(8):
            w = fit(X[P != q], y[P != q]); e += ((1 / (1 + np.exp(-X[P == q] @ w)) - y[P == q]) ** 2).sum()
        L.append(e)
    print(f'{nm}: same situation {100*d:+.2f} points, p {(more + 1) / 301:.3f}; squared error taken off on unseen pairs {100 * (1 - L[1] / L[0]):+.2f}%', flush=True)
