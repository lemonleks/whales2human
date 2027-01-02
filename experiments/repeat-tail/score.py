"""Joint draws of eligible repeat placements on the fixed #5063 fits."""
import runpy
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

import numpy as np

parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "repeat-eligibility/score.py"))
model = parent["P"]
N = 200_000


def hits(x, y):
    return sum(int(i) * j for i, j in zip(x, y, strict=True))


def independent_counts(rows, flags, gates):
    """Scan complete gates for each proposal. At most one return per block."""
    distribution = [1]
    i = 0
    while i < len(rows):
        start = rows[i].j
        end = start + 1
        i += 1
        while i < len(rows) and rows[i].j == end:
            end += 1
            i += 1
        block = rows[i-(end-start):i]
        assert not any(r.y for r in block[:-1])
        bits = list(flags[start:end])
        counts = [0, 0]
        for k in range(len(bits)):
            trial = list(flags)
            trial[start:end] = bits[k:] + bits[:k]
            if all(any(trial[j-2:j]) == gate for j, gate in gates.items()):
                counts[int(trial[end-1]) * block[-1].y] += 1
        distribution = [a*counts[0] + b*counts[1]
                        for a, b in zip(distribution+[0], [0]+distribution)]
    return distribution


def direction(rows, flags, gates, train, rng):
    blocks = [[r for _, r in items] for _, items in
              groupby(enumerate(rows), lambda item: item[1].j-item[0])]
    owner, choices = parent["rotate"](flags, blocks, gates, Counter(), False)
    indices = {}
    dist = np.array([1], dtype=object)
    for block in blocks:
        start = block[0].j
        options = choices[start]
        indices[start] = rng.integers(len(options), size=N)
        counts = Counter(hits(bits, [r.y for r in block]) for bits in options)
        dist = np.convolve(dist, [counts[0], counts[1]])
    assert dist.tolist() == independent_counts(rows, flags, gates)

    # The parent enumerates variants in Cartesian product order, last index fastest.
    variants = [v for _, v in parent["controls"](rows, flags, gates, Counter(), False)]
    flat = [r for v in variants for r in v]
    base = model["forecast"](train, flat, "both", "y")
    q = model["logistic"](model["forecast"](train, flat, "both", "x"))
    y = np.array([r.y for r in flat])
    full = base + model["BETA"] * (np.array([r.x for r in flat]) - q)
    gain = model["loss"](y, base) - model["loss"](y, full)
    result = np.zeros(N+2)  # observed, exact mean, then joint draws
    pos = 0
    for r, v in zip(rows, variants, strict=True):
        starts = sorted({owner[k] for k in range(r.j-4, r.j+1) if k in owner})
        index = indices[starts[0]]
        for s in starts[1:]:
            index = index * len(choices[s]) + indices[s]
        values = gain[pos:pos+len(v)]
        pos += len(v)
        result[0] += values[0]
        result[1] += values.mean()
        result[2:] += values[index]
    return result, dist


def report(label, g):
    k = int(np.count_nonzero(g[2:] >= g[0]-1e-10))
    p, z = k/N, 1.96
    mid = (p+z*z/(2*N))/(1+z*z/N)
    half = z*np.sqrt(p*(1-p)/N+z*z/(4*N*N))/(1+z*z/N)
    print(label, *(f"{x:.8f}" for x in (g[0], g[1], g[2:].mean())),
          k, f"{p:.6f} [{mid-half:.6f}, {mid+half:.6f}]")


def replay(name, tags):
    rng = np.random.default_rng(5063)
    print(name)
    groups = {}
    for pair, sides in parent["PAIRS"].items():
        groups[pair] = [parent["screen"](a, b, tags, Counter())
                        for a, b in (sides, sides[::-1])]
    scores = []
    total = np.array([1], dtype=object)
    n = returns = matched = 0
    print("pair observed exact_mean draw_mean >=observed fraction Wilson95")
    for pair, directions in groups.items():
        train = [r for key in groups if key != pair for rows, _ in groups[key] for r in rows]
        pair_score = np.zeros(N+2)
        size = 0
        for rows, gates in directions:
            g, dist = direction(rows, tags[rows[0].a].mark, gates, train, rng)
            pair_score += g
            size += len(rows)
            returns += sum(r.y for r in rows)
            matched += sum(r.x*r.y for r in rows)
            total = np.convolve(total, dist)
        n += size
        scores.append(pair_score/size)
        report(pair, scores[-1])
    mean = np.mean(scores, axis=0)
    if name == "repaired":
        assert (n, returns, len(total)-1, matched) == (392, 60, 113, 38)
        assert np.max(abs(mean[:2]-[.005158, .001925])) < 1e-6
    report("all", mean)
    for i, pair in enumerate(groups):
        report("omit"+pair, np.mean(scores[:i]+scores[i+1:], axis=0))
    tail = sum(total[matched:])
    print("minutes returns hits expected", n, returns, matched,
          f"{sum(i*w for i,w in enumerate(total))/sum(total):.6f}")
    print("hit tail", tail, "/", sum(total), f"= {tail/sum(total):.8f}")


if __name__ == "__main__":
    assert [hits(x, [0, 1]) for x in ("01", "10", "11", "11")] == [1, 0, 1, 1]
    original, repaired, excluded = parent["read"](Path(sys.argv[1]))
    replay("repaired", repaired)
    replay("original", original)
    replay("excluded", excluded)
