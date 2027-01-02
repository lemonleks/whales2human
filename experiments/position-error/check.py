"""Separate source reconstruction. No import of audit.py or parent programs."""
import calendar
import csv
import hashlib
import math
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np


def table(name, sha):
    raw = Path(name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


gps = table(sys.argv[1], "8ab1ac1ee55e2137ecb1766ec1c200638d42805616682495cc3273feabea9366")
ref = table(sys.argv[2], "0b0bee08f603bda7ee1003c6a8aece7b1a2b7c5ec5fc003675ea03d16c05278e")
owner = {r["tag-id"]: r for r in ref}
assert len(owner) == len(ref)
data = defaultdict(list)
for r in gps:
    tag = r["tag-local-identifier"]
    meta = owner[tag]
    assert meta["animal-id"] == r["individual-local-identifier"]
    assert meta["deploy-on-date"] <= r["timestamp"] <= meta["deploy-off-date"]
    if r["manually-marked-outlier"] or int(r["gps:satellite-count"]) < 5:
        continue
    second = calendar.timegm(time.strptime(r["timestamp"].split(".")[0], "%Y-%m-%d %H:%M:%S"))
    data[tag].append((second, float(r["location-long"]), float(r["location-lat"]),
                      int(r["gps:satellite-count"]) > 5, r["timestamp"][:10]))
points = sorted(p for series in data.values() for p in series)
lat = statistics.median(p[2] for p in points)
scale = math.cos(math.radians(lat))
for v in data.values():
    v.sort()
    assert len({p[0] for p in v}) == len(v)
first, second, persistent = ["2013GoM-MK10-" + k for k in ("00833", "05838", "00840")]
assert owner[first]["animal-id"] == owner[second]["animal-id"] != owner[persistent]["animal-id"]


def jump(q, p, k=scale):
    return 111.195 * np.array([(q[1]-p[1])*k, q[2]-p[2]])


def reconstruct(a, b, parent=False):
    # Direct, exhaustive timestamp masks. Parent deletes no paired spikes.
    k = scale if parent else math.cos(math.radians(27))
    unit = 1 if parent else 3600
    out = []
    for direction, (v, u) in enumerate(((a, b), (b, a))):
        x, y = [np.array([p[0] for p in group]) * 1.0 / (3600 / unit)
                for group in (v, u)]
        if parent:
            speed = [np.linalg.norm(jump(q, p))/max(.1, (q[0]-p[0])/3600)
                     for p, q in zip(v, v[1:])]
            assert not any(min(l, r) > 15 for l, r in zip(speed, speed[1:]))

        def find(times, start, hours):
            want = hours * unit
            lo, hi = sorted((start+want*.65, start+want*1.7))
            chosen = np.flatnonzero((times >= lo) & (times <= hi))
            return min(chosen, key=lambda i: (abs(times[i]-(start+want)), i), default=None)

        for i in range(2, len(v)):
            idx = np.flatnonzero(y <= x[i])
            if not len(idx):
                continue
            j = idx[-1]
            if x[i]-y[j] > .75*unit or np.linalg.norm(jump(v[i], u[j], k)) >= 5:
                continue
            to, cue = find(x, x[i], 1), find(y, y[j], -1)
            history = [find(x, x[i], -lag) for lag in (1, 3, 6, 12)]
            if None in (to, cue, history[0]):
                continue
            pairs = [(None if h is None else v[h], v[i]) for h in history]
            pairs.extend([(u[cue], u[j]), (v[i], v[to])])
            z, endpoints = [], defaultdict(list)
            for column, (p, q) in enumerate(pairs):
                if p is None:
                    z.append([0., 0.])
                else:
                    rate = 3600/(q[0]-p[0])
                    z.append(rate*jump(q, p, k))
                    endpoints[p].append((column, -rate))
                    endpoints[q].append((column, rate))
            out.append((direction, v[i][4], v[i][0]//21600, np.array(z).T, endpoints))
    return out


def regress(rows, n):
    z = np.vstack([r[3] for r in rows])
    x = z[:, :n]
    return np.linalg.solve(x.T @ x, x.T @ z[:, -1])


def costs(train, test):
    b = np.r_[regress(train, 4), 0., -1.]
    a = np.r_[regress(train, 5), -1.]
    losses = []
    for *_, z, _ends in test:
        turned = z.copy()
        turned[:, 4] = [-z[1, 4], z[0, 4]]
        losses.append([sum((z@b)**2), sum((z@a)**2), sum((turned@a)**2)])
    return np.array(losses), b, a


def noise(rows, b, a):
    # Place the forecast residual directly on each measured endpoint.
    totals = np.zeros(2)
    for *_, endpoints in rows:
        for p, use in endpoints.items():
            def projected(w):
                return sum(w[col]*value for col, value in use)**2
            totals[int(p[3])] += projected(b) - projected(a)
    return totals


def close(x, y):
    np.testing.assert_allclose(x, y, rtol=0, atol=1e-7)


july, august = [reconstruct(data[tag], [p for p in data[persistent] if p[4].startswith(m)])
                for tag, m in ((first, "2013-07"), (second, "2013-08"))]
assert (len(july), len(august)) == (761, 183)
e, base, extra = costs(july, august)
totals = e.sum(axis=0)
close(totals, [642.580637259, 631.388838264, 694.573977967])
assert (e[:, 0] > e[:, 1]).sum() == 103
print("July", len(july), "August", len(august), "SSE", *("%.9f" % s for s in totals))
for key in (0, 1):
    groups = sorted(set(r[key] for r in august))
    for group in groups:
        use = np.array([r[key] == group for r in august])
        b, a, _ = e[use].sum(axis=0)
        left = e[~use].sum(axis=0)
        assert left[0] > left[1]
        print(group, sum(use), "gain %.9f without %.9f" % (1-a/b, 1-left[1]/left[0]))
saving = totals[0]-totals[1]
cost = noise(august, base, extra)
close(cost, [21.294328262, 65.126755351])
print("costs %.9f %.9f common zero m %.6f" % (*cost, 1000*math.sqrt(saving/sum(cost))))

old = reconstruct(data[first]+data[second], data[persistent], True)
blocks = sorted({r[2] for r in old})
parts = [[r for r in old if 5*blocks.index(r[2])//len(blocks) == f] for f in range(5)]
assert (len(old), sum(r[0] for r in old), len(blocks)) == (945, 475, 72)
loss = sum(costs(sum(parts[:i]+parts[i+1:], []), fold)[0].sum(axis=0)
           for i, fold in enumerate(parts))
close(1-loss[1]/loss[0], .008139364)
z = np.vstack([r[3] for r in old])
g = z.T @ z
d = np.zeros((2, 6, 6))
# Recover the entire matrix by polarizing squared residuals.
eye = np.eye(6)
for i in range(6):
    for j in range(i+1):
        d[:, i, j] = d[:, j, i] = noise(old, eye[i]+eye[j], eye[i]-eye[j])/4


def coefficient(v):
    mat = g-v[0]*d[0]-v[1]*d[1]
    np.linalg.cholesky(mat)
    # Eliminate own history, then regress residual outcome on residual cue.
    block = mat[4:, 4:] - mat[4:, :4] @ np.linalg.inv(mat[:4, :4]) @ mat[:4, 4:]
    return block[0, 1]/block[0, 0]


close(coefficient([0, 0]), .187491824)
lo = 0
for m in range(1, 1001):
    hi = m/1000
    if coefficient([hi*hi]*2) <= 0:
        break
    lo = hi
for _ in range(50):
    mid = (lo+hi)/2
    if coefficient([mid*mid]*2) > 0:
        lo = mid
    else:
        hi = mid
close(hi, .352286305)
print("parent", len(old), "gain %.9f weight %.9f zero m %.6f" %
      (1-loss[1]/loss[0], coefficient([0, 0]), 1000*hi))

steps = []
for tag, v in data.items():
    for q, p in zip(v[1:], v):
        if q[0]-p[0] <= 300 and q[3] == p[3]:
            steps.append((tag, int(q[3]), sum(jump(q, p)**2)/2))
controls = [r for r in steps if r[0] not in (first, second, persistent)]
source = max((x for x in controls if x[1] == 0), key=lambda x: x[2])[0]
others = [r for r in controls if r[0] != source]
print("largest-step deployment belongs to", owner[source]["animal-id"])
for label, rows, expected in (("other", controls, -16.209045480),
                              ("omit", others, 8.490450092),
                              ("pair", [r for r in steps if r[0] in
                                        (first, second, persistent)], 8.083891737)):
    v = [statistics.mean(s for _, j, s in rows if j == k) for k in (0, 1)]
    net = saving - np.dot(v, cost)
    close(net, expected)
    print(label, "scales m %.6f %.6f weight %.9f net %.9f" %
          (*np.sqrt(v)*1000, coefficient(v), net))

# Post-score accounting for the difference between 945 and 944 opportunities.
def anchor(row):
    return row[0], next(p for p, use in row[-1].items()
                        if any(i == 5 and value < 0 for i, value in use))


parent_times = set(map(anchor, old))
split_times = set(map(anchor, july + august))
assert len(parent_times & split_times) == 943
for direction, p in sorted(parent_times ^ split_times):
    if (direction, p) in split_times:
        q = next(q for q in data[first] if q[0] >= p[0]+2340)
        assert q[0]-p[0] == 2340 and q[0]/3600 < p[0]/3600+.65
        print(p[4], "split only, exact 39 min at lower edge")
    elif direction == 0:
        assert data[second].index(p) == 1
        print(p[4], "parent only, second fix after replacement")
    else:
        q = max(q for q in data[first] if q[0] <= p[0])
        distances = [np.linalg.norm(jump(p, q, k)) for k in (scale, math.cos(math.radians(27)))]
        assert distances[0] < 5 <= distances[1]
        print(p[4], "parent only, projected km %.6f %.6f" % tuple(distances))
