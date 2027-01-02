"""T-3943 follow-up. Absolute value of axial minute pitch, in degrees."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'buzz-heading'))
from forecast import DEG, collect
from read_tags import MIN, archive


def angle(track, i):
    return abs(track.p[i])/DEG


def prior(a, b, events):
    # Last complete B target ending by the first selected onset.
    onset = a.buzz[np.isin(a.buzz[:, 2], events), 0].min()
    i = b.end.searchsorted(onset, side='right') - 2
    if i < 0 or b.end[i+1]-b.end[i] != MIN or not b.audited[i:i+2].all():
        return np.nan
    j = a.end.searchsorted(b.end[i]-15000, side='right') - 1
    if j < 0 or not a.audited[j] or b.end[i]-a.end[j] >= 75000:
        return np.nan
    start, target = angle(b, i), angle(b, i+1)
    return abs(target-start)-abs(target-(.75*start+.25*angle(a, j)))


def prepare(tracks, shift):
    rows = collect(tracks, shift=shift, report=shift == 0)
    print('clock', shift, 'issued', len(rows), sorted(Counter(r[1] for r in rows).items()))
    data = []
    for c, status, _, pitch in rows:
        if status != 'graded' or not np.isfinite(pitch):
            continue
        a, b = tracks[c.a].shifted(shift), tracks[c.b]
        i = b.end.searchsorted(c.t)
        j = a.end.searchsorted(c.t-15000, side='right') - 1
        assert b.end[i] == c.t and 15000 <= c.t-a.end[j] < 75000
        own = (angle(b, i), angle(b, i-1))
        other = (angle(a, j), angle(a, j-1))
        data.append((c, abs(pitch)/DEG, own[0], other[0], c.own+own,
                     c.context+own+other, prior(a, b, c.events)))
    return data


def ridge(g, x, delta):
    pred = np.zeros(len(g))
    for group in np.unique(g):
        train = g != group
        sd = x[train].std(axis=0)
        sd[np.ptp(x[train], axis=0) == 0] = 1
        z = (x-x[train].mean(axis=0))/sd
        u = z[train]
        m = delta[train].mean()
        coef = np.linalg.solve(u.T@u + 10*np.eye(u.shape[1]), u.T@(delta[train]-m))
        pred[~train] = m + z[~train]@coef
    return pred


def average(values, g):
    return np.mean([values[g == d].mean(axis=0) for d in np.unique(g)], axis=0)


def score(data, label, detail=False):
    cases, y, b, a, own, context, early = map(np.asarray, zip(*data))
    g = np.array([c.group for c in cases])
    r = np.array([c.recent for c in cases])
    base = np.clip(b+ridge(g, context, y-b), 0, 90)
    step = (a-b)*.25
    forecast = np.clip(np.column_stack((b, b+ridge(g, own, y-b), base,
                        base+step*r, base+step*(~r), base+step, base-.25*b*r)), 0, 90)
    loss = abs(forecast-y[:, None])

    def show(tag, mask):
        v = average(loss[mask], g[mask])
        print(tag, mask.sum(), r[mask].sum(), *(f'{x:.6f}' for x in v),
              'gain %.6f' % (v[2]-v[3]))

    show(label, np.ones(len(g), bool))
    if not detail:
        return
    print('distinct ends', len({e for c in cases for e in c.events}),
          'directions', len({(c.a, c.b) for c in cases}))
    for d in np.unique(g):
        show(d, g == d)
    show('recent', r)
    show('steeper', r & (a > b))
    show('flatter', r & (a < b))
    show('no_overlap', np.array([not c.overlap for c in cases]))
    ok = r & np.isfinite(early)
    now = abs(y-b)-abs(y-b-step)
    print('prior matched', ok.sum(), 'prior %.6f now %.6f' %
          (average(early[ok], g[ok]), average(now[ok], g[ok])))
    gain = loss[:, 2]-loss[:, 3]
    print('better worse ties', *(np.count_nonzero(r & mask)
                                  for mask in (gain > 0, gain < 0, gain == 0)))
    # Post-plan ceiling. Absolute loss with clipping is piecewise linear.
    direction = (a-b)*r
    moving = direction != 0
    for name, start in [('last', b), ('context', base)]:
        knots = [(target-start)[moving]/direction[moving] for target in (0, y, 90)]
        w = np.unique(np.clip(np.concatenate(([0., 1.], *knots)), 0, 1))
        pred = np.clip(start[:, None]+direction[:, None]*w, 0, 90)
        mae = average(abs(pred-y[:, None]), g)
        k = mae.argmin()
        print('hindsight', name, 'weight %.8f error %.8f saved %.8f' %
              (w[k], mae[k], mae[0]-mae[k]))
    for i in [np.argmin(gain), np.argmax(gain)]:
        c = cases[i]
        print('example', c.a, c.b, *map(int, c.events), int(c.age),
              *(f'{x:.4f}' for x in [a[i], b[i], base[i], forecast[i, 3], y[i]]))
    # Reflecting a held group's targets must leave its predictions unchanged.
    for d in np.unique(g):
        test = g == d
        fake = np.where(test, 90-y, y)-b
        for x in (own, context):
            assert np.allclose(ridge(g, x, fake)[test], ridge(g, x, y-b)[test])


tracks, _, _ = archive(Path(sys.argv[1]))
data = prepare(tracks, 0)
print('label n recent persistence own context recent_step old_step always level')
score(data, 'main', True)
for d in sorted({row[0].group for row in data}):
    score([row for row in data if row[0].group != d], 'omit'+d)
score([row for row in data if row[0].own[-2] == 0], 'no_B_recent')
for shift in (-15000, 15000):
    score(prepare(tracks, shift), str(shift))
