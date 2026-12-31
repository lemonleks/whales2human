"""Shift the sampling grid without redefining matched marks or pulse groups."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
import matched as parent
from matched import N, RATES, base, rates, show, terms
from subsets import endpoints

REPLAY, FIRST = 320, 416
HIGH = RATES[1]
SHIFT = .5 / HIGH
GRIDS = ((10, 0.), (HIGH, 0.), (HIGH, SHIFT))


def replay(records):
    rows, counts, *_ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)[:2].sum(axis=0)
    np.testing.assert_array_equal(totals, [764, 4759, 730])
    listed, unrelated = np.mean([row["matched"] for row in rows], axis=0)
    values = listed, listed-unrelated
    np.testing.assert_allclose(values, [.0332055, .0265599], rtol=0, atol=1e-7)
    print("#4975 replay R W pairs listed net", *totals, terms.fmt(values), flush=True)


def geometry(late, pairs):
    """Count physical contacts with either neighbor on the two higher grids."""
    distances, contacts = [], []
    for p in (0., SHIFT):
        at = HIGH * (late - p)
        u = at % 1
        distances.append(np.minimum(u, 1-u))
        touches = endpoints(np.diff(np.floor(at), axis=1) == 3)
        contacts.append(touches.ravel()[pairs].sum(axis=0))
    np.testing.assert_allclose(distances[0] + distances[1], .5, rtol=0, atol=3e-11)
    np.testing.assert_array_equal(contacts[0], [len(pairs), 0])
    return np.stack([x.ravel()[pairs] for x in distances]), np.stack(contacts)


def contrast(low, original, shifted, pairs):
    a = parent.paired(low-original, pairs)
    b = parent.paired(low-shifted, pairs)
    np.testing.assert_allclose(a-b, parent.paired(shifted-original, pairs),
                               rtol=1e-12, atol=1e-12)
    return np.stack([a, b, a-b])


def record(rep):
    times = [base.schedule(rep, c) for c in (0, 1)]
    late = times[0][1]
    matches, counts, nearest, _, _ = parent.design(late)
    pairs = np.concatenate(matches[:2])
    if np.unique(pairs).size != pairs.size:
        raise ValueError("reused focal mark")
    gaps = nearest.ravel()[pairs]
    errors = gaps[:, 0] - gaps[:, 1]
    if np.any(abs(errors) > parent.LIMIT):
        raise ValueError("gap tolerance exceeded")
    distances, contacts = geometry(late, pairs)

    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    marks, votes, ties = [], [], []
    for f, p in GRIDS:
        _, credit, tied, z = rates.cell(f, rep, arms, [arms[0][0][1]], origin=p)
        # Complete minus focal, then fixed minus ordinary, then D2 minus raw.
        h = (z[:, 0] - z[:, 1]).mean(axis=(3, 4, 5))
        change = h[1] - h[0]
        marks.append(change[0] - change[1])
        votes.append(credit)
        ties.append(tied)
    return (contrast(*marks, pairs), counts[:2].sum(axis=0), errors, distances,
            contacts, np.stack(votes), np.stack(ties))


def output(records):
    rows, counts, errors, distances, contacts, votes, ties = zip(*records, strict=True)
    print("Runs", FIRST, "through", FIRST+N-1)
    print("Run eligible R W pairs")
    for rep, row in enumerate(counts, FIRST):
        print(rep, *row)
    r, w, k = np.sum(counts, axis=0)
    print("R W pairs unmatched R W", r, w, k, r-k, w-k)
    print("Runs missing pairs", sum(len(x) == 0 for x in errors))
    if all(len(x) for x in errors):
        terms.show("signed gap error ms", 1000*np.array([x.mean() for x in errors]))
        terms.show("absolute gap error ms", 1000*np.array([abs(x).mean() for x in errors]))
        print("max absolute gap error ms", f"{1000*max(abs(x).max() for x in errors):.7f}")
        means = np.stack([x.mean(axis=1) for x in distances])
        for j, name in enumerate(("original", "shifted")):
            print(name, "R W touching a three-sample gap", *np.sum(contacts, axis=0)[j])
            a, b = means[:, j].T
            terms.show(name+" R distance in samples", a)
            terms.show(name+" W distance in samples", b)
            terms.show(name+" R-W distance in samples", a-b)

    controls = []
    votes = np.stack(votes)
    totals = np.sum(ties, axis=0)
    for i, (f, p) in enumerate(GRIDS):
        for j, op in enumerate(("D2", "I")):
            print(f, p, op, "ties", totals[i, :, j].sum())
            controls.append(terms.controls(votes[:, i, :, j]))
    scores = np.stack(rows)
    print("Mean and individual 95% intervals")
    for j, name in enumerate(("original", "shifted", "original minus shifted")):
        show(name, scores[:, j], FIRST)
        rates.runs(name + " unrelated", scores[:, j, 1], FIRST)
    print("Primary", parent.verdict(scores[:, 2], all(controls)))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(parent.record, range(REPLAY, REPLAY+N)))
        output(pool.map(record, range(FIRST, FIRST+N)))
