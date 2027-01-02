"""Conditional next-train acceleration, leave one deployment date out."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'paired-foraging-four'))
import score as parent


def activity(r):
    value = r['odba_rms']
    return np.log(value) if np.isfinite(value) and value > 0 else np.nan


def select(groups, age=30, shift=0, guard=False):
    # H1 has the planned A opening and H3 histories plus A median.
    rows, counts = parent.make(groups, 1, age=age, shift=shift, guard=guard)
    keep = []
    for r in rows:
        b, a, i = r['b'], r['a'], r['i']
        B, A = groups[b], groups[a]
        target = B[i+1]
        if target['label'] != 'RC':
            counts[b]['next_buzz'] += 1
            continue
        if not np.isfinite(activity(target)):
            counts[b]['no_activity'] += 1
            continue
        t = B[i]['end']
        lo, hi = parent.bounds(B)
        left, right = parent.bounds(A, shift)
        lo, hi = max(lo, left), min(hi, right)
        marks = sorted((q['end']+shift, j) for j, q in enumerate(A)
                       if q['label'] == 'RC' and age <= round(t-q['end']-shift, 6) <= 600)
        assert marks[-1][1] == r['j']
        older = np.nan
        if len(marks) > 1:
            q = A[marks[-2][1]]
            if parent.valid(q, lo, hi, shift, guard):
                older = parent.pace(q, 'ICI_first')-parent.pace(q, 'ICI_med')
        start = A[r['j']]['start']+shift
        past = max(((q['end'], k) for k, q in enumerate(B)
                    if q['label'] == 'RC' and q['end'] <= start), default=None)
        before = np.nan
        if past and past[1] != i and parent.valid(B[past[1]], lo, hi, guard=guard):
            before = activity(B[past[1]])
        r.update(y=activity(target), older=older, before=before,
                 last=activity(B[i]), key=(a, r['j']))
        counts[b]['graded'] += 1
        keep.append(r)
    if (age, shift, guard) == (30, 0, False):
        for tag, flow in counts.items():
            print(tag, sorted(flow.items()))
    return keep


def predict(train, test, target, model):
    def x(r):
        if model == 'own':
            return r['x'][:6]+r['x'][12:14]
        return r['x']+([] if model == 'both' else [r[model]])

    a, b = [np.array([x(r) for r in rows]) for rows in (train, test)]
    y = np.array([r[target] for r in train])
    center, scale = a.mean(axis=0), a.std(axis=0)
    scale[np.ptp(a, axis=0) == 0] = 1
    z = (a-center)/scale
    beta = np.linalg.solve(z.T@z+10*np.eye(a.shape[1]), z.T@(y-y.mean()))
    return y.mean() + ((b-center)/scale)@beta, beta[-1]


def fmt(x):
    return ' '.join('%.7f' % v for v in x)


def run(rows, label, target='y', older=False):
    for date in (0, 1):
        train = [r for r in rows if r['date'] != date]
        test = [r for r in rows if r['date'] == date]
        if not train or not test:
            print(label, date, 'unsupported')
            continue
        models = ['own', 'both', 'cue']+(['older'] if older else [])
        fits = [predict(train, test, target, m) for m in models]
        pred = np.column_stack([p for p, _ in fits])
        y = np.array([r[target] for r in test])
        loss = abs(y[:, None]-pred)
        gain = loss[:, 1]-loss[:, 2]
        keys = Counter(r['key'] for r in test)
        print(label, date, len(test), len(keys), fmt(loss.mean(axis=0)),
              'gain %.7f slope %.7f' % (gain.mean(), fits[2][1]))
        if label != 'main':
            continue
        last = np.array([r['last'] for r in test])
        print('persistence', np.isfinite(last).sum(), '%.7f' % np.nanmean(abs(y-last)))
        weights = [1/keys[r['key']] for r in test]
        print('equal A', fmt(np.average(loss, axis=0, weights=weights)))
        omit = [gain[[r['key'] != key for r in test]].mean() for key in keys]
        print('drop A', fmt([min(omit), max(omit)]), 'better worse',
              (gain > 0).sum(), (gain < 0).sum())
        for tag in sorted({r['b'] for r in test}):
            mask = [r['b'] == tag for r in test]
            print(tag, sum(mask), fmt(loss[mask].mean(axis=0)))
        for j in (np.argmin(gain), np.argmax(gain)):
            r = test[j]
            print('example', r['b'], r['i'], r['a'], r['j'],
                  fmt([r['cue'], y[j], pred[j, 1], pred[j, 2]]))


if __name__ == '__main__':
    groups = parent.load(sys.argv[1])
    main = select(groups)
    print('date n distinct_A own both cue [older] gain slope')
    run(main, 'main')
    run([r for r in main if np.isfinite(r['older'])], 'same_age_range', older=True)
    earlier = [r for r in main if np.isfinite(r['before'])]
    run(earlier, 'forward_matched')
    run(earlier, 'backward', target='before')
    run(select(groups, guard=True), 'quality')
    run(select(groups, age=60), 'age60')
    for s in (-10, 10):
        run(select(groups, shift=s), f'clock{s}')
