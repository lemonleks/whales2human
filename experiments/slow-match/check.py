"""Rebuild eligibility from #3668 read(), then solve by weighted median."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "slow-level"))
import model


def valid(clock, depth, start, stop):
    return (start >= 0 and stop < len(depth)
            and np.isfinite(depth[start:stop+1]).all()
            and all(59900 <= clock[k]-clock[k-1] <= 60100
                    for k in range(start+1, stop+1)))


audio, data = model.read(sys.argv[1])
observed = {}
for line in (here / "output.txt").read_text().splitlines():
    fields = line.split()
    if fields and fields[0] in data:
        b, time, a, count, *values = fields
        key = a, b, round(float(time)*1000)
        assert key not in observed
        observed[key] = int(count), list(map(float, values))

roots, errors = [], []
for g, group in enumerate(model.GROUPS):
    cases = []
    singles = 0
    for a, b in permutations(group.split(), 2):
        if a not in data or b not in data:
            continue
        ca, za, _ = data[a]
        cb, zb, origin = data[b]
        marks = np.asarray(audio[a][2])
        for i, t in enumerate(cb):
            if any(t-62000 < audio[tag][0] or t > audio[tag][1] for tag in (a, b)):
                continue
            n = np.count_nonzero((marks >= t-62000) & (marks < t-2000))
            if not n or not valid(cb, zb, i-5, i+1):
                continue
            earlier = np.flatnonzero((ca < t) & (ca >= t-60100))
            if not len(earlier):
                continue
            j = earlier[-1]
            if not valid(ca, za, j-5, j):
                continue
            if n == 1:
                singles += 1
                continue
            cases.append(((a, b, t-origin), n, zb[i]-zb[i-1], za[j]-za[j-1], zb[i+1]-zb[i]))
    if not singles or not cases:
        continue
    losses = []
    for key, n, u, v, y in cases:
        count, values = observed.pop(key)
        loss = abs(y-u), abs(y-(3*u+v)/4)
        assert n == count and np.allclose(values[:5], [u, v, y, *loss], atol=.000051, rtol=0)
        losses.append(loss)
        if u != v:
            roots.append(((y-u)/(v-u), abs(v-u)/len(cases)))
    errors.append(np.mean(losses, axis=0))
    print(g, len(cases), singles, errors[-1])
assert not observed and len(errors) == 4
threshold = sum(w for _, w in roots)/2
for ratio, weight in sorted(roots):
    threshold -= weight
    if threshold <= 0:
        optimum = np.clip(ratio, 0, 1)
        break
print("equal", np.mean(errors, axis=0), "weight", optimum)
