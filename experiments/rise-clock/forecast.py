"""T-5480. Cross-date comparisons. Run with python3 -IB and a data directory."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clockdata import build

# Columns 0..8 pressure, 9..10 acceleration, 11..13 past marks and current self,
# 14 current other, 15 minute-old other.
models = {'I': [], 'P': list(range(9)), 'A': list(range(11)), 'B': list(range(14)),
          'C': list(range(15)), 'L': [*range(14), 15], 'P+C': [*range(9), 14]}


def weights(tags):
    n = Counter(tags)
    m = Counter(t[:-1] for t in n)
    return np.array([1/(len(m)*m[t[:-1]]*n[t]) for t in tags])


def fit(train, y, tags, test):
    days = len(set(t[:-1] for t in tags))
    if days < 2 or len(set(y)) < 2:
        raise ValueError('unsupported training fold')
    w = weights(tags)
    mu = w @ train
    sd = np.sqrt(w @ ((train-mu)**2))
    fixed = np.ptp(train, axis=0) == 0
    sd[fixed] = 1

    def design(x):
        a = np.clip((x-mu)/sd, -4, 4)
        a[:, fixed] = 0
        return np.column_stack([np.ones(len(x)), a])

    x = design(train)
    w *= 10*days
    beta = np.zeros(x.shape[1])
    penalty = np.eye(len(beta))
    penalty[0, 0] = 0

    def loss(b):
        q = x @ b
        return w @ (np.logaddexp(0, q)-y*q) + .5*(b @ penalty @ b)

    for _ in range(60):
        p = expit(x @ beta)
        g = x.T @ (w*(p-y)) + penalty @ beta
        if abs(g).max() < 1e-9:
            return expit(design(test) @ beta)
        h = (x.T * (w*p*(1-p))) @ x + penalty
        step = np.linalg.solve(h, g)
        while loss(beta-step) > loss(beta)+1e-12:
            step *= .5
        beta -= step
    raise ArithmeticError('fit did not converge')


def predict(rows):
    x = np.array([r.x for r in rows], float)
    y = np.array([r.side == 1 for r in rows], float)
    tags = np.array([r.tag for r in rows])
    days = np.array([r.tag[:-1] for r in rows])
    p = np.empty((len(x), len(models)))
    for day in sorted(set(days)):
        held = days == day
        for k, cols in enumerate(models.values()):
            z = x[:, cols]
            p[held, k] = fit(z[~held], y[~held], tags[~held], z[held])
    return y, p


def report(name, rows, y, p):
    w = weights([r.tag for r in rows])
    scores = w @ ((p-y[:, None])**2)
    print(name, len({r.tag[:-1] for r in rows}), len({r.tag for r in rows}), len(rows),
          sum(r.cue for r in rows), int(y.sum()), sum(r.side == -1 for r in rows),
          sum(r.prior for r in rows), *(f'{v:.6f}' for v in scores),
          *(f'{scores[j]-scores[4]:+.6f}' for j in (3, 5)))


def main(folder):
    original, runs, flow = build(folder)
    print('flow', *[f'{k}={v}' for k, v in sorted(flow.items())])
    w = weights([r[0] for r in original])
    y = np.array([r[2] == 1 for r in original])
    g = np.array([r[3] for r in original])
    print('#5417 rows rises accuracy never', len(y), y.sum(), f'{w @ (g == y):.6f}', f'{w @ ~y:.6f}')
    print('run days tags ticks C up down pre_gain_at_C', *models, 'B-C L-C')
    base = runs['main']
    days = sorted({r.tag[:-1] for r in base})
    if any(len({r.tag[:-1] for r in base if r.cue == flag}) < 4 for flag in (False, True)):
        raise ValueError('insufficient dates for marked or unmarked ticks')
    y, p = predict(base)
    report('main', base, y, p)
    for key in [*days, 'marked', 'unmarked', 'early-gain', 'no-early-gain']:
        mask = np.array([{'marked': r.cue, 'unmarked': not r.cue,
                          'early-gain': not r.low_gain, 'no-early-gain': r.low_gain}.get(key, r.tag[:-1] == key)
                         for r in base])
        report(key, [r for r, m in zip(base, mask) if m], y[mask], p[mask])
    for day in days:
        part = [r for r in base if r.tag[:-1] != day]
        report('omit-'+day, part, *predict(part))
    part = [r for r in base if r.low_gain]
    report('refit-no-early-gain', part, *predict(part))
    for name in ('early', 'late', 'clear'):
        report(name, runs[name], *predict(runs[name]))
    for group, names in [('time', ['main', 'early', 'late']), ('views', ['main', 'clear'])]:
        keys = set.intersection(*[{r.key for r in runs[k]} for k in names])
        orig = {r.key: r.cue for r in base}
        for name in names:
            part = [r for r in runs[name] if r.key in keys]
            flips = sum(r.cue != orig[r.key] for r in part)
            report(f'{group}-{name}-flips{flips}', part, *predict(part))
    w = weights([r.tag for r in base])
    print('model hits false_alarms misses correct_negatives accuracy')
    for name, v in zip([*models, 'half-metre'], [*p.T, np.array([r.x[7] for r in base])]):
        pos, up = v >= .5, y == 1
        print(name, (pos & up).sum(), (pos & ~up).sum(), (~pos & up).sum(),
              (~pos & ~up).sum(), f'{w @ (pos == up):.6f}')
    print('case tag tick_10s C side low_gain pre_gain B_prob C_prob L_prob weighted_B-C')
    delta = w*((p[:, 3]-y)**2-(p[:, 4]-y)**2)
    for r, q, d in zip(base, p, delta):
        print('case', r.tag, r.i//100, int(r.cue), r.side, int(r.low_gain), int(r.prior),
              *(f'{v:.7f}' for v in q[3:6]), f'{d:+.8f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
