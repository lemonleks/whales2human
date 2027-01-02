"""Single assignment deletions on frozen T-1469 tracks and window membership."""
from collections import defaultdict
from csv import DictReader
from math import log
from pathlib import Path
from statistics import median

import numpy as np


def read(name):
    path = Path(__file__).resolve().parents[1] / f's09-3of4-pace-{name}.tsv'
    with path.open() as f:
        return list(DictReader(f, delimiter='\t'))


def segment(r):
    return tuple(r[k] for k in ('date', 'file', 'seg_start', 'ref'))


def measure(events, start, omit=None):
    times = [t for t in events if t != omit]
    inside = [t for t in times if t >= start]
    valid = [v-u for u, v in zip(times, times[1:]) if v >= start and .25 <= v-u <= 2]
    if len(valid) < 3 or sum(events[t] == 4 for t in inside) < .4*len(inside):
        return None
    return log(median(valid))


def score(values, dates, detail=False):
    a1, a2, b1, b2, b3 = values.T
    x = np.column_stack((b2, b2-b1, np.clip(a2-a1, -.5, .5)))
    y = b3-b2
    total = np.zeros(2)
    weight = 0
    for d in np.unique(dates):
        test = dates == d
        train = ~test
        _, inv, n = np.unique(dates[train], return_counts=True, return_inverse=True)
        w = (np.minimum(n, 10)/n)[inv]
        w *= len(w)/w.sum()
        mu = np.average(x[train], axis=0, weights=w)
        sd = np.maximum(np.average((x[train]-mu)**2, axis=0, weights=w)**.5, 1e-8)
        z = np.column_stack((np.ones(len(y)), (x-mu)/sd))
        gram = (z[train].T*w) @ z[train] + np.diag([0., 20., 20., 20.])
        rhs = (z[train].T*w) @ y[train]
        errors = []
        for size in (3, 4):
            beta = np.linalg.solve(gram[:size, :size], rhs[:size])
            errors.append(np.mean((y[test]-z[test, :size] @ beta)**2))
        if detail:
            print('fold', d, test.sum(), '%.9f %.9f' % tuple(errors))
        cap = min(test.sum(), 10)
        weight += cap
        total += cap*np.array(errors)
    own, both = total/weight
    if detail:
        print('MSE', '%.9f %.9f' % (own, both))
    return own-both


tracks = defaultdict(dict)
for r in read('clicks'):
    track = tracks[segment(r)+(r['tid'],)]
    t = float(r['t_rel_s'])
    assert t not in track
    track[t] = 4-int(r['is_3of4'])

rows = [r for r in read('rows') if r['causal_verified'] == '1']
assert len(rows) == 140
dates = np.array([r['date'] for r in rows])
bins = ('a1', 'a2', 'b1', 'b2', 'b3')
base = np.zeros((len(rows), 5))
edits = defaultdict(dict)
channels = {}
for i, r in enumerate(rows):
    for j, (label, offset) in enumerate(zip(bins, (-20, -10, -20, -10, 4))):
        start = float(r['t0_rel']) + offset
        key = segment(r)+(r['tid_'+label[0]],)
        times = tracks[key]
        events = {t: times[t] for t in sorted(times) if start-2 <= t < start+10}
        base[i, j] = measure(events, start)
        assert abs(base[i, j]-float(r[label])) < 1e-12
        for t in events:
            k = key+(t,)
            channels[k] = events[t]
            edits[k][i, j] = measure(events, start, t)


def modified(k):
    x = base.copy()
    for ij, value in edits[k].items():
        x[ij] = value
    return x


def report(label, scores):
    if scores:
        print(label, len(scores), 'nonpositive', sum(int(x <= 0) for x in scores),
              'below', sum(int(x < .0005) for x in scores),
              'range %.9f %.9f' % (min(scores), max(scores)))


def exposure(k):
    return k[:-1], tuple(edits[k])


def roles(k):
    return ''.join(sorted({bins[j][0] for i, j in edits[k]}))


initial = score(base, dates, True)
assert round(initial, 6) == .000507
print('baseline %.9f' % initial)
valid = [k for k in edits if None not in edits[k].values()]
gains = {k: score(modified(k), dates) for k in valid}
controls = defaultdict(list)
for k in valid:
    if channels[k] == 4:
        controls[exposure(k)].append(k)
three = [k for k in valid if channels[k] == 3]
for c in (3, 4):
    keys = [k for k in valid if channels[k] == c]
    print(c, 'candidates', list(channels.values()).count(c), 'unchanged medians',
          sum(np.array_equal(modified(k), base) for k in keys))
    report('valid', [gains[k] for k in keys])
    for role in ('a', 'b', 'ab'):
        report(role, [gains[k] for k in keys if roles(k) == role])
    for day in np.unique(dates):
        report(day, [gains[k] for k in keys if k[0] == day])

matches = {}
drop = {}
for k in three:
    options = controls[exposure(k)]
    if options:
        matches[k] = min(options, key=lambda p: (abs(k[-1]-p[-1]), p[-1]))
    indices = tuple(sorted({i for i, j in edits[k]}))
    if indices not in drop:
        mask = ~np.isin(np.arange(len(dates)), indices)
        drop[indices] = score(base[mask], dates[mask])
print('distinct controls', len(set(matches.values())))
report('matched three', [gains[k] for k in matches])
report('matched four', [gains[k] for k in matches.values()])
report('drop row sets', list(drop.values()))
for role in ('a', 'b', 'ab'):
    keys = [k for k in three if roles(k) == role]
    if keys:
        k = min(keys, key=gains.get)
        print('worst', role, *k, '%.9f' % gains[k])
        for (i, j), value in edits[k].items():
            print(i, bins[j], '%.9f %.9f' % (base[i, j], value))
        if k in matches:
            print('control', matches[k][-1], '%.9f' % gains[matches[k]])
        print('drop %.9f' % drop[tuple(sorted({i for i, j in edits[k]}))])
for day in np.unique(dates):
    keep = dates != day
    print('omit', day, 'baseline %.9f' % score(base[keep], dates[keep]))
    report('three', [score(modified(k)[keep], dates[keep]) for k in three if k[0] != day])

# Post-plan attribution. Retain each edited column group in isolation.
for label, subset in [('A only', slice(0, 2)), ('B only', slice(2, 5)),
                      ('B future only', slice(4, 5)), ('B past only', slice(2, 4))]:
    partial = {}
    for k in three:
        x = base.copy()
        x[:, subset] = modified(k)[:, subset]
        partial[k] = score(x, dates)
    report(label, list(partial.values()))
    for k in sorted(three):
        if gains[k] <= 0:
            print(k[-2], k[-1], 'full %.9f partial %.9f' % (gains[k], partial[k]))
