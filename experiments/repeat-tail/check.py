"""Recount repaired draws with A-first screening, SciPy fits and five-bit lookup."""
import runpy
import sys
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.special import expit

alt = runpy.run_path(str(Path(__file__).resolve().parents[1] / "repeat-eligibility/check.py"))
tags = alt["corrected"](Path(sys.argv[1]))
panels = {}
for pair in alt["PAIRS"]:
    panels[pair] = []
    for a, b in permutations(pair.split()):
        keys = []
        rows, _ = alt["direction"](tags[a], tags[b], keys)
        js = tags[a].index.get_indexer([key[0] for key in keys])
        panels[pair].append((a, rows, js))

rng = np.random.default_rng(5063)
total = np.zeros(200001)
for pair, directions in panels.items():
    train = np.array([v[0] for key in panels if key != pair
                      for _, rows, _ in panels[key] for v in rows])
    context = alt["fit"](train, 24, -1)
    cue = alt["fit"](train, 24, -2)
    result = np.zeros_like(total)
    for a, rows, js in directions:
        flags = tags[a].BUZZ_pres.to_numpy(float)
        shifted = {}
        # Keep all originally scored screens and prevent filling a lost gate.
        # Reconstruct possible gates from the two sets of tag histories.
        b = next(t for t in pair.split() if t != a)
        ta, ma, _, _ = alt["histories"](tags[a])
        tb, mb, y, ok = alt["histories"](tags[b])
        for group in np.split(js, np.where(np.diff(js) > 1)[0]+1):
            allowed = []
            for offset in range(len(group)):
                test = flags.copy()
                test[group] = np.roll(flags[group], -offset)
                for j in range(group[0]+1, group[-1]+3):
                    if j+1 not in ma:
                        continue
                    i = (ta[j+1]+899-tb[0])//600
                    if i in mb and ok[i] and mb[i][0] >= 20 and not y[i-3:i].any():
                        if any(test[j-2:j]) != (j in js):
                            break
                else:
                    allowed.append(test[group])
            draws = np.r_[0, rng.integers(len(allowed), size=200000)]
            for k, j in enumerate(group):
                shifted[j] = np.array(allowed, dtype=np.uint8)[:, k][draws]
        for j, v in zip(js, rows, strict=True):
            c = context(v)
            f = c + np.log(1.5)*(v[:, -2]-expit(cue(v)))
            sign = 2*v[:, -1]-1
            table = np.full(32, np.nan)
            codes = np.column_stack((v[:, 18:22], v[:, -2])) @ [16, 8, 4, 2, 1]
            table[codes.astype(int)] = np.log(expit(sign*f)/expit(sign*c))
            idx = 0
            for k in range(j-4, j+1):
                idx = 2*idx + (shifted[k] if k in shifted else int(flags[k]))
            result += table[idx]
    result /= sum(len(rows) for _, rows, _ in directions)
    assert np.isfinite(result).all()
    print(pair, f"{result[0]:.10f}", sum(result[1:] >= result[0]-1e-10))
    total += result/4
count = np.count_nonzero(total[1:] >= total[0]-1e-10)
print("all", f"{total[0]:.10f}", count)
assert count == 19587
