"""Post hoc source check for the July 1 maximum in the T-300 clock sweep."""
import csv
from decimal import Decimal
import hashlib
import io
import zipfile

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from .buzz_grid_origin import OFFSET

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
NS = 10**9
A, B = "182b", "182a"
PEAK = -15775.168


def intervals(archive):
    events = {A: [], B: []}
    with zipfile.ZipFile(archive) as z:
        s = z.read("IsojunnoMiller_2018_btab.csv").decode()
    for i, r in enumerate(csv.DictReader(io.StringIO(s)), 1):
        k = r["ind"].removeprefix("sw17_")
        if k in events:
            start = Decimal(r["sfromtot"])+OFFSET[k]
            end = start+Decimal(r["duration"])
            events[k].append((round(start*NS), round(end*NS), i))
    cues = set()
    for t in (-15789, -15780):
        donor = [r for r in events[A] if (t-180)*NS <= r[0] < (t-120)*NS]
        cues.update(donor)
        last = max(r for r in events[B] if r[0] < t*NS)
        print("annotation", t, [i for _, _, i in donor], last[2], last[0]/NS, last[1]/NS)
        for s in (-3, 0, 3):
            hits = lambda time: [i for a, b, i in events[B] if a <= round((time-s)*NS) < b]
            overlap = [i for a, b, i in events[B] for u, v, _ in donor
                       if a < v+s*NS and b > u+s*NS]
            print("shift", s, "A vs B overlap", overlap, "B at decision and peak", hits(t), hits(PEAK))
    return sorted(cues)


def lists(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("S429C checksum")
    data = {A: {}, B: {}}
    with path.open("rb") as f:
        next(f)
        for l in f:
            if b'"sw17_182' not in l:
                continue
            _, time, tag, z = l.split()
            k = tag[-5:-1].decode()
            if k in data and time != b"NA" and z != b"NA" and np.isfinite(float(z)):
                stamp = round((Decimal(time.decode())+OFFSET[k])*NS)
                data[k].setdefault(stamp, float(z))
    return data


def rapid(times):
    w = sliding_window_view(times, 20)
    return w[np.all(np.diff(w) <= NS//10, axis=1)]


def check(a, b, width, shift, reverse):
    tol = NS//500
    total = 0
    first = b[:, 0]+shift*NS
    for w in a:
        candidates = np.flatnonzero(abs(first-w[0]) <= width*NS+tol)
        if not len(candidates):
            continue
        g = np.diff(b[candidates])
        delta = (g[:, ::-1] if reverse else g)-np.diff(w)
        offsets = np.column_stack((np.zeros(len(g), dtype=int), delta.cumsum(axis=1)))
        offsets += (first[candidates]-w[0])[:, None]
        keep = (abs(delta) <= tol).all(axis=1)
        keep &= np.maximum(offsets.max(axis=1)-tol, -width*NS) <= np.minimum(
            offsets.min(axis=1)+tol, width*NS)
        total += keep.sum()
    return total


def audit(tracks, pool, archive, path):
    x, y = tracks[B]
    times = set()
    for t, _, turn, _ in pool[B, A]:
        if turn and t <= PEAK <= t+60:
            prev, i, j = x.searchsorted([t-60, t, t+60], side="right")-1
            maximum = x[i+np.argmax(np.sign(y[i]-y[prev])*y[i:j+1])]
            if abs(maximum-PEAK) <= .01:
                times.add(t)
    print("peak decisions", sorted(times))
    cues = intervals(archive)
    data = lists(path)
    clicks = {}
    for k in (A, B):
        stamps = np.array(sorted(data[k]))
        clicks[k] = stamps
        x, y = tracks[k]
        local = stamps[abs(stamps/NS-PEAK) <= 300]
        err = abs(np.interp(local/NS, x, y)-np.array([data[k][i] for i in local]))
        print("pressure", k, len(local), *np.percentile(err, [50, 90]))
    b = rapid(clicks[B])
    nearby = b[abs(b[:, 0]/NS-PEAK) <= 30]
    if len(nearby):
        print("B near peak", len(nearby), nearby[0, 0]/NS, nearby[-1, -1]/NS,
              ((nearby[:, 0] <= PEAK*NS) & (nearby[:, -1] >= PEAK*NS)).sum())
    for lo, hi, row in cues:
        a = rapid(clicks[A][(clicks[A] >= lo) & (clicks[A] < hi)])
        print("cue", row, lo/NS, hi/NS, len(a))
        print("B listed times in A interval", ((clicks[B] >= lo) & (clicks[B] < hi)).sum())
        closest = b[np.argmin(np.maximum(lo-b[:, -1], b[:, 0]-hi))]
        print("nearest B", closest[0]/NS, closest[-1]/NS)
        for width, shift in [(5, s) for s in range(-100, 101, 10)]+[(60, 0)]:
            starts = b[:, 0]+shift*NS
            n = ((starts >= lo-width*NS) & (starts < hi+width*NS)).sum()
            print("match", width, shift, n, *(check(a, b, width, shift, r) for r in (False, True)))
    return times
