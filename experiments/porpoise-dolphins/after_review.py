#!/usr/bin/env python3
"""Written after the review of T-2822. Uses visitors.py and the committed rules, so it is a second way to the numbers of review_check.py.

  python3 -I after_review.py DATA RULES DRAWS
"""
import os, runpy, sys
import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py'))
M, S = g['rules'](sys.argv[2]), g['load'](sys.argv[1]); draws = int(sys.argv[3]); RULES, real, keep, YES = (g[k] for k in 'RULES real keep YES'.split())


def ranged(R, rng): m = M['boats']; q = np.nanpercentile(m.drawn((R,), rng)[0], [2.5, 97.5]); return f'visits {len(R)}, missing {m.loss(R):+.3f} ({q[0]:+.3f} to {q[1]:+.3f})'


print('1. T-2757 in full: what the committed rule says about the hours without dolphins, which score.txt does not print')
m = M['boats']; H, ev = g['r2757'](m, S); v = m.verdict(H, ev, np.random.default_rng(1)); print(f'  answer {v["answer"]}. All scored hours {v["loss"]:+.3f} ({v["lo"]:+.3f} to {v["hi"]:+.3f}), visits {v["n"]}; only hours without dolphins {v["quiet"]:+.3f} ({v["qlo"]:+.3f} to {v["qhi"]:+.3f}), visits {v["nq"]}')
R = H.rows(ev)[0]; r = R[:, 4].astype(int); one, two = H.boat[r + 1], H.boat[r + 2]; print(f'  dolphins heard in the first scored hour of {one.mean():.2f} of the visits, in the second of {two.mean():.2f}, in one or both of {(one | two).mean():.2f}')
for n, z in (('with dolphins in one or both scored hours', one | two), ('with none in either', ~(one | two))): print(f'  {n}: {ranged(R[z], np.random.default_rng(1))}')

print(f'2. How often would such a sea give "loss"? The calendar weeks of the real table drawn with return {draws} times, then the committed answer. The full loss, no made-up visits')
for name, (f, rows, answer, gap) in RULES.items():
    X = rows(M[f], S, None if name in ('T-2672', 'T-2757') else keep(real(S, gap), name, M)); rng = np.random.default_rng(2822); out = []
    if name == 'T-2757':
        T = [X[0].rows(X[1])[0], X[0].rows(X[1], quiet=True)[0], X[0].rows(X[1], d=-1)[0]]; wk = lambda t: t[:, 0]
        class Drawn:
            def __init__(self, t): self.t = t
            def rows(self, ev, d=1, quiet=False): return self.t[2 if d < 0 else 1 if quiet else 0], None
    else: T = [np.array(X, object) if name == 'T-2672' else X]; c = 0 if name == 'T-2769' else 1; wk = lambda t: t[:, c].astype(int)
    weeks = np.unique(np.concatenate([wk(t) for t in T])); at = [{k: np.flatnonzero(wk(t) == k) for k in weeks} for t in T]
    for _ in range(draws):
        w = rng.choice(weeks, len(weeks)); Z = []
        for t, a in zip(T, at):
            z = np.concatenate([t[a[k]] for k in w]); new = np.concatenate([np.full(len(a[k]), i) for i, k in enumerate(w)]); z = z.copy(); z[:, 0 if name in ('T-2757', 'T-2769') else 1] = new; Z.append(z)      # a week drawn twice counts as two weeks
        out.append(answer(M[f], (Drawn(Z), None) if name == 'T-2757' else [tuple(x) for x in Z[0]] if name == 'T-2672' else Z[0], rng, 400))
    print(f'  {name}: weeks {len(weeks)}, loss {np.mean([o["a"] in YES for o in out]):.2f}, no {np.mean([o["a"] == "no" for o in out]):.2f}, stopped by the mirror alone {np.mean([bool(o["yes0"]) and o["a"] not in YES for o in out]):.2f}', flush=True)
