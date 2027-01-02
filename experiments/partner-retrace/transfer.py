"""T-1774 on five S06 deployment pairs. Times in integer microseconds."""
from collections import Counter
import csv
import hashlib
from itertools import permutations, product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'paired-hunt-pace'))
import score as lists
U = lists.US
DAYS = ['sw14_119', 'sw15_061', 'sw15_078', 'sw15_090', 'sw15_091']


def load(folder):
    for pin in (ROOT/'clicks-and-rise/inputs.sha256').read_text().splitlines():
        digest, name = pin.split()
        with (folder/name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
    runs = lists.read(folder/'clall.txt')
    tracks = {}
    for day in DAYS:
        suffixes, offsets = lists.CLOCK[day]
        for s, off in zip(suffixes, offsets, strict=True):
            tag = day+s
            marks = np.concatenate([r.t for r in runs[tag]])
            mat = loadmat(folder/'S06'/(tag+'prh10.mat'), variable_names=['fs', 'p'])
            assert mat['fs'].item() == 10
            z = mat['p'].ravel().astype(float)
            t = np.arange(len(z), dtype=np.int64)*100_000
            lo, hi = lists.LIMITS[tag[-4:]]
            valid = (t >= (lo+30)*U) & (t < (hi-30)*U) & np.isfinite(z)
            with (ROOT/'pressure-faults/faults.csv').open() as f:
                for r in csv.DictReader(f):
                    if r['tag'] == tag:
                        a, b = [round(float(r[k])*U) for k in ('start_s','end_s')]
                        valid &= (t < a-U) | (t > b+U)
            if tag == 'sw15_091a':
                t[t >= 6432*U] += 11_230_000
            tracks[tag] = Track(marks, t[valid]+round(off*U), z[valid])
    return tracks


def regular_count(marks, left, right):
    # Only five earlier gaps can matter beyond the left edge.
    start = max(left-5, 0)
    quick = np.diff(marks[start:right]) < 200_000
    if len(quick) < 5:
        return right-left
    starts = np.flatnonzero(np.convolve(quick.astype(int), np.ones(5), 'valid') == 5)
    keep = np.ones(right-start, dtype=bool)
    for i in starts:
        keep[i:i+6] = False
    return int(keep[left-start:].sum())


def duplicate(a, b, width):
    if min(len(a), len(b)) < 5:
        return False
    x, y = [np.lib.stride_tricks.sliding_window_view(np.diff(m), 4) for m in (a, b)]
    i, j = np.nonzero(abs(a[:-4, None]-b[None, :-4]) <= width*U)
    return np.any((abs(x[i]-y[j]) <= 2000).all(axis=1))


class Track:
    def __init__(self, marks, time, depth):
        self.m, self.t, self.z = marks, time, depth
        self.bout = np.r_[0, np.cumsum(np.diff(marks) >= 480*U)]

    def pressure(self, start, end):
        ticks = np.arange(start, end+1, 20)*U
        idx = self.t.searchsorted(ticks, 'right')-1
        if idx[0] < 0 or (ticks-self.t[idx] > 100_000).any():
            return None
        if idx[-1]-idx[0] != (end-start)*10:
            return None
        if self.t[idx[-1]]-self.t[idx[0]] != (idx[-1]-idx[0])*100_000:
            return None
        return self.z[idx]

    def recent(self, ticks):
        t = np.array(ticks)*U
        idx = self.m.searchsorted(t, 'right')-1
        return idx[0] >= 0 and np.all(t-self.m[idx] <= 5*U)

    def issue(self, t, history, raw):
        if not self.recent([t-60, t]):
            return None
        z = self.pressure(t-history, t)
        if z is None or min(z[-1], z[-4]) < 100:
            return None
        l, r = self.m.searchsorted([(t-60)*U, t*U], 'right')
        n = r-l if raw else regular_count(self.m, l, r)
        return self.bout[r-1], n, z[-1], z[-1]-z[-4], self.m[l:r]


def matches(a, b, flow, shift, raw, width):
    pool = {}
    for t in range(int((b.m[0]+120*U-1)//(120*U))*120, int(b.m[-1]//U)+1, 120):
        flow['grid'] += 1
        x, y = a.issue(t-shift, 60, raw), b.issue(t, 120, raw)
        if x is None or y is None:
            continue
        flow['fresh'] += 1  # Includes pressure history and both depth screens.
        if duplicate(x[4]+shift*U, y[4], width):
            flow['copy'] += 1
            continue
        flow['eligible'] += 1
        for s in range(t-120, t-901, -120):
            if s not in pool:
                continue
            u, v = pool[s]
            if abs(x[1]-u[1]) < 10 or abs(y[1]-v[1]) > 20:
                continue
            if any(i[0] != j[0] or abs(i[2]-j[2]) > 100 or abs(i[3]-j[3]) > 30
                   for i, j in [(x,u), (y,v)]):
                continue
            del pool[s]
            flow['matched'] += 1
            yield ((t,s) if x[1] > u[1] else (s,t)), y[0]
            break
        else:
            pool[t] = x, y
    flow['unused'] += len(pool)


def outcome(b, t):
    z = b.pressure(t-120, t+60)
    if z is None:
        return None
    steps = np.diff(z).reshape(3,3)
    return (abs(steps).sum(axis=1)-abs(steps.sum(axis=1)))/2


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def report(tracks, label, shift=0, raw=False, width=2.5):
    days, restricted = [], []
    for day in DAYS:
        flow, bouts, rows, kept, missing = Counter(), set(), [], [], []
        for A,B in permutations([k for k in tracks if k.startswith(day)], 2):
            a, b = tracks[A], tracks[B]
            for (h,l), run in matches(a, b, flow, shift, raw, width):
                hi, lo = outcome(b,h), outcome(b,l)
                flow['lostH'] += hi is None
                flow['lostL'] += lo is None
                if hi is None or lo is None:
                    continue
                bouts.add((B,run))
                p,c,f = hi-lo
                delta = f-c
                rows.append([p,c,f,delta,hi[-1],lo[-1]])
                if all(b.recent([t+20,t+40,t+60]) for t in (h,l)):
                    kept.append(delta)
                else:
                    missing.append(delta)
                if label == 'main' and delta <= 0:
                    print('miss', B, h, l, fmt([c,f,delta]))
        print(label, day, dict(flow), 'complete', len(rows), 'positive',
              sum(r[3] > 0 for r in rows), 'B bouts', len(bouts), 'recent', len(kept))
        if rows:
            days.append((day, len(rows), np.mean(rows, axis=0)))
            print('pre now next change high low', fmt(days[-1][2]))
        if kept:
            restricted.append(np.mean(kept))
        if label == 'main':
            print('change by future mark coverage, retained then lost',
                  *(fmt([np.mean(g)]) if g else '-' for g in (kept,missing)))
    if not days:
        return
    blocks = {}
    for day, n, scores in days:
        blocks.setdefault('overnight' if day in DAYS[-2:] else day, []).append((n,scores[3]))
    sizes = [sum(n for n,_ in v) for v in blocks.values()]
    sums = [sum(x for _,x in v) for v in blocks.values()]
    flips = [sum(s*x for s,x in zip(signs,sums)) for signs in product([-1,1],repeat=len(sums))]
    omit = [(sum(sums)-s)/(len(days)-len(v)) for s,v in zip(sums,blocks.values())
            if len(days) > len(v)]
    print(label, 'equal dates', fmt(np.mean([v for _,_,v in days],axis=0)),
          'block sizes', sizes, 'tail', sum(v >= sum(sums) for v in flips),len(flips))
    print('omit', fmt(omit), 'equal blocks', fmt([np.mean([s/len(v) for s,v in zip(sums,blocks.values())])]),
          'recent dates',len(restricted), fmt([np.mean(restricted)]) if restricted else '-')


if __name__ == '__main__':
    data = load(Path(sys.argv[1]))
    report(data, 'main')
    for shift in (-60,60,-300,300):
        report(data, str(shift), shift=shift)
    report(data, 'raw', raw=True)
    report(data, 'wide', width=10)
