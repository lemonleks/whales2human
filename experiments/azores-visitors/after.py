#!/usr/bin/env python3
"""Checks chosen AFTER the score of visitors.py. None of them can change its answer: the plan fixed
comparison days 7 to 30 days away. With 45 or 60 days all conditions for "fewer" would be met (wide.py), an exploratory reading only.
  python3 -I after.py MONICET_DIR FUTURISMO_DIR"""
import importlib.util, os, sys
import numpy as np
sp = importlib.util.spec_from_file_location('visitors', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py')); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
OTHER = {'bottlenose dolphins': ('Tursiops',), 'spotted dolphins': ('Stenella frontalis',), 'common dolphins': ('Delphinus',), 'fin, blue or sei whales': ('Balaenoptera physalus', 'Balaenoptera musculus', 'Balaenoptera borealis'), 'beaked whales': ('Mesoplodon', 'Ziphi', 'Hyperoodon'), 'killer whales': ('Orcinus',)}
v.KIND.update(OTHER); M = v.MAIN
S = v.load(sys.argv[1], sys.argv[2]); arr = lambda k, also=None: [v.arrivals(o, k, also) for o in S]; A = arr(M); V = [o[M] > 0 for o in S]
rng = np.random.default_rng(5)


def say(name, t, b=None):
    r = v.draw([t] + ([b] if b is not None else []), rng, 4000); lo, hi = np.percentile(r[:, 0], [2.5, 97.5])
    m = '' if b is None else f'  mirror {v.loss(b):+.3f}  after minus mirror 90% {np.percentile(r[:, 0] - r[:, 1], 5):+.3f} to {np.percentile(r[:, 0] - r[:, 1], 95):+.3f}'
    print(f'  {name:66s} visits {len(t):4d}  expected {t[:, 4].sum():6.1f}  seen {t[:, 3].sum():6.1f}  missing {v.loss(t):+.3f} ({lo:+.3f}, {hi:+.3f}){m}')


def both(name, A=A, **k): say(name, v.table(S, A, **k)[0], v.table(S, A, True, **k)[0])


def fakes(n, own):
    """made-up arrivals. own: only days with the same class of before as a scored arrival, one for each"""
    X = []
    for _ in range(n):
        FA = []
        for p, (a, q) in enumerate(A):
            f = np.zeros(v.N, bool); o = S[p]; on = o['n'] > 0; g = v.group(on, o['sperm'] > 0, True); d = v.side(on, False)
            for i in np.flatnonzero(a):
                j = np.arange(max(0, i - v.FAR), min(v.N, i + v.FAR + 1)); j = j[(abs(j - i) >= v.NEAR) & q[j]]
                if own: j = j[(d[j] > 0) & (g[j] == g[i]) & (g[i] > 0)]
                if len(j) >= (v.MIND if own else 1): f[rng.choice(j)] = True
            FA.append((f, q & ~f))
        X.append((v.loss(v.table(S, FA)[0]), v.loss(v.table(S, FA, True)[0])))
    return np.array(X)


print('1. The zero point'); t = v.table(S, A)[0]; b = v.table(S, A, True)[0]; x, m = v.loss(t), v.loss(b)
say('as planned, expected numbers raised by 3.5%', t, b); z = v.ZERO; v.ZERO = 1.0; both('not raised'); v.ZERO = z
for own in (False, True):
    F = fakes(2000, own); d = F[:, 0] - F[:, 1]
    print(f'  2,000 made-up sets{", only days with the same class of before" if own else ""}: mean missing {F[:, 0].mean():+.3f}, sd {F[:, 0].std():.3f}, mirror {F[:, 1].mean():+.3f}{' (not meaningful: these days were picked for having sperm whales in the same three days)' if own else ''}; at least as much missing as seen {np.mean(F[:, 0] >= x):.3f}; at least as far from their mean on either side {np.mean(abs(F[:, 0] - F[:, 0].mean()) >= abs(x - F[:, 0].mean())):.3f}; after minus mirror at least as large {np.mean(d >= x - m):.3f}{' (not meaningful either)' if own else ''}')
print('2. Other settings')
for name, val in (('NEAR, FAR = 7, 21', (7, 21)), ('NEAR, FAR = 7, 45', (7, 45)), ('NEAR, FAR = 7, 60', (7, 60)), ('NEAR, FAR = 10, 30', (10, 30))): v.NEAR, v.FAR = val; both(name)
v.NEAR, v.FAR = 7, 30
for w in (1, 2, 5, 7): v.W = w; both(f'{w} days before without the visitor, {w} days looked at')
v.W = 3
print('3. Single days after the arrival')
for d in (1, 2, 3):
    w = v.W
    def oneday(x, back, d=d, s=v.side): r = np.zeros(len(x)); r[:-d] = x[d:]; return s(x, True) if back else r
    keep = v.side; v.side = oneday; say(f'day {d}', v.table(S, A)[0]); v.side = keep
print('4. Was the visitor still about? Were sperm whales met on the day of the arrival?')
both('days with the visitor not counted', cut=V)
i, p = t[:, 1].astype(int), t[:, 0].astype(int); met = np.array([S[a]['sperm'][c] > 0 for a, c in zip(p, i)])
say('sperm whales met on the day of the arrival', t[met]); say('not met on the day of the arrival', t[~met])
for k in (1, 2): say(f"before: {'up to half' if k == 1 else 'more than half'} of the days", t[np.array([v.group(S[a]['n'] > 0, S[a]['sperm'] > 0, True)[c] == k for a, c in zip(p, i)])])
print('5. Other kinds as visitors, no pilot or false killer whale that day or in the three days before')
for k in ("Risso's dolphins", 'striped dolphins', *OTHER): both(k, arr(k, M))
print('6. The trials with a loss of a tenth of the days: how often each answer')
n = 300; w = {}; r2 = np.random.default_rng(12)
for _ in range(n):
    FA = []; FV = []; mt = [o['sperm'] > 0 for o in S]
    for p, (a, q) in enumerate(A):
        f = np.zeros(v.N, bool)
        for i in np.flatnonzero(a):
            j = np.arange(max(0, i - v.FAR), min(v.N, i + v.FAR + 1)); j = j[(abs(j - i) >= v.NEAR) & q[j]]
            if len(j): f[r2.choice(j)] = True
        for i in np.flatnonzero(f):
            for d in (1, 2, 3):
                if i + d < v.N and r2.random() < .10: mt[p][i + d] = False
        FA.append((f, q & ~f)); FV.append(f)
    a = v.judge(S, FA, FV, r2, 500, mt)['word']; w[a] = w.get(a, 0) + 1 / n
print('  ', {k: round(x, 2) for k, x in w.items()})
