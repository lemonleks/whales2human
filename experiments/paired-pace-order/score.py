"""Decompose T-2930 on reciprocal issues. Run from the repository root."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from random import Random
from statistics import fmean, quantiles

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'forward-pace'))
from tracks import FILES, issue, match, read, verify

WEIGHTS = ((.7, .7), (.7, .5), (.9, .7), (.9, .5))


def losses(i, y, z):
    m = (i.b.log + i.a.log) / 2
    g = (i.b.log - i.a.log) / 2
    actual = (y.log - z.log) / 2
    pair = []
    for u, v in WEIGHTS:
        center = i.c + u * (m - i.c)
        pair.append(50 * (abs(y.log - (center + v*g)) + abs(z.log - (center - v*g))))
    gap = [100 * abs(actual - v*g) for v in (.7, .5, 0, -.5)]
    masked = 100 * abs((y.log + z.log)/2 - (.7*m + .3*i.c)) >= max(gap[:2])
    order = 'tie' if not g*actual else 'kept' if g*actual > 0 else 'flipped'
    return (*pair, *gap, int(masked), order)


def reciprocal(sent):
    selected = {i.b.line: i.a.line for i in sent}
    return [i for i in sent if i.b.line < i.a.line and selected.get(i.a.line) == i.b.line]


def audit():
    verify()
    counts, outcomes, changes = Counter(), Counter(), Counter()
    weeks, dates = defaultdict(list), defaultdict(list)
    checked, strict, rows = [], [], []
    for name in FILES:
        files = read(name)
        sent, totals = issue(name, files)
        counts.update(totals)
        by_line = {i.b.line: i for i in sent}
        when = {w.line: t for t, group in files.items() for w in group}
        pairs = reciprocal(sent)
        keys = {(i.b.line, i.a.line) for i in pairs}
        for i in pairs:
            j = by_line[i.a.line]
            prefix = {t: group for t, group in files.items() if t <= i.t}
            for dummy in (False, True):
                if dummy:
                    prefix[i.t + timedelta(seconds=600)] = files[i.t]
                repl = [x for x in issue(name, prefix)[0] if x.t == i.t]
                assert i in repl and j in repl
            (s, y), (r, z) = orig = [match(k, files) for k in (i, j)]
            for shift in (-60, 60):
                shifted = [match(k, files, shift=shift) for k in (i, j)]
                changes[shift] += shifted != orig
            day = i.t.date()
            week = weeks[i.week]
            row = [name, day, i.b.line, i.a.line, s, r,
                   y.line if y else '', z.line if z else '']
            if not (y and z):
                status = 'one' if y or z else 'neither'
            elif when[y.line] != when[z.line]:
                status = 'apart'
            else:
                assert y != z
                status = 'joint'
            outcomes[status] += 1
            row.append(status)
            if status == 'joint':
                again = tuple(sorted((y.line, z.line))) in keys
                values = losses(i, y, z)
                gain = values[0] - values[1]
                week.append(gain)
                dates[day].append(gain)
                checked.append(values)
                if again:
                    strict.append(gain)
                row.extend([int(again), *(f'{v:.9f}' for v in values[:8]), *values[8:]])
            rows.append(row)

    with (HERE / 'pairs.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        header = ('deployment date B A B_status A_status B_next A_next outcome '
                  'reciprocal_again H G M Q gap70 gap50 gap0 swap masked order').split()
        w.writerow(header)
        for row in rows:
            w.writerow(row + [''] * (len(header)-len(row)))

    print('Starting tracks', sum(counts.values()), dict(counts))
    print('Nonreciprocal directions', counts['issued'] - 2*len(rows))
    print('Pairs', len(rows), 'dates', len({r[1] for r in rows}), 'weeks', len(weeks),
          dict(outcomes), 'changed pairs under shifts', dict(changes))
    if not checked:
        print('Inconclusive')
        return
    print('Joint checks', len(checked), 'dates', len(dates), 'weeks', sum(map(bool, weeks.values())))
    print('H G M Q gap70 gap50 gap0 swap')
    print(*(f'{fmean(col):.6f}' for col in list(zip(*checked))[:8]))
    print('Masked', sum(v[8] for v in checked), dict(Counter(v[9] for v in checked)))
    for x, y in [(0, 1), (2, 3), (0, 2), (0, 3)]:
        gains = [v[x] - v[y] for v in checked]
        print('HGMQ'[x], 'minus', 'HGMQ'[y], f'{fmean(gains):+.6f}', 'win tie loss',
              sum(g > 1e-10 for g in gains), sum(abs(g) <= 1e-10 for g in gains),
              sum(g < -1e-10 for g in gains))
    print('Stricter returns', len(strict), 'gain', f'{fmean(strict):+.6f}' if strict else 'NA')
    print('Equal date gain', f'{fmean(map(fmean, dates.values())):+.6f}')
    print('Date pairs gain gain_without_date')
    for d, vals in sorted(dates.items()):
        other = [g for t, gs in dates.items() if t != d for g in gs]
        print(d, len(vals), f'{fmean(vals):+.6f}', f'{fmean(other):+.6f}' if other else 'NA')
    rng = Random(2930)
    draws = []
    for _ in range(10000):
        sample = [g for w in rng.choices(sorted(weeks), k=len(weeks)) for g in weeks[w]]
        if sample:
            draws.append(fmean(sample))
    q = quantiles(draws, n=40, method='inclusive')
    print('95% week interval', f'{q[0]:+.6f}', f'{q[-1]:+.6f}', 'empty', 10000-len(draws))


if __name__ == '__main__':
    audit()
