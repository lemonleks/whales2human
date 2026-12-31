"""Independent check using #2997 parsing, sample weights and linear programming."""
import hashlib
import runpy
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

root = Path(__file__).resolve().parents[1]
csv = Path(sys.argv[1])
assert hashlib.sha256(csv.read_bytes()).hexdigest() == (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
parent = runpy.run_path(str(root / "recheck-belly-projection/score.py"))
records, _ = parent["read_marks"](csv)
limits = parent["metadata"]()[0]
values = []
for tag in "sw106a sw061b sw078a sw085a sw090b sw100b".split():
    on, off = limits[parent["TAGS"][tag][1].split("prh")[0]]
    groups = defaultdict(list)
    starts = [[], []]
    for m in records[tag]:
        if m.eligibility != "eligible":
            continue
        a, b, r, n = parent["window_indices"](10, m.start, m.end)
        if on <= r/10 < off:
            starts[0].append(r)
            if m.target:
                starts[1].append(r)
        if a/10 < on or (r+n-1)/10 >= off:
            continue
        if all(o == m or o.end < m.start-.01 or o.start > m.end+.01 for o in records[tag]):
            groups[m.group].append((m.target, a, b, r))
    weights = np.zeros(int(off*10)+50)
    total = 0
    count = 0
    for rows in groups.values():
        t = sum(row[0] for row in rows)
        c = len(rows)-t
        if not min(t, c):
            continue
        count += len(rows)
        total += min(t, c)
        for target, a, b, r in rows:
            w = min(t, c)/(t if target else -c)/50
            weights[a:a+50] += w
            weights[b:b+50] -= 2*w
            weights[r:r+50] += w
    print(tag, count, total)
    values.append([sum(weights[i:i+50] for i in indices)/total for indices in starts])

for curve in np.mean(values, axis=0):
    for sign in (1, -1):
        fit = linprog(sign*curve, A_eq=np.ones((1, 50)), b_eq=[.6], bounds=(0, .024))
        assert fit.success
        print(f"{sign*fit.fun:+.7f}")

generic, specific = np.mean(values, axis=0)
contrast = specific - generic
early, late = contrast[:25].sum(), contrast[25:].sum()
level = .024 * late / (late - early)
shape = np.repeat([level, .024-level], 25)
assert shape.min() >= 0 and abs(contrast @ shape) < 1e-10
print("two-block tie", generic @ shape, specific @ shape)
