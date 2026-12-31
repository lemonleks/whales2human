"""Independent reader and inverse images of admissible pressure indices."""
import csv
from collections import defaultdict
from fractions import Fraction as F
import hashlib
from math import ceil, floor
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'experiments/deep-coda-gap-attribution'))
import settings as cfg


class Span(NamedTuple):
    lo: F
    hi: F
    left: bool = True
    right: bool = True

    def includes(self, x):
        return (self.lo < x or self.lo == x and self.left) and (x < self.hi or x == self.hi and self.right)

    def negate(self):
        return Span(-self.hi, -self.lo, self.right, self.left)

    def length(self):
        return self.hi - self.lo


def intersect(*spans):
    lo, hi = max(r.lo for r in spans), min(r.hi for r in spans)
    if lo > hi:
        return
    left = all(r.includes(lo) for r in spans)
    right = all(r.includes(hi) for r in spans)
    if lo < hi or (left and right):
        return Span(lo, hi, left, right)


def pressure(folder):
    end = dict(zip(cfg.WEAR, (30625, 32120, 27988, 23360, 20510, 33920), strict=True))
    fixed = dict(sw14_106a=[(0, 22)], sw14_106b=[(0, 22)], sw14_114b=[(0, 22)],
                 sw14_114a=[(0, 21), (119723, 119764)], sw15_100b=[(0, 20)])
    out = {}
    for tag in cfg.WEAR:
        path = folder / (tag+'prh10.mat')
        with path.open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == cfg.DIGESTS[tag]
        source = loadmat(path, variable_names=['fs', 'p'])
        assert source['fs'].item() == 10
        a = np.ravel(source['p']).astype(float)[:end[tag]*10]
        for lo, hi in fixed.get(tag, []):
            if lo == 0:
                a[:hi+1] = a[hi+1]
            else:
                a[lo:hi+1] = np.linspace(a[lo-1], a[hi+1], hi-lo+3)[1:-1]
        out[tag] = a, fixed.get(tag, [])
    return out


def calls(path):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == cfg.S19A
    raw = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        columns = next(reader)
        for i, row in enumerate(reader, 2):
            def get(name):
                return row[columns.index(name)]
            tag = cfg.csv_tag.get(get('Tag'))
            if not tag or float(get('Focal')) != 1:
                continue
            try:
                n = F(get('nClicks'))
                if n.denominator != 1 or not 2 <= n <= 41:
                    continue
                gaps = [F(get('ICI'+str(k))) for k in range(1, int(n))]
                s = F(get('TsTo'))
            except ValueError:
                continue
            if min(gaps) <= 0:
                continue
            try:
                duration = F(get('Duration'))
            except ValueError:
                duration = 0
            raw[tag].append((i, 10*s, 10*(duration if duration > 0 else sum(gaps)), gaps))
    for _, a, b, _, _ in cfg.PAIRS:
        for i, _, _, x in raw[a]:
            for j, _, _, y in raw[b]:
                if len(x) == len(y):
                    assert max(abs(u-v) for u, v in zip(x, y)) > F(1, 500)
    return raw


class Track(NamedTuple):
    tag: str
    j: int
    k: int


class Event(NamedTuple):
    line: int
    c: Track
    r: Track
    span: Span


def admissible(tag, duration, data):
    on, off = cfg.WEAR[tag]
    # Limits on the exact coda end, in ticks. The coverage deadline from
    # last sample is inclusive. Wear excludes the exact removal instant.
    last = len(data[tag][0])-601
    stop = off*10-600
    return Span(max(duration, F(10*on+900)), F(min(last, stop)), True, last < stop)


def tick_cells(window, length):
    """If the end is x, its rounded tick is k and j < x-duration <= j+1."""
    h = F(1, 2)
    for k in range(ceil(window.lo-h), floor(window.hi+h)+1):
        rounding = Span(k-h, k+h, k % 2 == 0, k % 2 == 0)
        j0 = floor(k-h-length)-1
        for j in range(j0, j0+3):
            block = intersect(window, rounding, Span(j+length, j+length+1, False, True))
            if block is not None:
                yield j, k, block


def all_states(pair, raw, data):
    date, a, b, central, edge = pair
    delta = F(int(10*central))
    bound = F(int(10*edge))
    for caller, other in [(a, b), (b, a)]:
        for line, s, duration, _ in raw[caller]:
            if line in cfg.FLAGS:
                continue
            t = s + duration
            if not admissible(caller, duration, data).includes(t):
                continue
            k0 = round(t)
            c = Track(caller, ceil(s)-1, k0)
            p, q = data[caller][0], data[other][0]
            if p[k0] < 5 or not np.isfinite(p[k0-900:k0+601]).all():
                continue
            reference = t - delta if caller == a else t + delta
            on = intersect(admissible(other, duration, data), Span(reference-bound, reference+bound))
            if on is None:
                continue
            for j, k, cell in tick_cells(on, duration):
                if q[k] < 5 or abs(p[k0]-q[k]) < 10 or not np.isfinite(q[k-900:k+601]).all():
                    continue
                x = Span(cell.lo-reference, cell.hi-reference, cell.left, cell.right)
                yield Event(line, c, Track(other, j, k), x.negate() if caller == a else x)


def actual(track, data):
    p = data[track.tag][0]
    return np.array([p[track.k], p[track.k+600]])


def predicted(track, data):
    p, repaired = data[track.tag]
    j, k = track.j, track.k
    assert j-900 >= 10*cfg.WEAR[track.tag][0] and j < 10*cfg.WEAR[track.tag][1]
    assert np.isfinite(p[j-900:j+1]).all()
    # Stronger than checking interpolation across the issue instant.
    assert not any(low <= j and high >= j-900 for low, high in repaired)
    last = p[j-300:j+1][::-1]
    per_tick = (last-p[j-900:j-599][::-1])/600
    initial = last + (k-j+np.arange(301))*per_tick
    return np.stack((initial, initial+600*per_tick))


def reduction(c, r):
    return np.subtract(*abs(c-r))


def scalar(event, data, lead):
    """Independent sample-by-sample check of the vectorized profiles."""
    paths, obs = [], []
    for track in (event.c, event.r):
        p = data[track.tag][0]
        u = track.j - lead
        slope = (float(p[u])-float(p[u-600]))/600
        paths.append([max(0., float(p[u])+slope*(t-u)) for t in (track.k, track.k+600)])
        obs.append([float(p[track.k]), float(p[track.k+600])])
    def gap(z):
        a, b = z
        return abs(a[0]-b[0])-abs(a[1]-b[1])
    return gap(obs), gap(paths)
