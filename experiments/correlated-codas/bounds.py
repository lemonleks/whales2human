"""Exact gain ranges over coherent mixtures of paired counts."""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from incidence import panel, run


def assignments(obs):
    changed = np.flatnonzero(obs[:, 0] != obs[:, 1])
    assert len(changed) == 6
    bits = (np.arange(2 ** len(changed))[:, None] >> np.arange(len(changed))) & 1
    seq = np.tile(obs[:, 0], (len(bits), 1))
    seq[:, changed] = obs[changed, bits]
    assert np.array_equal(seq[[0, -1]], obs.T)
    return seq


def summarize(series, days, edges):
    dates, n = np.unique(days[edges], return_counts=True)
    blocks = run.BLOCK[dates]
    if len(set(blocks)) < 3:
        raise ValueError("abstain with fewer than three supported blocks")
    gains = run.scores(series, days, edges)
    by_block = [gains[:, blocks == b].mean(1) for b in sorted(set(blocks))]
    means = np.stack((gains.mean(1), np.mean(by_block, axis=0),
                      np.average(gains, axis=1, weights=n)), axis=1)
    return dates, gains, means


def numbers(values):
    return " ".join(f"{z:+.9f}" for z in values)


def main(table, pairs):
    obs, days, targets = panel(table, pairs)
    seq = assignments(obs)
    unique, ids = np.unique(np.clip(seq, 4, 8), axis=0, return_inverse=True)
    ids = ids.ravel()
    print("assignments", len(seq), "distinct binned", len(unique))
    print("omit weight minimum maximum all-a all-b")
    for omit in [None, *sorted(set(run.BLOCK))]:
        edges = targets[run.BLOCK[days[targets]] != omit] if omit is not None else targets
        dates, gains, means = summarize(unique, days, edges)
        name = "none" if omit is None else "+".join(
            d for d, b in zip(run.DAYS, run.BLOCK) if b == omit)
        for label, scores in zip(("date", "block", "edge"), means.T, strict=True):
            print(name, label, numbers([scores.min(), scores.max(), scores[ids[0]], scores[ids[-1]]]))
        if omit is None:
            for day, row in zip(dates, gains.T, strict=True):
                print("date", run.DAYS[day], numbers([row.min(), row.max(), row[ids[0]], row[ids[-1]]]))


if __name__ == "__main__":
    main(*sys.argv[1:])
