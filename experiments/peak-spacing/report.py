"""Recompute the planned contrasts from the per-slot audit, without audio."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

import numpy as np


def indexset(row, name):
    return set(map(int, row[name].split()))


def summarize(path):
    days = defaultdict(dict)
    blocks = defaultdict(list)
    full = defaultdict(list)
    panels = {}
    pooled = defaultdict(lambda: np.zeros(7, dtype=int))
    coverage = True
    expected = {(r['block'], r['date'], r['role']): r['panel']
                for r in csv.DictReader(Path(__file__).with_name('files.csv').open())
                if r['role'] != 'donor'}
    for r in csv.DictReader(path.open()):
        b, d, role = r['block'], r['date'], r['role']
        panel = expected.pop((b, d, role))
        assert panel == r['panel']
        panels[b] = panel
        sham = indexset(r, 'sham30') | indexset(r, 'sham3')
        left = set(range(200)) - sham
        long = indexset(r, 'miss30')
        short = indexset(r, 'miss3')
        assert (sham | long | short) <= set(range(200))
        counts = [len(left), len(left - long), len(left - short),
                  len(left & long - short), len(left & short - long)]
        assert counts == [int(r[k]) for k in 'kept hits30 hits3 gained lost'.split()]
        n, h30, h3, _, _ = counts
        coverage &= n >= 150
        pooled[panel, role] += counts + [int(r['peaks30']), int(r['peaks3'])]
        days[b, d][role] = (100 * (h3 - h30) / n, (len(long) - len(short)) / 2)
    assert not expected and len(days) == 46
    print('block date marked control difference all-slots (percentage points)')
    for (b, d), pair in sorted(days.items()):
        m, c = pair['marked'], pair['control']
        blocks[b].append(m[0] - c[0])
        full[b].append(m[1] - c[1])
        print(b, d, f'{m[0]:.3f} {c[0]:.3f} {m[0]-c[0]:+.3f} {m[1]-c[1]:+.3f}')
    print('panel role kept hits30 hits3 gained lost original-peaks30 original-peaks3')
    for (panel, role), sums in sorted(pooled.items()):
        print(panel, role, *sums)
        if role == 'control':
            coverage &= sums[1] >= .80 * sums[0]

    values = {b: mean(blocks[b]) for b in sorted(blocks)}
    for b, v in values.items():
        print(b, len(blocks[b]), f'{v:+.4f}')
    x = np.array(list(values.values()))
    assert len(x) == 10
    boot = np.random.default_rng(2666).integers(0, 10, size=(100000, 10))
    lo, hi = np.quantile(x[boot].mean(axis=1), [.025, .975])
    all_slots = mean(mean(a) for a in full.values())
    print(f'Main {x.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], all slots {all_slots:+.4f}')
    print('Leave one block out', np.round((x.sum() - x) / 9, 4))
    guards = [all_slots]
    for level in ['A', 'B']:
        guards.append(mean(v for b, v in values.items() if panels[b] == level))
        print(level, f'{guards[-1]:+.4f}')
    for site in sorted({b.split('-20')[0] for b in blocks}):
        guards.append(mean(v for b, v in values.items() if not b.startswith(site)))
        print('Without', site, f'{guards[-1]:+.4f}')
    verdict = 'inconclusive'
    if coverage and hi < 5:
        verdict = 'retire'
    if coverage and x.mean() >= 5 and lo > 0 and min(guards) > 0:
        verdict = 'support'
    print('Coverage', bool(coverage), 'verdict', verdict)


if __name__ == '__main__':
    summarize(Path(sys.argv[1]))
