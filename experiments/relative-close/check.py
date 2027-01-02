"""Rebuild the main panel and check held-block predictions: check.py S19A.csv S06/ SCORES.tsv"""

import csv
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS.parent / 'tools'))
from s06 import FAULTS

S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PANEL = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'
JOIN = {'091': '090', '100': '097', '134': '133'}


class Call(NamedTuple):
    start: Decimal
    line: int
    focal: str
    gaps: tuple


class Case(NamedTuple):
    key: tuple
    signs: tuple
    y: float
    b0: float
    features: tuple


def verify(path, digest, size=None):
    if size is not None and path.stat().st_size != int(size):
        raise ValueError(f'wrong length: {path.name}')
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'wrong release: {path.name}')


def annotations(path):
    verify(path, S19A)
    onsets = defaultdict(list)
    streams = defaultdict(lambda: defaultdict(list))
    with path.open(newline='') as f:
        rows = csv.DictReader(f)
        for row in rows:
            tag, start = row['Tag'], Decimal(row['TsTo'])
            onsets[tag].append(start)  # all labels, even records ineligible for pairing
            stream = row['REC'], row['Bout'], int(row['Whale'])
            if stream[0] != 'sw061b00' and stream[2] > 1:
                gaps = tuple(Decimal(row[f'ICI{i}']) for i in range(1, 5))
                streams[tag][stream].append(Call(start, rows.line_num, row['Focal'], gaps))
    return onsets, streams


def sign(x):
    return (x > 0) - (x < 0)


def tag_cases(tag, onsets, streams, wear, p, fs):
    block = JOIN.get(tag[2:5], tag[2:5])
    onsets.sort()
    faults = [(round(Decimal(str(a)) * fs) - round(fs), round(Decimal(str(b)) * fs) + round(fs))
              for a, b in FAULTS.get(wear['tag'], ())]
    for calls in streams.values():
        repeats = Counter(c.start for c in calls)
        # Walk backwards. Never remove a failed prefix before forming adjacent pairs.
        for cur, prev in pairwise(sorted(calls, reverse=True)):
            if cur.focal != '0.0' or prev.focal != '0.0' or repeats[cur.start] + repeats[prev.start] != 2:
                continue
            lag = cur.start - prev.start
            if not 1 <= lag <= 10 or min(*cur.gaps, *prev.gaps) < Decimal('0.015'):
                continue
            old, new = sum(prev.gaps), sum(cur.gaps)
            if max(old, new) > 2 or old >= lag:
                continue
            t = cur.start + new
            if t - 42 < int(wear['on_whale_s']) or t + 7 > int(wear['off_whale_s']) - 30:
                continue
            if tag == 'sw091a' and t - 42 <= 6450 and t + 7 >= 6414:
                continue
            lo, hi = math.floor((t - 42) * fs), math.floor((t + 7) * fs)
            if any(lo <= b and hi >= a for a, b in faults):
                continue
            if hi >= p.size or not np.isfinite(p[lo:hi + 1]).all():
                continue

            g3, g4 = cur.gaps[2:]
            d = sign(prev.gaps[3] * g3 - prev.gaps[2] * g4)
            a = sign(g3 - g4)
            count = bisect_left(onsets, t) - bisect_left(onsets, t - 10)
            z = {s: float(p[math.floor((t + s) * fs)]) for s in (-20, -10, -5, -4, -3, -2, -1, 0, 1, 6)}
            motion = tuple(z[0] - z[s] for s in (-20, -10, -5, -1))
            b0 = abs(motion[2])
            x = (a, count, float(lag), math.log(old), *map(math.log, cur.gaps),
                 sum(abs(z[s] - z[s - 1]) for s in range(-4, 1)), b0 - abs(z[-5] - z[-10]),
                 *motion, *map(abs, motion), z[0] < 10, math.log1p(max(z[0], 0)), z[0])
            yield Case((block, tag, prev.line, cur.line), (d, a, sign(old - new)), abs(z[6] - z[1]), b0, x)


def rebuild(csv_path, folder):
    onsets, streams = annotations(csv_path)
    with (EXPERIMENTS / 'behaviour-labels/deployments.csv').open() as f:
        wear = {r['tag'][-4:]: r for r in csv.DictReader(f)}
    with (EXPERIMENTS / 'frame-qc/files.tsv').open() as f:
        files = {r[0].split('prh')[0]: r[:3] for r in csv.reader(f, delimiter='\t')}
    with localcontext() as ctx:
        ctx.prec = 50  # retain both full decimal factors when cross-multiplying ratios
        for suffix in PANEL.split():
            tag = 'sw' + suffix
            name, digest, size = files[wear[suffix]['tag']]
            verify(folder / name, digest, size)
            raw = loadmat(folder / name, variable_names=['p', 'fs'], squeeze_me=True)
            yield from tag_cases(tag, onsets[tag], streams[tag], wear[suffix], raw['p'], Decimal(str(raw['fs'])))


def predict(cases):
    blocks, group, counts = np.unique([c.key[0] for c in cases], return_inverse=True, return_counts=True)
    weights = 1 / counts[group]
    x = np.array([c.features for c in cases])
    y = np.array([c.y for c in cases])
    b0 = np.array([c.b0 for c in cases])
    b = np.empty_like(y)
    k = x.shape[1]
    for i in range(len(blocks)):
        train = group != i
        w = weights[train]
        center = np.average(x[train], axis=0, weights=w)
        dx = x[train] - center
        sd = np.sqrt(np.average(dx ** 2, axis=0, weights=w))
        sd[sd < 1e-9] = 1
        # Centering removes the unpenalized intercept. Append identity rows for unit ridge.
        residual = y[train] - b0[train]
        intercept = np.average(residual, weights=w)
        root = np.sqrt(w)
        design = np.vstack((dx / sd * root[:, None], np.eye(k)))
        target = np.r_[root * (residual - intercept), np.zeros(k)]
        slopes = np.linalg.lstsq(design, target, rcond=None)[0]
        b[~train] = np.maximum(0, b0[~train] + intercept + (x[~train] - center) / sd @ slopes)

    d, a, w = np.array([c.signs for c in cases]).T
    forecasts = (b, b * (1 + .1*d), b * (1 + .1*a), b * (1 + .1*w), b * (1 - .1*d), b0)
    losses = (np.array(forecasts) - y) ** 2
    by_block = np.array([losses[:, group == i].mean(axis=1) for i in range(len(blocks))])
    print('block n baseline relative A W opposite persistence')
    for label, n, row in zip(blocks, counts, by_block):
        print(label, n, *(f'{v:.10f}' for v in row))
    print('mean', len(y), *(f'{v:.10f}' for v in by_block.mean(axis=0)))
    slope = 2 * np.average(b * d * (y - b), weights=weights)
    quadratic = np.average((b * d) ** 2, weights=weights)
    print(f'gain(h) = {slope:.10f} h - {quadratic:.10f} h²')
    diff = by_block[:, 0] - by_block[:, 1]
    draws = np.random.default_rng(1846).choice(diff, size=(20000, len(diff)))
    print('gain(.1) block bootstrap 95%', *np.quantile(draws.mean(axis=1), [.025, .975]))
    return b


def compare(path, cases, b):
    pending = {c.key: (c.signs, (c.y, c.b0, pred)) for c, pred in zip(cases, b, strict=True)}
    if len(pending) != len(cases):
        raise ValueError('duplicate replay key')
    with path.open(newline='') as f:
        rows = csv.reader(f, delimiter='\t')
        if next(rows, None) != 'block tag prev line D A W y b0 b'.split():
            raise ValueError('unexpected score columns')
        for block, tag, prev, line, d, a, w, y, b0, pred in rows:
            key = block, tag, int(prev), int(line)
            if key not in pending:
                raise ValueError(f'extra or repeated case: {key}')
            signs, expected = pending.pop(key)
            values = float(y), float(b0), float(pred)
            if signs != (int(d), int(a), int(w)) or not np.allclose(values, expected, atol=1e-8, rtol=0):
                raise ValueError(f'{key}: expected {signs} {expected}, found {(d, a, w)} {values}')
    if pending:
        raise ValueError(f'{len(pending)} missing cases, including {next(iter(pending))}')
    print(f'{len(cases)} unique cases agree (absolute tolerance 1e-8)')


if __name__ == '__main__':
    source, pressure, scores = map(Path, sys.argv[1:])
    cases = list(rebuild(source, pressure))
    compare(scores, cases, predict(cases))
