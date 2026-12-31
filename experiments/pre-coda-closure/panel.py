"""Reproduce the double-wear coverage and future labels. Times are 0.1 s ticks."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
import csv
import hashlib
from math import ceil
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/deep-coda-gap-attribution'))
sys.path.insert(0, str(ROOT / 'tools'))
import settings as cfg
import s06


@dataclass(frozen=True)
class Mark:
    line: int
    s: D
    t: D
    intervals: tuple


@dataclass
class Track:
    name: str
    p: np.ndarray
    start: int
    off: int
    bad: np.ndarray
    repairs: list

    def covers(self, t):
        a, b = t - 900, t + 600
        return (a >= self.start and b < self.off and b <= len(self.p)-1 and
                self.bad[round(b)+1] == self.bad[round(a)])

    def history(self, j):
        used = (j-600 >= self.start) & (j < min(self.off, len(self.p)))
        left = np.maximum(j-600, 0)
        right = np.maximum(j+1, 0)
        used &= self.bad[left] == self.bad[right]
        leaks = np.zeros_like(used)
        for low, high in self.repairs:
            # At a repaired issue the right interpolation anchor is in the future.
            for k in (j, j-600):
                leaks |= (k >= low) & (k <= high) & (high+1 > j)
        return used & ~leaks, used & leaks


def verify(path, expected, git=False):
    data = path.read_bytes()
    h = (hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() if git else
         hashlib.sha256(data).hexdigest())
    if h != expected:
        raise ValueError(f'Unexpected file {path.name}')


def number(value):
    try:
        x = D(value)
        return x if x.is_finite() else None
    except (InvalidOperation, TypeError):
        return None


def load(csv_path, folder):
    verify(csv_path, cfg.S19A)
    verify(ROOT/'tools/s06.py', cfg.S06_READER, True)
    verify(ROOT/'experiments/behaviour-labels/deployments.csv', cfg.DEPLOYMENTS, True)
    tracks = {}
    for name, digest in cfg.DIGESTS.items():
        path = folder / (name+'prh10.mat')
        verify(path, digest)
        data = s06.loadmat(str(path), variable_names=['p', 'fs'],
                           repair=('faults', 'end', 'compass'), blame='acc')
        assert data['fs'].item() == 10
        p = data['p'].ravel().astype(float)
        start, end = cfg.WEAR[name]
        bad = np.r_[0, np.cumsum(~np.isfinite(p))]
        repairs = [(max(0, round(a*10)-10), round(b*10)+10) for a, b in s06.FAULTS.get(name, [])]
        tracks[name] = Track(name, p, start*10, end*10, bad, repairs)
    marks, all_starts = defaultdict(list), defaultdict(list)
    with csv_path.open(encoding='utf-8-sig', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = cfg.csv_tag.get(row['Tag'])
            s = number(row['TsTo'])
            if tag is None or s is None:
                continue
            all_starts[tag].append(10*s)
            count = number(row['nClicks'])
            if number(row['Focal']) != 1 or count is None or not 2 <= count <= 41 or count != int(count):
                continue
            intervals = tuple(number(row[f'ICI{k}']) for k in range(1, int(count)))
            if any(x is None or x <= 0 for x in intervals):
                continue
            length = number(row['Duration'])
            t = s + (length if length and length > 0 else sum(intervals))
            marks[tag].append(Mark(i, 10*s, 10*t, intervals))
    for _, a, b, _, _ in cfg.PAIRS:
        for one in marks[a]:
            for two in marks[b]:
                if (len(one.intervals) == len(two.intervals) and
                        all(abs(x-y) <= D('.002') for x, y in zip(one.intervals, two.intervals))):
                    raise ValueError('Possible duplicate requires explicit onset comparison')
    return tracks, marks, all_starts


def events(pair, tracks, marks):
    day, a, b, _, _ = pair
    for c, r, sign in ((a, b, -1), (b, a, 1)):
        for cue in marks[c]:
            yield cue, tracks[c], tracks[r], sign


def screen(event, offset, counts=None):
    """Return caller and receiver issue and target indices, all exact."""
    cue, c, r, sign = event
    delta = sign * offset
    sc, tc = cue.s, cue.t
    sr, tr = sc + delta, tc + delta
    gates = counts if counts is not None else Counter()
    gates['listed'] += 1
    if cue.line in cfg.FLAGS:
        return
    gates['unmasked'] += 1
    if not 0 <= sr <= tr <= len(r.p)-1:
        return
    gates['mapped'] += 1
    if not c.covers(tc) or not r.covers(tr):
        return
    gates['window'] += 1
    kc, kr = round(tc), round(tr)
    x, y = c.p[kc], r.p[kr]
    if min(x, y) < 5:
        return
    gates['deep'] += 1
    if abs(x-y) < 10:
        return
    gates['gap'] += 1
    return ceil(sc)-1, kc, ceil(sr)-1, kr


def panel(pair, tracks, marks, starts, direction=0):
    day, a, b, diff, bound = pair
    offset = int((diff + bound*direction)*10)
    times = starts[a] + [s + offset for s in starts[b]]
    gates, records = Counter(), []
    for event in events(pair, tracks, marks):
        state = screen(event, offset, gates)
        if state is None:
            continue
        cue, c, r, sign = event
        jc, kc, jr, kr = state
        if sign < 0:
            s, j, k = cue.s, (jc, jr), (kc, kr)
        else:
            s, j, k = cue.s + offset, (jr, jc), (kr, kc)
        clean = not any(s - 900 <= v < s for v in times)
        records.append(dict(day=day, line=cue.line, c=c, r=r, state=state,
                            s=s, j=j, k=k, clean=clean))
    return gates, sorted(records, key=lambda x: (x['s'], x['line']))
