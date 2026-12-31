"""Audit the preregistered ranking from aggregate counts, using only stdlib.

Run with assertions enabled and a split name. Each criterion counts the number
of cells that fail it. A cell can fail more than one criterion.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SIZES = dict(check=8, cal=100, dev=120, test=400)
MODES = ('solo198', 'solo200', 'solo202', 'lag4-198', 'lag4-200', 'lag4-202',
         'lag8-198', 'lag8-200', 'lag8-202', 'weak202', 'burst202', 'echo202')
CELLS = set(product(MODES, ('W2', 'P5')))
GRID = {m+f for m in 'ABC' for f in ('3.25', '3.75', '4.25')}


def readers(path):
    selected = json.loads((HERE / path).read_text(encoding='ascii'))['readers']
    names = [m + format(f, '.2f') for m, f in selected]
    assert set(names) <= GRID and len(set(names)) == len(names)
    assert all(Fraction(str(f)) == Fraction(key[1:]) for (_, f), key in zip(selected, names))
    return set(names)


def tables(split):
    data = defaultdict(dict)
    with (HERE / (split+'-counts.txt')).open(encoding='ascii', newline='') as file:
        for row in csv.DictReader(file):
            method = row.pop('method')
            cell = row.pop('mode'), row.pop('family')
            assert cell not in data[method]
            data[method][cell] = {k: int(v) for k, v in row.items()}
    methods = GRID
    if split == 'dev':
        methods = readers('calibration.txt')
        assert sorted(m[0] for m in methods) == list('ABC')
    if split == 'test':
        methods = readers('selection.txt')
        assert len(methods) == 1
    assert set(data) == methods | {'D2'}
    n = SIZES[split]
    for name, rows in data.items():
        assert set(rows) == CELLS
        for cell, row in rows.items():
            shared = rows[cell[0], 'W2']
            assert all(row[k] == shared[k] for k in ('background', 'edges'))
            old = data['D2'][cell]['pairs']
            assert row['pairs'] == old - row['lost'] + row['gained']
            assert row['lost'] <= old and row['gained'] <= n - old
            if name == 'D2':
                assert row['lost'] == row['gained'] == 0
    return data


def assess(row, n):
    """Derive denominators and outcomes from the nine joint counts."""
    assert min(row.values()) >= 0
    joint = {a+b: row[a+b] for a, b in product('RCW', repeat=2)}
    assert sum(joint.values()) == n
    assert all(row[k] == row[v] for k, v in
               [('pairs', 'CC'), ('forward', 'CR'), ('reverse', 'RC'), ('refused', 'RR')])
    wrong = sum(v for k, v in joint.items() if 'W' in k)
    assert row['wrong'] == wrong
    f, r = (sum(v for k, v in joint.items() if k[i] != 'R') for i in (0, 1))
    issued = f + r
    one = sum(v for k, v in joint.items() if k.count('R') == 1)
    right = sum(v * k.count('C') for k, v in joint.items())
    assert (f, r, 2*n-issued, right) == tuple(row[k] for k in
                                             ('issued_f', 'issued_r', 'abstain', 'right'))
    assert row['span_ok'] <= issued
    assert max(row[k] for k in ('swap_f', 'swap_r', 'background', 'edges')) <= n
    safety = {k: Fraction(100*row[k], n)-1 for k in ('wrong', 'background', 'edges')}
    controls = {'swap': row['swap_f'] + row['swap_r']}
    controls.update({k: row[k] for k in ('miss1', 'miss2', 'miss3', 'miss4', 'miss5')})
    for k, v in controls.items():
        assert v <= 2*n
        safety[k] = Fraction(100*v, 2*n)-2
    failed = {k for k, excess in safety.items() if excess > 0}
    if Fraction(row['CC'], n) < Fraction(9, 10):
        failed.add('pairs')
    if issued == 0 or Fraction(right, issued) < Fraction(99, 100):
        failed.add('accuracy')
    if issued == 0 or Fraction(row['span_ok'], issued) < Fraction(95, 100):
        failed.add('span')
    if Fraction(one, n) > Fraction(5, 100):
        failed.add('unilateral')
    if Fraction(abs(f-r), n) > Fraction(2, 100):
        failed.add('direction')
    return safety, failed


def rank(name, rows, n):
    excesses = {}
    counts = Counter()
    failures = 0
    coverage = {}
    for (mode, family), row in rows.items():
        cell = mode + '/' + family
        coverage[cell] = row['pairs']
        safety, failed = assess(row, n)
        failures += bool(failed)
        counts.update(failed)
        for key, value in safety.items():
            excesses[cell + '/' + key] = value
    excess = max(Fraction(0), max(excesses.values()))
    fewest = min(coverage.values())
    total = sum(coverage.values())
    low = sorted(k for k, v in coverage.items() if v == fewest)
    high = sorted(k for k, v in excesses.items() if v == excess and excess > 0)
    reasons = ','.join(f'{k}={counts[k]}' for k in sorted(counts))
    print(f'{name} excess_pp={excess} min_pairs={fewest}/{n} failed={failures}/24 '
          f'total_pairs={total}/{24*n} worst_pairs={",".join(low)} '
          f'worst_excess={",".join(high) or "-"} failures={reasons or "-"}')
    return excess, -fewest, failures, -total


def main(split):
    data = tables(split)
    ranks = {k: rank(k, v, SIZES[split]) for k, v in data.items()}
    del ranks['D2']
    if split == 'cal':
        chosen = {min((m for m in ranks if m.startswith(letter)),
                      key=lambda m: (ranks[m], -Fraction(m[1:]))) for letter in 'ABC'}
        stored = readers('calibration.txt')
    elif split == 'dev':
        chosen = {min(ranks, key=lambda m: (ranks[m], m[0]))}
        stored = readers('selection.txt')
    else:
        return
    assert chosen == stored, (chosen, stored)
    print(split, 'verified', *sorted(chosen))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2 or sys.argv[1] not in SIZES:
        raise SystemExit('Enable assertions and supply check, cal, dev or test')
    main(sys.argv[1])
