"""T-553. Refit the count baseline by deployment and vary only order."""
from itertools import combinations
from pathlib import Path
import sys
import warnings

import numpy as np
import rdata

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'buzz-marks')]
import plots
import surface_budget as parent


def versions(path, pages):
    plots.pinned(path, 's160w')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        obj = rdata.read_rda(path)
    m = obj['mtab']
    m['keep'] = obj['fitBool_baseline']
    tags, table = {}, {}
    for name, g in m.groupby(m.ind.astype(str)):
        g = g.sort_values('datetime')
        t, z, x, f, keep = (g[c].to_numpy(float, na_value=np.nan)
                            for c in ('datetime', 'depth_first', 'BUZZ_pres', 'fluken', 'keep'))
        table[name] = t, z, x, keep
        tag = name.removeprefix('sw19_')
        if any(tag in pair for pair in parent.TEST.values()):
            assert np.all(np.diff(t) == 60) and g.index.is_unique
            assert np.isin(x[np.isfinite(x)], [0, 1]).all()
            mask = keep == 1
            tags[tag] = parent.Tag(g.index.to_numpy(), t, z, f, x, mask & np.isfinite(z), mask)
    reader = plots.Plots(pages, table)
    filled, dropped = tags.copy(), tags.copy()
    for tag, n in [('244a', 140), ('255b', 117)]:
        k = 'sw19_' + tag
        q = tags[tag]
        lost, omit = reader.lost(k), plots.hit_dives(reader, k)
        assert lost.sum() == n
        print('repair', tag, n, (lost & q.mask).sum(), omit.sum(), (omit & q.mask).sum())
        filled[tag] = q._replace(buzz=np.where(lost, 1, q.buzz))
        dropped[tag] = q._replace(valid=q.valid & ~omit, mask=q.mask & ~omit)
    return filled, tags, dropped


def cases(tags, guard=30, disjoint=False):
    rows = parent.select(tags, parent.TEST, guard, verbose=not disjoint)
    for r in rows:
        a = tags[r['a']]
        j, = np.flatnonzero(a.row == r['last'])
        flags = a.buzz[j-4:j+1]
        assert flags.sum() == r['x']
        r['c'] = int(flags @ np.arange(-2, 3))
        r['time'] = tags[r['b']].time[r['index']]
    if not disjoint:
        return rows
    keep, ends = [], {}
    for r in sorted(rows, key=lambda q: (q['time'], q['b'])):
        if r['time'] >= ends.get(r['group'], -np.inf):
            ends[r['group']] = r['time'] + 900
            keep.append(r)
    return keep


def fit(train, test):
    # Use the parent model with count appended to both-tag features.
    cols = parent.JOINT + ['x']
    x, z = [np.array([[r[k] for k in cols] for r in rows]) for rows in (train, test)]
    y = parent.column(train, 'y')
    groups = parent.split(train, 'group')
    w = np.array([1/(len(groups)*len(groups[r['group']])) for r in train])
    center = w @ x
    keep = np.ptp(x, axis=0) > 0
    sd = np.sqrt(w @ (x-center)**2)[keep]
    a, b = [(m-center)[:, keep]/sd for m in (x, z)]
    slope = np.linalg.solve((a.T*w)@a + .2*np.eye(len(sd)), a.T@(w*(y-w@y)))
    return w@y + b@slope


def fmt(v):
    return ' '.join(f'{x:.6f}' for x in v)


def report(label, rows):
    results = []
    print(label, 'pair n nonzero mean own count later reverse shuffled gain bound')
    for group in parent.TEST:
        train = [r for r in rows if r['group'] != group]
        test = [r for r in rows if r['group'] == group]
        raw = fit(train, test)
        old = parent.predict(train, test)
        errors, changes = [], []
        for r, base in zip(old, raw):
            y = r['y']
            def pred(c):
                return np.clip(base - .25*c, 0, 15)
            c = r['c']
            possible = combinations(range(-2, 3), int(r['x']))
            null = np.mean([abs(pred(sum(p))-y) for p in possible])
            loss = [abs(v-y) for v in (r['constant'], r['self'], pred(0), pred(c), pred(-c))]
            errors.append(loss+[null, loss[2]-loss[3], abs(pred(c)-pred(0))])
            if c:
                changes.append((loss[2]-loss[3], r['b'], r['index'], c, y, pred(0), pred(c)))
        results.append(np.mean(errors, axis=0))
        print(group, len(test), len(changes), fmt(results[-1]))
        if label == 'filled':
            print('better worse tie', *(sum(np.sign(v[0]) == s for v in changes) for s in (1,-1,0)))
            for tag in parent.TEST[group]:
                idx = [i for i,r in enumerate(test) if r['b'] == tag]
                if idx:
                    print(tag, len(idx), fmt(np.mean(np.array(errors)[idx, 2:4], axis=0)))
            for gain, tag, i, c, y, before, after in (min(changes), max(changes)):
                print('example', tag, i, c, y, fmt([before, after, gain]))
    print('equal pairs', fmt(np.mean(results, axis=0)))
    print('omit in order', fmt([np.delete(results, i, axis=0)[:, 6].mean() for i in range(4)]))


if __name__ == '__main__':
    filled, original, dropped = versions(*sys.argv[1:])
    report('filled', cases(filled))
    report('original', cases(original))
    report('dropped', cases(dropped))
    report('disjoint', cases(filled, disjoint=True))
    report('earlier', cases(filled, guard=90))
