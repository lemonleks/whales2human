#!/usr/bin/env python3
"""Written after the score of T-2822. The planned thinning (visitors.py thin) moved every visit twice for three rules. The extra made-up visits took the comparison days of the real ones,
so far fewer than half of the scored visits were real ones. Here the SCORED visits are mixed: a share of the real ones stays, the rest is drawn from visits of nobody, and the number scored is that of the real table.

  python3 -I mix.py DATA RULES TABLES DRAWS SEED
"""
import os, runpy, sys
import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py'))
M, S = g['rules'](sys.argv[2]), g['load'](sys.argv[1]); tables, draws, seed = map(int, sys.argv[3:6]); RULES, real, keep, move, N, YES = (g[k] for k in 'RULES real keep move N YES'.split())


class Stub:
    """hands the mixed rows to the committed verdict of T-2757"""
    def __init__(self, A, Q, B): self.t = A, Q, B
    def rows(self, ev, d=1, quiet=False): return self.t[2 if d < 0 else 1 if quiet else 0], None


def parts(name, S, V):
    """rows of a table: forward, quiet hours (T-2757 only), mirror; each with a number of the visit"""
    f, r, _, _ = RULES[name]; X = r(M[f], S, V)
    if name == 'T-2752': return X[X[:, 2] == 1], None, X[X[:, 2] == -1]
    if name == 'T-2769': return X[X[:, 1] == 1], None, X[X[:, 1] == -1]
    if name == 'T-2672': return [x for x in X if x[3]], None, [x for x in X if x[4]]
    H, ev = X; return H.rows(ev)[0], H.rows(ev, quiet=True)[0], H.rows(ev, d=-1)[0]


def judge(name, F, Q, B, rng):
    f, _, a, _ = RULES[name]
    if name in ('T-2752', 'T-2769'): return a(M[f], np.concatenate([F, B]), rng, 1000)
    if name == 'T-2672': return a(M[f], [x[:4] + (None,) for x in F] + [x[:3] + (None, x[4]) for x in B], rng, 1000)
    return a(M[f], (Stub(F, Q, B), None), rng, 1000)


def pick(X, rng, n, back=False): i = rng.integers(0, len(X), n) if back else np.flatnonzero(rng.random(len(X)) < n); return [X[j] for j in i] if isinstance(X, list) else X[i]
def join(a, b): return a + b if isinstance(a, list) else np.concatenate([a, b])


print(f'visits of nobody from {tables} moved tables; {draws} draws a row, seed {seed}. loss / no / undecided / more | stopped by the mirror alone')
for name, (_, _, _, gap) in RULES.items():
    rng = np.random.default_rng([seed, len(name) + int(name[2:])]); V = keep(real(S, gap), name, M); R = parts(name, S, None if name in ('T-2672', 'T-2757') else V); P = [None] * 3
    for _ in range(tables):
        F, D = move(S, V, rng, '', gap); Y = parts(name, {l: dict(q, d=D[l]) for l, q in S.items()}, F); P = [y if p is None else join(p, y) for p, y in zip(P, Y)]
    for share in (1, .75, .5, .25, 0):
        out = []
        for _ in range(draws):
            Z = [None if r is None else join(pick(r, rng, share), pick(p, rng, int(rng.binomial(len(r), 1 - share)), True)) for r, p in zip(R, P)]; out.append(judge(name, *Z, rng))
        f = lambda a: np.mean([o['a'] in a for o in out]); k = lambda x: np.nanmean([o[x] for o in out])
        print(f'{name}, {share:.2f} real: {f(YES):.2f} / {f(["no"]):.2f} / {f(["undecided"]):.2f} / {f(["more"]):.2f} | {np.mean([bool(o["yes0"]) and o["a"] not in YES for o in out]):.2f} | missing {k("loss"):+.3f}, mirror {k("mir"):+.3f}, scored {k("n"):.0f}', flush=True)
