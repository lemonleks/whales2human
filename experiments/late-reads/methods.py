"""Compare paired half-sample shifts with linear and nearest late reads."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "offset-direction"))
import direction as previous
from direction import CELLS, EARLIER, LATER, N, RATES, SHIFT, base, matched, parent, rates, terms

FIRST = 544


def controls(votes, ties):
    checks = []
    for name, indices in (("E", EARLIER), ("L", LATER)):
        print("Controls with 1 =", name)
        cols = [0] + [i+1 for i in indices]
        checks.append(parent.controls(votes[:, cols], ties[:, cols]))
    return all(checks)


def replay(records):
    rows, counts, _, votes, ties, _, _ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [738, 4487, 701])
    cells = np.stack(rows)
    early, late, changes = previous.compare(cells)
    series = [*cells.swapaxes(0, 1), early["D"], late["D"], changes["M"]]
    listed, control = np.mean(series, axis=1).T
    observed = np.stack([listed, listed-control])
    expected = [[.0558789, -.0112323, .0349156, .0054400, -.0095840, .0367610, .0048079,
                 -.0461479, -.0463451, -.0462465],
                [.0553180, -.0115713, .0448580, .0035151, -.0125019, .0341971, .0041717,
                 -.0564294, -.0466990, -.0515642]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-7)
    if not controls(np.stack(votes), np.stack(ties)):
        raise ValueError("#5088 controls failed")
    print("#5088 replay R W pairs", *totals)
    print("00 0E E0 EE 0L L0 LL D(E) D(L) M listed", terms.fmt(observed[0]))
    print("00 0E E0 EE 0L L0 LL D(E) D(L) M net", terms.fmt(observed[1]), flush=True)


def split_reads(projections):
    """Keep the late method. Average over the same two training methods."""
    if rates.stages.METHODS != ("LL", "NL", "LN", "NN"):
        raise ValueError("expected the training method first and late method last")
    if not np.isfinite(projections).all():
        raise ValueError("nonfinite mark projection")
    # Operator, training/late combination, divisor, subset, block, mark.
    neighbors = projections[:, :, :, 0] - projections[:, :, :, 1]
    scale = neighbors[:, :, 1] - neighbors[:, :, 0]
    values = scale[0] - scale[1]
    linear, nearest = values[:2].mean(axis=0), values[2:].mean(axis=0)
    pooled = values.mean(axis=0)
    np.testing.assert_allclose((linear+nearest)/2, pooled, rtol=1e-12, atol=1e-12)
    return np.stack([linear, nearest, pooled])


def evaluate(rep, rate, times, arms, cells):
    """Use the original renderer and all four methods for the ordinary controls."""
    noise = next(rates.readout.records(rep, rate))
    stream = parent.render(noise, rate, times, arms, cells)
    grids, empty = next(stream)
    free = next(stream)
    votes = {cell: [parent.decisions(empty[cell[1]], empty[cell[1]])] for cell in cells}
    draws = {cell: [] for cell in cells}

    def score(first, second):
        for cell in cells:
            votes[cell].extend(parent.decisions(a[cell][0], b[cell][0])
                               for a, b in zip(first, second, strict=True))

    score(free, free)
    for moved in stream:
        for first, second in ((free, moved), (moved, free), (moved, moved)):
            score(first, second)
        for cell in cells:
            _, _, u, d = grids[cell[1]]
            draws[cell].append([
                [split_reads(rates.compare(fit[c][cell][0], free[c][cell][1],
                                           moved[c][cell][1], d, u)) for c in (0, 1)]
                for fit in (free, moved)])
    # Cell, stream, late method (including pooled), block, mark.
    return np.mean(list(draws.values()), axis=(1, 2)), np.stack(list(votes.values()))


def retained(late, pairs, high):
    """One of the two half-step shifts must leave the nearest read unchanged."""
    original, early, later = [rates.readout.nearest(RATES[1]*(late+t)) for t in (0., -SHIFT, SHIFT)]
    np.testing.assert_array_equal(later-early, 1)
    same = np.stack([original == early, original == later])
    np.testing.assert_array_equal(same.sum(axis=0), 1)
    for mask, cell in zip(same, (EARLIER[1], LATER[1]), strict=True):
        np.testing.assert_allclose(high[cell, :, 1][:, mask], high[0, :, 1][:, mask],
                                   rtol=1e-12, atol=1e-12)
    flat = same.reshape(2, -1)
    return np.column_stack([flat.sum(axis=1), flat[:, pairs].sum(axis=1)])


def record(rep):
    times = [base.schedule(rep, c) for c in (0, 1)]
    late = times[0][1]
    precision = [previous.check_grid(late), previous.check_grid(times[1][1]),
                 previous.check_grid(late, reverse=True)]
    matches, counts, nearest, _, _ = matched.design(late)
    pairs = np.concatenate(matches[:2])
    errors = abs(np.diff(nearest.ravel()[pairs], axis=1)).ravel()
    if np.unique(pairs).size != pairs.size or np.any(errors > matched.LIMIT):
        raise ValueError("invalid matches")
    hits = previous.contacts(late, pairs)
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    low, first = evaluate(rep, RATES[0], times, arms, ((0, 0),))
    high, other = evaluate(rep, RATES[1], times, arms, CELLS)
    unchanged = retained(late, pairs, high)

    def paired(x):
        # matched.paired takes just two streams. Never flatten methods into marks.
        return np.stack([matched.paired(method, pairs) for method in x.swapaxes(0, 1)])

    scores = np.stack([paired(low[0]-x) for x in high], axis=1)
    np.testing.assert_allclose(scores[:2].mean(axis=0), scores[2], rtol=1e-12, atol=1e-12)
    for _, read, pulse, _ in (EARLIER, LATER):
        np.testing.assert_allclose(scores[:, read]-scores[:, pulse], paired(high[pulse]-high[read]),
                                   rtol=1e-12, atol=1e-12)
    votes = np.concatenate([first, other])
    return (scores[:2], counts[:2].sum(axis=0), errors, votes[:, :, 0], votes[:, :, 1],
            hits, precision, unchanged)


def contrasts(scores):
    """Within each record form both method scores, then their paired difference."""
    tables = {}
    for name, cells in zip(("linear", "nearest"), scores.swapaxes(0, 1), strict=True):
        early, late, changes = previous.compare(cells)
        labels = ("00", "0E", "E0", "EE", "0L", "L0", "LL")
        table = dict(zip(labels, cells.swapaxes(0, 1), strict=True))
        for side, values in (("E", early), ("L", late)):
            for key in ("P0", "Q0", "J", "D"):
                table[side+" "+key] = values[key]
        table["M"] = changes["M"]
        tables[name] = table
    linear, nearest = tables.values()
    diff = {key: linear[key]-nearest[key] for key in linear if key.startswith(("E ", "L "))}
    diff["B"] = linear["M"]-nearest["M"]
    for value in ((diff["E D"]+diff["L D"])/2,
                  (diff["E P0"]-diff["E Q0"]+diff["L P0"]-diff["L Q0"])/2):
        np.testing.assert_allclose(diff["B"], value, rtol=1e-12, atol=1e-12)
    return tables, diff


def output(records):
    scores, counts, gaps, votes, ties, hits, precision, kept = zip(*records, strict=True)
    tables, diff = contrasts(np.stack(scores))
    r, w, n = np.sum(counts, axis=0)
    print("R W pairs unmatched R W", r, w, n, r-n, w-n)
    print("Runs without pairs", sum(len(x) == 0 for x in gaps))
    if all(len(x) for x in gaps):
        print("Mean and max absolute gap mismatch ms",
              terms.fmt([1000*np.mean([x.mean() for x in gaps]), 1000*max(x.max() for x in gaps)]))
    print("Max grid errors listed unrelated reversed in samples",
          *(f"{x:.4g}" for x in np.max(precision, axis=0)))
    for name, row in zip(("0", "E", "L"), np.sum(hits, axis=0), strict=True):
        print("Plant", name, "touching a three-sample gap R W", *row)
    for name, row in zip(("E", "L"), np.sum(kept, axis=0), strict=True):
        print("Nearest index unchanged", name, "all R W", *row)
    valid = controls(np.stack(votes), np.stack(ties)) and all(len(x) for x in gaps)
    print("Run R W pairs, linear D(E) D(L) nearest D(E) D(L) B each listed unrelated net")
    columns = [t[k] for t in tables.values() for k in ("E D", "L D")]
    for i, count in enumerate(counts):
        row = []
        for values in (*columns, diff["B"]):
            x, u = values[i]
            row.extend((x, u, x-u))
        print(FIRST+i, *count, terms.fmt(row))
    print("Mean 95% lower upper, signs + 0 -, range of leave-one-out means")
    for method, table in (*tables.items(), ("linear-nearest", diff)):
        for key, values in table.items():
            previous.summarize(method+" "+key, values)
    for method, table in tables.items():
        _, order = previous.decision(table["E D"], table["L D"], valid)
        print(method, order)
    print("Primary B < 0", matched.verdict(-diff["B"], valid))
    if valid:
        # The plan asked for leave-one-out means. These intervals are exploratory.
        print("Post hoc checks on direction averages")
        for key in ("P0", "Q0"):
            previous.summarize("linear-nearest mean "+key, (diff["E "+key]+diff["L "+key])/2)
        net = diff["B"][:, 0]-diff["B"][:, 1]
        omit = np.stack([base.interval(np.delete(net, i)) for i in range(len(net))])
        print("Net B intervals containing zero after one omission",
              np.sum((omit[:, 1] <= 0) & (omit[:, 2] >= 0)), "of", len(omit))
        i = omit[:, 2].argmax()
        print("Largest upper bound omitting", FIRST+i, terms.fmt(omit[i]))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(previous.record, range(previous.FIRST, FIRST)))
        output(pool.map(record, range(FIRST, FIRST+N)))
