"""Use strictly pre-onset pressure at every issue. Outcomes choose no predictors."""
from collections import Counter
import csv
from pathlib import Path
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel

LEADS = np.arange(301)
LABELS = ['tp', 'fn', 'tn', 'fp', 'abstain']


def project(track, j0, k, leads=LEADS):
    j = j0 - leads
    valid, leaks = track.history(j)
    last = track.p[np.maximum(j, 0)]
    change = last - track.p[np.maximum(j-600, 0)]
    trend = [np.maximum(0., last+(i-j)*change/600) for i in (k, k+600)]
    return valid, leaks, trend, [last, last]


def close(c, r):
    return abs(c[0]-r[0]) - abs(c[1]-r[1])


def forecast(c, r, state):
    jc, kc, jr, kr = state
    active_c, backfill_c, fc, hc = project(c, jc, kc)
    active_r, backfill_r, fr, hr = project(r, jr, kr)
    valid = active_c & active_r
    actual_c, actual_r = [[q.p[k], q.p[k+600]] for q, k in ((c, kc), (r, kr))]
    parent_c, parent_r = [[q.p[k], max(0., 2*q.p[k]-q.p[k-600])] for q, k in ((c, kc), (r, kr))]
    return dict(valid=valid, leaks=backfill_c | backfill_r, y=close(actual_c, actual_r),
                both=close(fc, fr), caller=close(fc, hr), other=close(hc, fr),
                hold=np.zeros(len(LEADS)), parent=np.full(len(LEADS), close(parent_c, parent_r)),
                swap_c=close(actual_c, fr), swap_r=close(fc, actual_r))


def confusion(result, method='both'):
    v = result['valid'] if method != 'parent' else np.ones_like(LEADS, dtype=bool)
    truth, predicted = result['y'] >= 10, result[method] >= 10
    return np.stack((v & truth & predicted, v & truth & ~predicted,
                     v & ~truth & ~predicted, v & ~truth & predicted, ~v), axis=-1).astype(int)


def profile(rows, method='both'):
    tab = np.zeros((len(LEADS), 5), dtype=int)
    err = np.zeros(len(LEADS))
    for x in rows:
        result = x['result']
        m = confusion(result, method)
        tab += m
        err += np.where(m[:, 4] == 0, np.abs(result['y'] - result[method]), 0.)
    n = len(rows)-tab[:, 4]
    return tab, np.divide(err, n, out=np.full_like(err, np.nan), where=n>0)


def runs(ok):
    first_fail, successes = np.flatnonzero(~ok), np.flatnonzero(ok)
    last = first_fail[0]-1 if len(first_fail) else len(ok)-1
    return (f'{last/10:.1f}' if last >= 0 else 'none',
            f'{successes[-1]/10:.1f}' if len(successes) else 'none', int(sum(ok)))


def clean_profile(tab):
    return (tab.sum(axis=1)>0) & (tab[:, [1, 3, 4]].sum(axis=1)==0)


def disjoint(rows):
    out = []
    end = {}
    for q in rows:
        if not q['result']['valid'].all():
            continue
        prev = end.get(q['day'], (-1, -1))
        if all(j-900 > k for j, k in zip(q['j'], prev)):
            out.append(q)
            end[q['day']] = tuple(k+600 for k in q['k'])
    return out


def describe(name, rows, methods=('both',)):
    print('sample', name, 'total positive negative dates', len(rows),
          sum(int(q['result']['y'] >= 10) for q in rows), sum(int(q['result']['y'] < 10) for q in rows),
          len({q['day'] for q in rows}))
    if not rows:
        return
    for m in methods:
        tab, mae = profile(rows, m)
        for k in ([0] if m == 'parent' else [0, 300]):
            print('end' if m == 'parent' else f'{k/10:.1f}', m, *tab[k], f'{mae[k]:.6f}')
        if m == 'both':
            print('perfect through / last / total', *runs(clean_profile(tab)))


def faults(rows, k):
    codes = Counter()
    for q in rows:
        result = q['result']
        truth = result['y'] >= 10
        if not result['valid'][k] or truth == (result['both'][k] >= 10):
            continue
        c, r = ((result['swap_'+who][k] >= 10) == truth for who in ('c', 'r'))
        key = 'either' if c and r else 'C' if c else 'R' if r else 'joint'
        codes[key] += 1
        print('miss', k, q['day'], q['line'], 'FN' if truth else 'FP', key)
    print('repair C R either joint', k, *(codes[m] for m in ('C', 'R', 'either', 'joint')))


def error_rate(rows, k):
    m = profile(rows)[0][k]
    return (m[1]+m[3])/sum(m[:4]) if sum(m[:4]) else np.nan


def run(csv_path, folder, target):
    inputs = panel.load(csv_path, folder)
    days, pooled = {}, []
    print('gates | listed unmasked mapped full deep gap')
    print('scores | lead_s method TP FN TN FP abstain MAE_m')
    for variant in (-1, 0, 1):
        stack = []
        for pair in panel.cfg.PAIRS:
            day = pair[0]
            cnt, rows = panel.panel(pair, *inputs, direction=variant)
            for x in rows:
                x['result'] = forecast(x['c'], x['r'], x['state'])
            print('gates', variant, day, *(cnt[k] for k in 'listed unmasked mapped window deep gap'.split()))
            stack.extend(rows)
            if variant == 0:
                days[day] = rows
                pooled.extend(rows)
        if variant:
            describe('camera '+str(variant), stack, ('parent', 'both'))
    print('history abstentions due to repair', sum(q['result']['leaks'].sum() for q in pooled))
    describe('nominal', pooled, ('parent', 'both', 'caller', 'other', 'hold'))
    for day, rows in days.items():
        describe(day, rows, ('parent', 'both', 'caller', 'other'))
    describe('no earlier listed onset', [q for q in pooled if q['clean']])
    independent = disjoint(pooled)
    describe('no shared samples', independent)
    print('no shared samples by date', *(sum(r['day'] == day for r in independent) for day in days))
    for k in [0, 300]:
        faults(pooled, k)
        for omit in ['none', *days]:
            rates = [error_rate(rows, k) for day, rows in days.items() if day != omit]
            print('equal date error', k, 'omit', omit, f'{fmean(rates):.8f}')
    with target.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['group', 'lead_ticks', *LABELS, 'mae_m'])
        for name, rows in [('all', pooled), *days.items()]:
            tab, mae = profile(rows)
            for k in LEADS:
                out.writerow([name, k, *tab[k], f'{mae[k]:.8f}'])


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
