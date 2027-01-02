"""Exhaustive scalar check independent of array indexing and weighting."""

from itertools import product
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
from incidence import panel, run, incidence


def cases():
    # The middle pair straddles the break. Never count that as a link.
    d = np.zeros(5, dtype=int)
    e = np.array([1, 3, 4])
    m = np.array([False, True, True, True, False])
    assert list(incidence(m, d, e)) == [(0, 3, 2, 1, 1, 1, 3)]
    try:
        bounds.summarize(np.ones((1, 5)), d, e)
    except ValueError as exc:
        assert "abstain" in str(exc)
    else:
        raise AssertionError("unsupported block count")


def main(table, pairs):
    obs, days, targets = panel(table, pairs)
    seq = bounds.assignments(obs)
    # Choose only at disagreements. Derive days and weights by walking the edges.
    slots = [i for i, (a, b) in enumerate(obs) if a != b]
    direct = set()
    for chosen in product(*(obs[i] for i in slots)):
        alternative = obs[:, 0].copy()
        alternative[slots] = chosen
        direct.add(tuple(alternative))
    assert set(map(tuple, seq)) == direct and len(direct) == 64
    assert len({tuple(np.clip(r, 4, 8)) for r in direct}) == 64
    per_day = pooled = 0
    for omit in (None, 0, 1, 2, 3):
        edges = np.array([t for t in targets if run.BLOCK[days[t]] != omit])
        dates, gains, means = bounds.summarize(seq, days, edges)
        for series, actual, combined in zip(seq, gains, means, strict=True):
            scores = dict(zip(dates, run.direct(series, days, edges), strict=True))
            np.testing.assert_allclose(actual, list(scores.values()), rtol=0, atol=1e-12)
            blocks = {run.BLOCK[d] for d in dates}
            by_block = [mean(z for d, z in scores.items() if run.BLOCK[d] == b)
                        for b in blocks]
            by_edge = [scores[days[t]] for t in edges]
            alt = [mean(scores.values()), mean(by_block), mean(by_edge)]
            np.testing.assert_allclose(combined, alt, rtol=0, atol=1e-12)
            per_day += len(actual)
            pooled += len(combined)
    print("chain break and inadequate support checked")
    print("64 assignments, scalar checks", per_day, "date and", pooled, "pooled gains")


if __name__ == "__main__":
    cases()
    main(*sys.argv[1:])
