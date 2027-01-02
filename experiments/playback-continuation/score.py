"""Forecast recorded group activity from Rendell (2003), table 5.1. No source rows printed."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import product
from math import comb, prod
from pathlib import Path
from statistics import fmean
import sys
from typing import NamedTuple


class Bout(NamedTuple):
    group: int
    date: str
    stimulus: str
    earlier: int
    recent: int
    after: int
    spaced: bool


def load(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != '9adcab96e2e433d7cf52ae71cde56335908dad4ecebfc9ed91f293ba42261e4d':
        raise ValueError('Expected the #3914 private transcription; see README')
    previous = None
    bouts = []
    for r in csv.DictReader(data.decode('ascii').splitlines(), delimiter='\t'):
        t = datetime.fromisoformat(r['start'])
        spaced = previous is None or t.date() != previous.date() or (t-previous).total_seconds() >= 60
        previous = t
        bouts.append(Bout(int(r['group']), str(t.date()), r['stimulus'], int(r['n1']) > 0,
                          int(r['n2']), int(r['n3']) > 0, spaced))
    return bouts


def fmt(*values):
    return ' '.join(f'{v:.6f}' for v in values)


def score(rows, name='', *, reverse=False, count=False, details=False):
    # Within each fold, only training groups contribute to either rate.
    groups = sorted({r.group for r in rows})
    if len(groups) < 2:
        if name:
            print(name, 'unsupported')
        return None
    folds = []
    empty = [0, 0]
    for group in groups:
        history = defaultdict(list)
        stimulus = defaultdict(list)
        test = Counter()
        for r in rows:
            h, y = (r.after, r.earlier) if reverse else (r.earlier, r.after)
            key = (int(h), count and r.recent >= 2)
            if r.group == group:
                test[r.date, key, r.stimulus, int(y)] += 1
            else:
                history[key].append(y)
                stimulus[key, r.stimulus].append(y)
        loss = [0., 0.]
        for (day, key, label, y), n in sorted(test.items()):
            fits = history[key], stimulus[key, label]
            rates = [(sum(v)+1)/(len(v)+2) for v in fits]
            errors = [(p-y)**2 for p in rates]
            for i in range(2):
                loss[i] += n * errors[i]
                if not fits[i]:
                    empty[i] += n
            if details:
                print('cell', name, group, day, key[0], label, y, n, *map(len, fits), fmt(*rates, *errors))
        size = test.total()
        a, b = (s / size for s in loss)
        folds.append((a, b))
        if name:
            print('group', name, group, sum(y*n for (*_, y), n in test.items()), size, fmt(a, b, a-b))
    a, b = map(fmean, zip(*folds))
    if name:
        print('mean', name, len(rows), len(groups), fmt(a, b, a-b), 'empty', *empty)
    return a, b, a-b


def allocations(cell):
    # Same history, date and exact preceding count. Only the number of
    # continuations assigned Short matters for these two forecasts.
    s = sum(r.stimulus == 'Short' for r in cell)
    ordered = sorted(cell, key=lambda r: not r.after)
    k = sum(r.after for r in ordered)
    for j in range(max(0, s-len(cell)+k), min(s, k)+1):
        labels = ['Short' if i < j or k <= i < k+s-j else 'Regular' for i in range(len(cell))]
        yield [r._replace(stimulus=t) for r, t in zip(ordered, labels)], comb(k, j)*comb(len(cell)-k, s-j)


def relabel(active, observed):
    cells = defaultdict(list)
    for r in active:
        cells[r.group, r.date, r.earlier, r.recent].append(r)
    choices = [list(allocations(cell)) for cell in cells.values()]
    mass = Counter()
    for combination in product(*choices):
        rows = [r for cell, _ in combination for r in cell]
        mass[score(rows)[2]] += prod(weight for _, weight in combination)
    total = mass.total()
    cumulative = 0
    for median in sorted(mass):
        cumulative += mass[median]
        if 2*cumulative >= total:
            break
    tail = sum(n for gain, n in mass.items() if gain >= observed-1e-12)
    print('reassignment: movable cells', sum(len(opts)>1 for opts in choices), 'of', len(cells),
          'placements', total, 'at least observed', tail, 'min median max', fmt(min(mass), median, max(mass)))
    return median


def main(path):
    both = [Bout(g, 'date', label, 0, 1, int(label == 'Short'), True)
            for g in (1, 2) for label in ('Regular', 'Short')]
    a, b, gain = score(both)
    assert a == .25 and abs(b-1/9) < 1e-12 and gain > 0
    assert score([r._replace(stimulus='Short') for r in both])[2] == 0
    rows = load(path)
    print('group stimulus quiet active')
    for (group, label), n in sorted(Counter((r.group, r.stimulus) for r in rows).items()):
        active_n = sum(r.recent > 0 for r in rows if (r.group, r.stimulus) == (group, label))
        print(group, label, n-active_n, active_n)
    eligible = [r for r in rows if r.stimulus != '+1']
    active = [r for r in eligible if r.recent]
    print('cell analysis group date H stimulus Y n training_H training_HS p_H p_HS loss_H loss_HS')
    print('group analysis group events n loss_H loss_HS gain')
    print('mean analysis n groups loss_H loss_HS gain empty_H empty_HS')
    quiet = score([r for r in eligible if not r.recent], 'quiet')
    assert fmt(*quiet[:2]) == '0.124349 0.084013'
    sizes = Counter(r.group for r in active)
    if len(sizes) < 3 or len({r.stimulus for r in active}) < 2 or len({r.after for r in active}) < 2:
        print('inconclusive: support')
        return
    gain = score(active, 'active', details=True)[2]
    reverse = score(active, 'reverse', reverse=True)[2]
    controls = [score(active, 'count', count=True), score([r for r in active if r.spaced], 'spaced')]
    omissions = [score([r for r in active if r.group != g], f'omit-{g}') for g in sorted(sizes)]
    print('largest group', min(sizes, key=lambda g: (-sizes[g], g)), 'omission range',
          fmt(min(o[2] for o in omissions), max(o[2] for o in omissions)))
    median = relabel(active, gain)
    if gain <= 1e-12:
        print('failed forecast')
    elif gain <= max(reverse, median)+1e-12 or not all(v and v[2] > 1e-12 for v in controls + omissions):
        print('unstable')
    else:
        print('descriptive lead only')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
