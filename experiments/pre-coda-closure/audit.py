"""Independent state certificate and measurement diagnostics, no forecast imports."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inverse as q


def incidence(span, index):
    return 2*index[span.lo]+int(not span.left), 2*index[span.hi]+int(span.right)


def anchors(file):
    with file.open(newline='') as f:
        return {(r[0], int(r[1])): r[2:] for r in list(csv.reader(f))[1:]}


def verify(label, b, p, source, table):
    for k in range(301):
        assert np.array_equal(b[k], np.array(source[label, k], dtype=int)), (label, k, b[k])
        a = table[label, k]
        assert np.array_equal(p[k, :5], np.array(a[:5], dtype=int)), (label, k, a, p[k])
        assert abs(float(a[5])-p[k, 5]/sum(p[k, :5])) < 5.2e-9, (label, k)


def measured(states, data):
    tables = []
    margin = 1e6
    for v in states:
        c, r = q.actual(v.c, data), q.actual(v.r, data)
        x, y = q.predicted(v.c, data), q.predicted(v.r, data)
        obs = q.reduction(c, r)
        proj = q.reduction(x.clip(min=0), y.clip(min=0))
        margin = min(margin, abs(obs-10), min(abs(proj-10)))
        flag = obs >= 10
        wrong = (proj >= 10) != flag
        tables.append((v, flag, wrong, obs, proj, (q.reduction(x, y) >= 10) != (proj >= 10)))
    assert margin > 1e-8, 'Use rational pressure arithmetic for a near-tie'
    print('min absolute threshold margin in m', f'{margin:.10f}')
    return tables


def nom(tables, data):
    p = np.zeros((301, 6))
    rows = [r for r in tables if r[0].span.includes(0)]
    moves = np.zeros((2, 2, 2))
    for v, truth, errors, obs, pred, floor_effect in rows:
        for i in range(301):
            actual, forecast = q.scalar(v, data, i)
            assert actual == obs and abs(pred[i]-forecast) < 1e-9
            p[i, (0 if truth else 2) + int(errors[i])] += 1
            p[i, 5] += abs(forecast-actual)
        for tag, tr in enumerate((v.c, v.r)):
            movement = np.diff(q.actual(tr, data)).item()
            for h, k in enumerate((0, 300)):
                guess = np.diff(q.predicted(tr, data)[:, k].clip(min=0)).item()
                moves[tag, h] += [abs(movement-guess), abs(movement)]
    return p, moves, len(rows)


def cohort(tables, index):
    start, end = 0, 2*len(index)-1
    cells, labels = defaultdict(list), defaultdict(set)
    for v, truth, *_ in tables:
        cells[v.line].append(incidence(v.span, index))
        labels[v.line].add(truth)
    stable = set()
    for line, intervals in cells.items():
        cuts = sorted(intervals)
        assert all(x < y for x, y in cuts)
        assert all(t <= u for (_, t), (u, _) in zip(cuts, cuts[1:]))
        if sum(b-a for a, b in cuts) == end-start:
            stable.add(line)
    return stable, {k for k in stable if len(labels[k]) == 1}, labels


def describe_errors(tables, data, labels, center, fixed):
    kinds, sizes, witnesses = defaultdict(set), defaultdict(F), {}
    for v, truth, misses, obs, pred, _ in tables:
        if not misses.any():
            continue
        c, r = q.actual(v.c, data), q.actual(v.r, data)
        x = q.predicted(v.c, data).clip(min=0)
        y = q.predicted(v.r, data).clip(min=0)
        order = 'cross' if (c[0]-r[0])*(c[1]-r[1]) < 0 else 'same'
        for i in (0, 146, 300):
            if not misses[i]:
                continue
            replace_c = (q.reduction(c, y[:, i]) >= 10) == truth
            replace_r = (q.reduction(x[:, i], r) >= 10) == truth
            who = 'either' if replace_c and replace_r else 'C' if replace_c else 'R' if replace_r else 'joint'
            key = v.line, i, 'FN' if truth else 'FP', order, who
            sizes[key] += v.span.length()/10
            kinds[v.line].add(i)
            shift = (v.span.lo+v.span.hi)/2
            if key not in witnesses or shift < witnesses[key][0]:
                witnesses[key] = shift, obs, pred[i]
    for line in sorted(kinds):
        print('row', line, 'always eligible', line in fixed, 'observed classes', sorted(map(int, labels[line])))
    for key in sorted(sizes):
        delta, actual, y = witnesses[key]
        print('error', *key, 'seconds', f'{float(sizes[key]):.9f}',
              'example offset observed projected', f'{center+float(delta)/10:.10f} {actual:.5f} {y:.5f}')


def date(pair, raw, data, dest):
    states = list(q.all_states(pair, raw, data))
    label, _, _, center, edge = pair
    print('date', label, 'feasible states', len(states))
    tables = measured(states, data)
    nominal, moves, number = nom(tables, data)
    limits = sorted({z for s in states for z in s.span[:2]} | {-F(int(edge*10)), F(int(edge*10))})
    idx = {x: j for j, x in enumerate(limits)}
    fixed, invariant, labels = cohort(tables, idx)
    print('eligible union common invariant', len(labels), len(fixed), len(invariant))
    n = 2*len(limits)
    delta = np.zeros((n, 2), dtype=np.int16)
    positive = np.zeros((n, 301), dtype=np.int16)
    negative = np.zeros_like(positive)
    selected = np.zeros((2, n, 301), dtype=np.int16)
    floor = set()
    for v, y, misses, _, _, moved in tables:
        a, b = incidence(v.span, idx)
        delta[a, int(y)] += 1
        delta[b, int(y)] -= 1
        if moved.any():
            floor.add(v.line)
        if not misses.any():
            continue
        mask = positive if y else negative
        mask[a] += misses
        mask[b] -= misses
        for use, group in zip(selected, (fixed, invariant)):
            if v.line in group:
                use[a] += misses
                use[b] -= misses
    def counts(matrix):
        return matrix.cumsum(axis=0, dtype=np.int16)[:-1]
    neg, pos = counts(delta).T
    fn, fp = counts(positive), counts(negative)
    err = fn+fp
    # Each bound is marginal for a common offset across all rows in a date.
    cols = [((neg+pos)[:, None]), pos[:, None], pos[:, None]-fn, fn,
            neg[:, None]-fp, fp, np.zeros((1, 1), dtype=int), err]
    bounds = np.column_stack([np.broadcast_to(op(c, axis=0), 301)
                              for op in (np.min, np.max) for c in cols])
    lengths = np.zeros(n-1)
    lengths[1::2] = [float((v-u)/10) for u, v in zip(limits, limits[1:])]
    assert abs(sum(lengths)-2*edge) < 1e-8
    for k in (0, 146, 300):
        print('any error offset length', k, f'{lengths[err[:, k] > 0].sum():.9f}', 'of', int(2*edge))
    print('unclipped changes for lines', len(floor), *sorted(floor))
    picked = [counts(a) for a in selected]
    for variant, arr in zip(('common', 'invariant'), picked):
        print(variant, 'worst mistakes at ticks 0 146 300',
              *(int(max(arr[:, k])) for k in (0, 146, 300)), 'perfect leads', sum(arr.max(axis=0) == 0))
    describe_errors(tables, data, labels, center, fixed)
    for k in range(301):
        dest.writerow([label, k, int(2*edge), f'{lengths[err[:, k] > 0].sum():.9f}',
                       *(int(a[:, k].max()) for a in picked)])
    return bounds, nominal, moves, number


def motion(key, moves, n):
    for tag, data in zip(('C', 'R'), moves):
        print('displacement MAE', key, tag, 'trend hold at 0 then 30',
              *(f'{x/n:.5f}' for x in data.ravel()))


def run(csv_path, folder, saved, profile, dest):
    raw, data = q.calls(csv_path), q.pressure(folder)
    source, table = anchors(saved), anchors(profile)
    all_b, all_p, all_m, n = 0, 0, 0, 0
    with dest.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['date', 'lead_ticks', 'clock_span_s', 'any_error_span_s', 'common_max', 'invariant_max'])
        for pair in q.cfg.PAIRS:
            b, p, m, size = date(pair, raw, data, writer)
            verify(pair[0], b, p, source, table)
            motion(pair[0], m, size)
            all_b, all_p, all_m, n = all_b+b, all_p+p, all_m+m, n+size
    verify('all', all_b, all_p, source, table)
    motion('all', all_m, n)
    print('Independent nominal counts, MAE and all bound columns agree at 301 leads in 3 dates and pooled.')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
