"""Independent CSV recount. Use exact half-plane tests and rational arithmetic."""
import csv
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def verify():
    guide = (ROOT / 'slow-click-guide/plan.md').read_text()
    pins = dict(re.findall(r'\| (202[234]-\w+\.csv) \| `([0-9a-f]{64})`', guide))
    assert len(pins) == 9
    for name, digest in pins.items():
        assert sha256((ROOT / 'slow-listeners' / name).read_bytes()).hexdigest() == digest


def rows(year, table):
    with (ROOT / 'slow-listeners' / f'{year}-{table}.csv').open() as f:
        yield from csv.DictReader(f)


def supported(point, refs):
    """Support fails iff all displacements lie in an open half-plane."""
    directions = {(e-point[0], l-point[1]) for e, l, _ in refs}
    if (0, 0) in directions:
        return True
    for x, y in directions:
        # Starting at this ray, is every ray less than a half-turn away?
        if all(x*v > y*u or (x*v == y*u and x*u+y*v > 0) for u, v in directions):
            return False
    return True


def predict(point, refs, e=94333, l=242362):
    return Fraction(sum(1000000*y + e*(point[0]-a) + l*(point[1]-b)
                        for a, b, y in refs), 1000000*len(refs))


def gain(point, refs, *weights):
    b = max(Fraction(0), predict(point, refs, *weights))
    return (point[2]-b)**2 - (point[2]-9*b/10)**2


def recount(year, partition):
    lengths = {r['recording']: int(r['seconds'])*100 for r in rows(year, 'recordings')}
    calls = defaultdict(list)
    for r in rows(year, 'bouts'):
        calls[r['recording']].append(tuple(int(Decimal(r[k])*100) for k in ('begin', 'end', 'gap')))
    flow = Counter()
    for r in rows(year, 'listeners'):
        if r['who'] != 'listener':
            continue
        name = r['recording']
        week = int(datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ')
                   .replace(tzinfo=timezone.utc).timestamp()) // 604800
        bins = [int(c, 36) for c in r['clicks_in_5s']]
        bouts = sorted(calls[name])
        for i, (t, _, gap) in enumerate(bouts):
            if not 6000 <= t <= lengths[name]-6000 or (i and t-bouts[i-1][0] <= 9000):
                continue
            flow['all'] += 1
            j, phase = divmod(t, 500)
            lag = (phase+gap+270+499)//500
            span = 12+lag
            windows = {}
            real = None
            mixed = False
            for k in range(12, len(bins)-lag-3):
                if 500*k+phase > lengths[name]-6000:
                    break
                left, right = (k-8)*500, (k+lag+4)*500
                overlap = {m for m, (a, b, _) in enumerate(bouts)
                           if a < right and b+3000 > left}
                counts = tuple(sum(bins[h:h+4]) for h in (k-8, k-4, k+lag))
                if k == j:
                    real, mixed = counts, bool(overlap-{i})
                elif abs(k-j) >= span and not overlap:
                    windows[k] = counts
            assert real is not None
            keep = [k for k in windows if any(abs(k-u) >= span for u in windows)]
            if not keep:
                continue
            flow['retained'] += 1
            prior = [k for k in keep if k < j]
            if not prior:
                continue
            refs = [windows[k] for k in prior]
            ok = supported(real, refs)
            partition[ok].append((predict(real, refs), real[2]))
            flow['box only'] += not ok and all(min(c) <= t <= max(c)
                                                for c, t in zip(zip(*refs), real[:2]))
            sham = windows[max(prior)]
            common = [windows[k] for k in prior if k+span <= max(prior)]
            if not common:
                flow['no common'] += 1
            elif mixed:
                flow['mixed'] += 1
            elif not supported(real, common):
                flow['real unsupported'] += 1
            elif not supported(sham, common):
                flow['sham unsupported'] += 1
            else:
                flow['paired'] += 1
                empty = sum(real[:2]+sham[:2]) == 0
                yield (week, empty, *(float(gain(p, common, *w))
                                      for w in [(), (0, 285818)] for p in (real, sham)))
    print(year, dict(flow))


if __name__ == '__main__':
    verify()
    partition = defaultdict(list)
    pairs = np.array([row for y in [2022, 2024] for row in recount(y, partition)])
    for ok, group in partition.items():
        print('support', ok, len(group), 'shortfall', float(sum(f-y for f, y in group)))
    expected, observed = map(sum, zip(*(partition[True]+partition[False])))
    print('parent change %', float(100*(observed/expected-1)))
    print('empty', int(sum(pairs[:, 1])), 'real/sham gains for joint and recent-only',
          pairs[:, 2:].mean(0), 'joint excluding empty', pairs[pairs[:, 1] == 0, 2:4].mean(0))
    weeks, counts = np.unique(pairs[:, 0], return_counts=True)
    sums = np.array([pairs[pairs[:, 0] == wk, 2:4].sum(0) for wk in weeks])
    draws = np.random.default_rng(394629).integers(len(weeks), size=(9999, len(weeks)))
    a, b = (sums[draws].sum(1)/counts[draws].sum(1)[:, None]).T
    print('95% real and real minus sham', np.percentile([a, a-b], [2.5, 97.5], axis=1))
