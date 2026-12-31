"""Verify strict decisions and matched alarm costs from the published synthetic tails."""
# SPDX-License-Identifier: MIT
from collections import Counter
import json
from math import isfinite
from pathlib import Path

import numpy as np


SPLITS = {"cal": (8500000, 2000), "dev": (8510000, 1000), "check": (8520000, 2000)}
RULES = {"B": 1, "H": 2, "R": 3}
HEADER = "split panel arm scene offset label replacement E U K J"


def read_tails(path):
    # All views omitted from the table are below every original cutoff.
    tables = {name: ({}, {}, {}) for name in SPLITS}
    with path.open(encoding="utf-8") as f:
        name, *values = next(f).split()
        cuts = tuple(map(float, values))
        assert name == "cuts" and len(cuts) == 4 and all(map(isfinite, cuts))
        assert next(f).strip() == HEADER
        for line in f:
            split, p, a, scene, offset, label, flag, *fields = line.split()
            start, n = SPLITS[split]
            index, k, y, replaced = map(int, (scene, offset, label, flag))
            assert p in ("N", "V") and a in ("F", "D")
            assert start <= index < start+n and k in range(4)
            assert y in (0, 1) and replaced in (0, 1)
            assert split != "cal" or y == 0
            scores = tuple(map(float, fields))
            assert len(scores) == 4 and all(map(isfinite, scores))
            assert any(x >= cut for x, cut in zip(scores, cuts, strict=True))
            key = (p, index, a, k)
            rows = tables[split][y]
            assert key not in rows
            flags = tables[split][2]
            assert flags.setdefault((p, index), replaced) == replaced
            rows[key] = scores
    return cuts, tables


def check_calibration(cuts, backgrounds):
    # Each proposed cut bounds every cell's sixth score, touching at least one.
    for j, threshold in enumerate(cuts):
        strict, inclusive = Counter(), Counter()
        for (p, _, a, k), scores in backgrounds.items():
            strict[p, a, k] += scores[j] > threshold
            inclusive[p, a, k] += scores[j] >= threshold
        assert max(strict.values()) <= 5 and max(inclusive.values()) >= 6


def calls(rows, e_cut, j, second_cut):
    return {key for key, s in rows.items() if s[0] > e_cut or s[j] > second_cut}


def costs(rows, cuts, j):
    """Return the lowest second cutoff for each attainable union size."""
    fixed = 0
    extra = Counter()
    for s in rows.values():
        if s[0] > cuts[0]:
            fixed += 1
        elif s[j] > cuts[j]:
            extra[s[j]] += 1
    count = fixed + extra.total()
    result = {count: cuts[j]}
    for threshold, ties in sorted(extra.items()):
        count -= ties
        result[count] = threshold
    return result


def paired(new, old):
    return [len(new-old), len(old-new)]


def reduction(start, n, h, b, matched_h, matched_b):
    # The full roster includes scenes with no alarms and no hits. Keep all eight
    # views together in a single count per panel and even scene index.
    hits = np.zeros((2, n//2, 4), dtype=np.int64)
    for j, keys in enumerate((h, b, matched_h, matched_b)):
        for p, i, arm, k in keys:
            assert i % 2 == 0
            hits["NV".index(p), (i-start)//2, j] += 1
    rng = np.random.default_rng(1709)
    draws = np.zeros((2000, 4), dtype=np.int64)
    for panel in hits:
        sample = rng.integers(n//2, size=(2000, n//2))
        for j in range(4):
            draws[:, j] += panel[:, j][sample].sum(1)
    out = {}
    for j, name in ((0, "frozen"), (2, "matched")):
        cand, base = hits[..., j:j+2].sum((0, 1))
        misses = 8*n - base
        value = float(100*(cand-base)/misses) if misses else None
        denom = 8*n - draws[:, j+1]
        limits = [None, None]
        if denom.min() > 0:
            changes = 100*(draws[:, j]-draws[:, j+1])/denom
            limits = np.percentile(changes, [2.5, 97.5]).tolist()
        out[name] = [value, *limits]
    return out


def recount(split, cuts, backgrounds, targets, flags):
    start, n = SPLITS[split]
    weak = {key: scores for key, scores in targets.items() if key[1] % 2 == 0}
    strong = {key: scores for key, scores in targets.items() if key[1] % 2 == 1}
    hits, totals, attainable = {}, {}, {}
    for rule, j in RULES.items():
        w, s, bg = [calls(rows, cuts[0], j, cuts[j]) for rows in (weak, strong, backgrounds)]
        hits[rule] = (w, s, bg)
        totals[rule] = [len(w), len(s), len(bg), sum(key[1] % 2 == 0 for key in bg)]
        attainable[rule] = costs(backgrounds, cuts, j)

    h, b = hits["H"], hits["B"]
    changes = [n_views for x, y in zip(h, b, strict=True) for n_views in paired(x, y)]
    extra = {key for key in h[0]-b[0] if not flags[key[:2]]}
    unchanged = [len(extra), len(extra-h[2])]

    equal = {}
    matched = {}
    for other in ("B", "R"):
        cap = max(attainable["H"].keys() & attainable[other].keys())
        thresholds, survivors = [], []
        for rule in ("H", other):
            j = RULES[rule]
            threshold = attainable[rule][cap]
            assert len(calls(backgrounds, cuts[0], j, threshold)) == cap
            thresholds.append(threshold)
            survivors.append(calls(weak, cuts[0], j, threshold))
        matched[other] = survivors
        equal[other] = [cap, *thresholds, *map(len, survivors), *paired(*survivors)]
    reductions = reduction(start, n, h[0], b[0], *matched["B"])
    return dict(totals=totals, paired=changes, unchanged=unchanged, equal=equal,
                reduction=reductions)


def examples():
    # The first row already passes E. Removing a pair of tied K-only votes
    # drops H's cost from three to one. Exact equality is negative.
    rows = {0: (2, 0, 4, 0), 1: (1, 2, 3, 0), 2: (0, 0, 3, 0), 3: (1, 1, 1, 1)}
    cuts = (1, 1, 1, 1)
    assert costs(rows, cuts, 2) == {3: 1, 1: 3}
    assert costs(rows, cuts, 1) == {2: 1, 1: 2}
    assert calls(rows, 1, 2, 3) == {0}
    assert paired({0, 2, 3}, {0, 1}) == [2, 1]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    examples()
    cuts, tables = read_tails(Path(__file__).with_name("support-tails.txt"))
    check_calibration(cuts, tables["cal"][0])
    report = {split: recount(split, cuts, *tables[split]) for split in ("dev", "check")}
    print(json.dumps(dict(cuts=cuts, **report), allow_nan=False))
