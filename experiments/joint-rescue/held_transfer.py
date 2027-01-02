"""Spend the original B budget on development, then transfer k unchanged."""
# SPDX-License-Identifier: MIT
from collections import Counter
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held_pairs


def archive():
    tags = (HERE / "held-cal.txt").read_text().splitlines()
    line, = [s for s in tags if s.startswith("cuts E U K J ")]
    return tuple(map(float, line.split()[5:]))


def select(background, e, minimum, budget):
    # For strict exceedance a change occurs only at a score itself.
    grid = sorted({minimum} | {s[2] for s in background.values() if s[2] > minimum})
    for k in grid:
        if sum(s[0] > e or s[2] > k for s in background.values()) <= budget:
            return k
    raise ValueError("The common vote alone exceeds the budget")


def analyze(rows, flags, cuts):
    background, target = rows
    e, u, k = cuts
    result = {}
    for family, col, t in (("B", 1, u), ("H", 2, k)):
        def active(data):
            return {x for x, v in data.items() if v[0] > e or v[col] > t}
        hits = active(target)
        weak = {x for x in hits if x[1] % 2 == 0}
        result[family] = (active(background), weak, hits-weak)
    for name, other in (("H", "B"), ("B", "H")):
        for i, label in enumerate(("background", "weak", "strong")):
            extra = result[name][i] - result[other][i]
            result[name, label, "extra"] = extra
            if i:
                for status in (0, 1):
                    chosen = {x for x in extra if flags[x[:2]] == status}
                    result[name, label, status] = (chosen, chosen-result[name][0])
    return result


def reduction(result, split):
    start, n = held_pairs.SPLITS[split]
    rng = np.random.default_rng(1709)
    draws = np.zeros((2000, 2), dtype=int)
    for panel in "NV":
        pair = []
        for method in "BH":
            hits = Counter(i for p, i, a, k in result[method][1] if p == panel)
            pair.append([hits[i] for i in range(start, start+n, 2)])
        grouped = np.array(pair).T
        draws += grouped[rng.integers(n//2, size=(2000, n//2))].sum(1)
    b, h = [len(result[m][1]) for m in "BH"]
    den = 8*n - draws[:, 0]
    if b == 8*n or den.min() == 0:
        return None
    return (100*(h-b)/(8*n-b),
            *np.percentile(100*(draws[:, 1]-draws[:, 0])/den, [2.5, 97.5]))


def main():
    native, rows, flags = held_pairs.load(HERE / "held-tails.txt")
    e, u, minimum, _ = archive()
    dev = rows["dev"][0]
    assert sum(s[0] > e or s[1] > u for s in dev.values()) == 27
    k = select(dev, e, minimum, 27)
    print("e u minimum_k transferred_k", e, u, minimum, k)
    for split in ("dev", "check"):
        for data in rows[split]:
            for s in data.values():
                assert all((v > a) == (v > b) for v, a, b in zip(s, native, archive()))
        result = analyze(rows[split], flags, (e, u, k))
        for i, label in enumerate(("background", "weak", "strong")):
            print(split, label, "B H H-only B-only", len(result["B"][i]), len(result["H"][i]),
                  *(len(result[m, label, "extra"]) for m in "HB"))
            if i:
                for method in "HB":
                    for status, kind in enumerate(("unchanged", "replacement")):
                        extra, gone = result[method, label, status]
                        counts = [v for a in (extra, gone) for v in (len(a), len({x[:2] for x in a}))]
                        print(method+"-only", kind, "extra_views groups absent_views groups", *counts)
        r = reduction(result, split)
        print(split, "weak reduction percent and limits",
              "undefined" if r is None else " ".join(f"{x:.6f}" for x in r))
        if split == "check":
            extra, gone = result["H", "weak", 0]
            print("alarm gate", len(result["H"][0]) <= len(result["B"][0]),
                  "reduction gate", bool(r is not None and r[0] >= 30 and r[1] > 0),
                  "removal gate", len(gone)*2 > len(extra))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
