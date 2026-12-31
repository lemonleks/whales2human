"""Reverse the pulse and read offsets on the same synthetic records."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-read"))
import offsets as parent
from offsets import N, RATES, SHIFT, base, endpoints, matched, rates, terms

REPLAY, FIRST = 480, 512
# The renderer subtracts the offset. A negative step puts a mark later.
CELLS = parent.CROSS + ((0, -1), (-1, 0), (-1, -1))
EARLIER, LATER = [0, 1, 2, 3], [0, 4, 5, 6]


def check_grid(times, reverse=False):
    """Check real and integer positions, including rounding near sample boundaries."""
    def positions(t):
        if reverse:
            t = np.stack([[base.reversed_gaps(x) for x in (row[:-1], row[1:])] for row in t])
        return RATES[1] * t

    zero, early, late = [positions(times + offset) for offset in (0., -SHIFT, SHIFT)]
    errors = np.stack([early-zero+.5, late-zero-.5, late-early-1, (early % 1)-(late % 1)])
    limit = 2e-10 if reverse else 1e-10
    np.testing.assert_allclose(errors, 0., atol=limit, rtol=0)
    for index in (np.floor, rates.readout.nearest):
        np.testing.assert_array_equal(index(early)+1, index(late))
    return np.max(abs(errors))


def contacts(late, pairs):
    masks = []
    for offset in (0., -SHIFT, SHIFT):
        gaps = np.diff(np.floor(RATES[1]*(late+offset)), axis=1)
        masks.append(endpoints(gaps == 3))
    np.testing.assert_array_equal(masks[1], masks[2])
    n = np.stack([mask.ravel()[pairs].sum(axis=0) for mask in masks])
    np.testing.assert_array_equal(n[0], [len(pairs), 0])
    return n


def record(rep):
    times = [base.schedule(rep, c) for c in (0, 1)]
    late = times[0][1]
    grid_errors = [check_grid(late), check_grid(times[1][1]), check_grid(late, reverse=True)]
    matches, counts, nearest, _, _ = matched.design(late)
    pairs = np.concatenate(matches[:2])
    gaps = nearest.ravel()[pairs]
    error = abs(gaps[:, 0]-gaps[:, 1])
    if np.unique(pairs).size != pairs.size or np.any(error > matched.LIMIT):
        raise ValueError("invalid matches")
    hits = contacts(late, pairs)
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    low, first = parent.evaluate(rep, RATES[0], times, arms, ((0, 0),))
    high, other = parent.evaluate(rep, RATES[1], times, arms, CELLS)
    scores = np.stack([matched.paired(low[0]-x, pairs) for x in high])
    for _, read, pulse, _ in (EARLIER, LATER):
        direct = matched.paired(high[pulse]-high[read], pairs)
        np.testing.assert_allclose(scores[read]-scores[pulse], direct, rtol=1e-12, atol=1e-12)
    choices = np.concatenate((first, other))
    return (scores, counts[:2].sum(axis=0), error, choices[:, :, 0], choices[:, :, 1],
            hits, grid_errors)


def replay(records):
    rows, counts, _, votes, ties, _ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [758, 4628, 722])
    comparisons = parent.contrasts(np.stack(rows))
    listed, control = np.stack([comparisons[k].mean(axis=0) for k in ("00", "01", "10", "11", "D")]).T
    observed = np.stack([listed, listed-control])
    np.testing.assert_allclose(observed, [[.0148698, -.0464880, .0035802, -.0234777, -.0500683],
                                          [.0276892, -.0357755, .0120673, -.0107942, -.0478427]],
                               rtol=0, atol=1e-7)
    if not parent.controls(np.stack(votes), np.stack(ties)):
        raise ValueError("#5086 controls failed")
    print("#5086 replay R W pairs", *totals)
    print("00 0E E0 EE D listed", terms.fmt(observed[0]))
    print("00 0E E0 EE D net", terms.fmt(observed[1]), flush=True)


def compare(scores):
    # The four-cell estimator verifies both paths to the joint drop and interaction.
    early, late = [parent.contrasts(scores[:, ix]) for ix in (EARLIER, LATER)]
    delta = {key: late[key]-early[key] for key in ("D", "P0", "Q0", "J")}
    np.testing.assert_allclose(delta["D"], delta["P0"]-delta["Q0"], atol=1e-12, rtol=1e-12)
    changes = {"K": delta["D"], "M": (late["D"]+early["D"])/2,
               "change P0": delta["P0"], "change Q0": delta["Q0"], "change J": delta["J"]}
    return early, late, changes


def decision(early, late, ok):
    # The former experiment tested D > 0. Here the prediction is D < 0.
    e, l = [matched.verdict(-x, ok) for x in (early, late)]
    if e == l == "supported":
        ordering = "Q > P in both directions"
    elif {e, l} == {"supported", "contradicted"}:
        ordering = "reversed"
    else:
        ordering = "persistence not established"
    return l, ordering


def summarize(name, values):
    listed, unrelated = values.T
    for label, x in (("listed", listed), ("unrelated", unrelated), ("net", listed-unrelated)):
        if not np.isfinite(x).all():
            print(name, label, "unavailable")
            continue
        omit = (x.sum()-x)/(len(x)-1)
        print(name, label, terms.fmt(base.interval(x)), *terms.signs(x),
              terms.fmt([omit.min(), omit.max()]))


def output(records):
    rows, counts, errors, votes, ties, hits, precision = zip(*records, strict=True)
    early, late, changes = compare(np.stack(rows))
    r, w, k = np.sum(counts, axis=0)
    print("R W pairs unmatched R W", r, w, k, r-k, w-k)
    print("Runs without pairs", sum(len(x) == 0 for x in errors))
    if all(len(x) for x in errors):
        print("Mean and max absolute gap mismatch ms",
              terms.fmt([1000*np.mean([x.mean() for x in errors]),
                         1000*max(x.max() for x in errors)]))
    print("Max grid errors listed unrelated reversed in samples",
          *(f"{x:.4g}" for x in np.max(precision, axis=0)))
    for name, n in zip(("0", "E", "L"), np.sum(hits, axis=0), strict=True):
        print("Plant", name, "touching a three-sample gap R W", *n)

    votes, ties = np.stack(votes), np.stack(ties)
    checks = []
    for name, indices in (("E", EARLIER), ("L", LATER)):
        print("Controls with 1 =", name)
        cols = [0] + [i+1 for i in indices]
        checks.append(parent.controls(votes[:, cols], ties[:, cols]))
    print("Run eligible R W pairs, D(E) D(L) K each listed unrelated net")
    for i, count in enumerate(counts):
        row = []
        for series in (early["D"], late["D"], changes["K"]):
            x, u = series[i]
            row.extend((x, u, x-u))
        print(FIRST+i, *count, terms.fmt(row))
    print("Mean 95% lower upper, signs + 0 -, range of leave-one-out means")
    for side, table in (("E", early), ("L", late)):
        for name, values in table.items():
            summarize(side+" "+name, values)
    for name, values in changes.items():
        summarize(name, values)
    verdict, ordering = decision(early["D"], late["D"], all(checks))
    print("Primary D(L)", verdict)
    print("Ordering", ordering)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(parent.record, range(REPLAY, REPLAY+N)))
        output(pool.map(record, range(FIRST, FIRST+N)))
