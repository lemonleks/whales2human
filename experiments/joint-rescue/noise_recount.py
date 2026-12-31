"""Independent recount of the standardized synthetic scores in noise-budget-plan.md."""
# SPDX-License-Identifier: MIT
import argparse
from collections import Counter
import hashlib
from heapq import nlargest
import json
from pathlib import Path

import numpy as np


PAIRS = {"C": (0, 4), "N": (6, 7), "B": (0, 5), "H": (6, 8)}


def read(path, shape):
    with np.load(path, allow_pickle=False) as archive:
        s = archive["s"]
    if s.shape != shape or s.dtype.kind != "f" or not np.isfinite(s).all():
        raise ValueError(f"Invalid scores in {path.name}")
    return s


def threshold(a, b):
    # A heap for each panel, arm and offset. Count tied ranks separately.
    ranks = []
    for p, arm, k in np.ndindex(2, 2, 4):
        x = a[p, arm, :, k].tolist()
        y = b[p, arm, :, k].tolist()
        ranks.append(nlargest(11, map(max, x, y))[-1])
    return max(ranks)


def votes(pair, cut):
    a, b = pair
    return (a > cut) | (b > cut)


def margins(base, other):
    common = int((base & other).sum())
    lost = int((base & ~other).sum())
    gained = int((~base & other).sum())
    assert common + gained == other.sum() and common + lost == base.sum()
    return dict(common=common, lost=lost, gained=gained)


def relative(misses, new):
    return (misses - new) / misses if misses else None


def reachable(pair, cut):
    # Raising to the next distinct background score removes its entire tie.
    a, b = (s[:, :, :, 0, :].ravel().tolist() for s in pair)
    hist = Counter(v for v in map(max, a, b) if v > cut)
    count = hist.total()
    result = {count: cut}
    for v in sorted(hist):
        count -= hist[v]
        result[count] = v
    assert count == 0
    return result


def compare(pair, cut, base):
    a, b = pair
    calls = votes(pair, cut)
    bg = calls[:, :, :, 0, :]
    weak = calls[:, :, ::2, 1, :]
    strong = calls[:, :, 1::2, 1, :]
    ref = base[:, :, ::2, 1, :]
    a, b = (s[:, :, ::2, 1, :] > cut for s in (a, b))
    miss = int((~a & ~b).sum())
    overlap = int((a & b).sum())
    assert weak.sum() + miss == weak.size
    assert a.sum() + b.sum() - overlap == weak.sum()
    n = bg.shape[2]
    all_peak = int(bg.sum(axis=2).max())
    weak_peak = int(bg[:, :, ::2].sum(axis=2).max())
    budget = (100 * all_peak <= n and 200 * weak_peak <= n
              and 100 * int(bg.sum()) <= bg.size)
    delta = calls[:, :, :, 1, :].astype(int) - base[:, :, :, 1, :]
    return dict(cut=cut, sha256=hashlib.sha256(calls.tobytes(order="C")).hexdigest(),
                alarms=int(bg.sum()), backgrounds=bg.size, max_alarms=all_peak,
                max_weak_alarms=weak_peak, budget=budget, weak_n=weak.size,
                left=int(a.sum()), right=int(b.sum()), overlap=overlap,
                weak=int(weak.sum()), miss=miss, strong=int(strong.sum()),
                relative=relative(int((~ref).sum()), miss),
                min_hit_delta=[int(delta[:, :, j::2].sum(axis=2).min()) for j in (0, 1)],
                weak_vs_C=margins(ref, weak),
                strong_vs_C=margins(base[:, :, 1::2, 1, :], strong),
                alarms_vs_C=margins(base[:, :, :, 0, :], bg))


def recount(folder, split):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tie = np.zeros((2, 2, 12, 4))
    tie[:, :, :10] = 1
    assert threshold(tie, tie) == 0 and votes((tie, tie), 0).sum() == 160
    assert relative(0, 0) is None and relative(10, 7) == .3
    assert reachable((tie[..., None, :], tie[..., None, :]), 0) == {160: 0, 0: 1}
    n = {"dev": 1000, "check": 2000}[split]
    cal = read(folder / "cal.npz", (2, 2, 2000, 4, 9))
    data = read(folder / (split + ".npz"), (2, 2, n, 2, 4, 9))
    pairs, cuts, allowed = {}, {}, {}
    for key, (i, j) in PAIRS.items():
        cell = cal[..., i], cal[..., j]
        cuts[key] = threshold(*cell)
        assert votes(cell, cuts[key]).sum(axis=2).max() <= 10
        pairs[key] = data[..., i], data[..., j]
        allowed[key] = reachable(pairs[key], cuts[key])
    base = votes(pairs["C"], cuts["C"])
    rows = {}
    for key in PAIRS:
        rows[key] = compare(pairs[key], cuts[key], base)
        k = max(allowed["C"].keys() & allowed[key].keys())
        c, t = (votes(pairs[q], allowed[q][k]) for q in ("C", key))
        assert c[:, :, :, 0, :].sum() == t[:, :, :, 0, :].sum() == k
        rows[key]["equal"] = dict(alarms=k, **margins(c[:, :, ::2, 1, :],
                                                       t[:, :, ::2, 1, :]))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("split", choices=["dev", "check"])
    args = parser.parse_args()
    print(json.dumps(recount(args.folder, args.split), allow_nan=False))
