"""Audit synthetic channel counts and paired intervals from saved decisions.

Run with Python -I -B and three paths (archive, counts CSV, contrasts CSV).
All three inputs are read only. No detector or simulation is run here.
"""
from collections import Counter
import csv
from importlib.util import module_from_spec, spec_from_file_location
from math import isclose
from pathlib import Path
import sys

import numpy as np


# Use the frozen sibling classifier even when Python runs in isolated mode.
_spec = spec_from_file_location('recount', Path(__file__).with_name('recount.py'))
recount = module_from_spec(_spec)
_spec.loader.exec_module(recount)

FAMILIES = ('W2', 'P5')
CONTRASTS = (('R', 'B'), ('S', 'B'), ('S', 'R'))
CONTRAST_HEADER = 'method,ref,mode,family,lost,gained,delta,lo,hi'.split(',')


def _read_rows(path, header, nkeys):
    rows = {}
    with open(path, encoding='ascii', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != header:
            raise ValueError(f'{path} has an unexpected header')
        for line, row in enumerate(reader, 2):
            key = tuple(row[:nkeys])
            if len(row) != len(header) or key in rows:
                raise ValueError(f'{path} line {line} has bad width or duplicate key {key}')
            rows[key] = row[nkeys:]
    return rows


def _check(rows, key, header, expected):
    if key not in rows:
        raise ValueError(f'Missing row {key}')
    fields = rows.pop(key)
    for name, value, target in zip(header[len(key):], fields, expected, strict=True):
        if name in ('delta', 'lo', 'hi'):
            match = isclose(float(value), target, rel_tol=0, abs_tol=1e-8)
        else:
            match = int(value) == target
        if not match:
            raise ValueError(f'{key} {name} has {value}, expected {target}')


def _tally(labels, times, truth, family):
    """Classify both directions and retain one signed integer flag per background."""
    counts = Counter()
    pairs = np.empty(len(truth), dtype=np.int8)
    for i, centers in enumerate(truth):
        row = labels[i].tolist()
        counts['background'] += int(row[0] >= 0)
        counts['edges'] += int(row[1] >= 0)
        forward = recount.classify(2*family, 'f', row, times[i], centers, counts)
        reverse = recount.classify(2*family+1, 'r', row, times[i], centers, counts)
        state = forward + reverse
        counts[state] += 1
        counts[recount.CATEGORY.get(state, 'wrong')] += 1
        pairs[i] = state == 'CC'
    return counts, pairs


def _changes(current, reference):
    # Subtract flags before summing so that gains cannot cancel losses.
    change = current - reference
    return np.count_nonzero(change == -1), np.count_nonzero(change == 1), change


def _interval(change, even, odd):
    """Index the same paired backgrounds for every cell and comparison."""
    totals = change[even].sum(axis=1) + change[odd].sum(axis=1)
    lo, hi = np.percentile(100*totals/len(change), (2.5, 97.5), method='linear')
    return 100*int(change.sum())/len(change), lo, hi


def verify(path, counts_path, contrasts_path):
    """Return True on exact count and key agreement and interval agreement to 1e-8 pp."""
    with np.load(path, allow_pickle=False) as data:
        methods = tuple(data['methods'].astype(str).tolist())
        modes = tuple(data['modes'].astype(str).tolist())
        labels, times, truth = (data[key] for key in ('labels', 'times', 'truth'))
    n = len(truth)
    if methods not in (('B',), ('B', 'R', 'S')):
        raise ValueError(f'Unexpected methods {methods}')
    if not modes or len(set(modes)) != len(modes) or not all(modes):
        raise ValueError('Missing or duplicate modes')
    if (not n or truth.shape != (n, 4, 5) or
            labels.shape != (len(methods), n, len(modes), 30) or
            times.shape != labels.shape + (5,)):
        raise ValueError('Unexpected decision archive dimensions')
    if not np.isin(labels, (-2, -1, 0, 1, 2, 3)).all():
        raise ValueError('Unknown decision label')

    counts = _read_rows(counts_path, recount.HEADER, 3)
    contrasts = _read_rows(contrasts_path, CONTRAST_HEADER, 4)
    comparisons = CONTRASTS if len(methods) > 1 else ()
    if comparisons:
        if n % 2:
            raise ValueError('Paired resampling requires even background count')
        rng = np.random.Generator(np.random.PCG64(83643201))
        even = 2*rng.integers(0, n//2, size=(10000, n//2))
        odd = 2*rng.integers(0, n//2, size=(10000, n//2)) + 1

    for j, mode in enumerate(modes):
        for family, name in enumerate(FAMILIES):
            pairs = {}
            for m, method in enumerate(methods):
                tally, pairs[method] = _tally(labels[m, :, j], times[m, :, j], truth, family)
                tally['lost'], tally['gained'], _ = _changes(pairs[method], pairs['B'])
                expected = [tally[field] for field in recount.HEADER[3:]]
                _check(counts, (method, mode, name), recount.HEADER, expected)
            for method, ref in comparisons:
                lost, gained, change = _changes(pairs[method], pairs[ref])
                expected = (lost, gained, *_interval(change, even, odd))
                _check(contrasts, (method, ref, mode, name), CONTRAST_HEADER, expected)
    if counts or contrasts:
        raise ValueError(f'Unexpected row {next(iter(counts or contrasts))}')
    return True


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('Supply decision archive, counts CSV and contrasts CSV')
    verify(*sys.argv[1:])
