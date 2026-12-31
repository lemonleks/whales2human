"""Shift preceding and following pulses separately at fixed focal pulses and reads."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, design, rates, terms

REPLAY, FIRST, SIZE = 704, 832, 128
SHIFT = {"0": 0., "E": -.040, "L": .040}
COMMON = ("00", "EE", "LL")
CELLS = ("00", "E0", "0E", "EE", "L0", "0L", "LL")


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-12, atol=1e-12)


def geometry(positions, ids, cells):
    """Check the complete local block with the chosen ordinal fixed."""
    block, mark = np.unravel_index(ids, positions["0"].shape)
    side = np.arange(positions["0"].shape[1]) - mark[:, None]
    center = positions["0"][block, mark, None]
    if "E" in positions:
        early, late = positions["E"], positions["L"]
        np.testing.assert_allclose(early % 1, late % 1, rtol=0, atol=1e-10)
        for index in (np.floor, rates.readout.nearest):
            np.testing.assert_array_equal(index(early)+1, index(late))
    contacts = []
    for i, j in cells:
        mixed = np.where(side < 0, positions[i][block],
                         np.where(side > 0, positions[j][block], center))
        gaps = np.diff(np.floor(mixed), axis=1)
        if np.any(gaps < 3) or np.any(np.diff(rates.readout.nearest(mixed), axis=1) < 3):
            raise ValueError("mixed placement violates minimum spacing")
        touched = np.abs(np.floor(mixed)-np.floor(center)) == 3
        contacts.append(touched.any(axis=1).reshape(-1, 2).sum(axis=0))
    return np.stack(contacts)


def separate(signal, indices, origin):
    """Split at the original ordinal in this rendering, even outside the read."""
    values = signal[indices]
    before = values * (indices < origin[:, None])
    after = values * (indices > origin[:, None]+1)
    center = values-before-after
    np.testing.assert_array_equal(before+center+after, values)
    return before, center, after


def additive(x):
    """Cell axis first. Check both directions when the single shifts are present."""
    if len(x) == len(CELLS):
        close(x[0]+x[[3, 6]], x[[1, 4]]+x[[2, 5]])


def assemble(parts, cells):
    center = parts["0"][1]
    complete = np.stack([parts[i][0]+center+parts[j][2] for i, j in cells])
    additive(complete)
    return np.stack([complete, np.broadcast_to(center, complete.shape)])


def neighbor_terms(raw, clean, frac, lengths):
    # Operator, late method, complete/focal, placement, mark, vector element.
    samples = np.broadcast_to(raw, (*clean.shape, 3)).copy()
    samples[..., 0] += clean
    reads = rates.reads(samples, frac)
    fixed = (reads[:, :, 0]-reads[:, :, 1])/lengths[:, :, None]
    unit = rates.readout.unit(reads)
    ordinary = unit[:, :, 0]-unit[:, :, 1]
    # A raw read cannot contain both sides. A differenced read can.
    additive(np.moveaxis(fixed, 2, 0))
    additive(ordinary[1].swapaxes(0, 1))
    return fixed-ordinary


def evaluate(rep, rate, schedules, arms, pairs, cells):
    """Fit only on early data. Compute the late projection only for matched marks."""
    noise = next(rates.readout.records(rep, rate))
    early, late = schedules[0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(rate*background, len(noise))
    ids = pairs.ravel()
    ix, u = rates.spans(rate*late.ravel()[ids], len(noise))
    lengths = rates.noise_norm(noise[ix], u)
    hits, scores = [], []
    for (starts, marks), masks in zip(schedules, arms, strict=True):
        shifted = {i: marks+dt for i, dt in SHIFT.items() if i+i in cells}
        positions = {i: rate*x for i, x in shifted.items()}
        hits.append(geometry(positions, ids, cells))

        def placement(mask):
            parts = {}
            for i, x in shifted.items():
                signal = rates.plant((starts, x), rate, mask, len(noise))
                if i == "0":
                    raw = noise[train].copy()
                    raw[..., 0] += signal[train]
                    vectors = rates.readout.unit(rates.reads(raw, frac)).mean(axis=-2)
                    weights = np.array([[base.template(v) for v in op] for op in vectors])
                origin = np.floor(positions[i].ravel()[ids]).astype(int)
                parts[i] = separate(signal, ix, origin)
            clean = assemble(parts, cells)
            return weights, neighbor_terms(noise[ix], clean, u, lengths)

        original, free = placement(masks[0])
        draws = []
        for mask in masks[1:]:
            moved, other = placement(mask)
            # Linearity allows averaging both early methods and placements before projection.
            weights = (original+moved).mean(axis=1)/2
            z = np.einsum("omcpk,ok->omcp", free-other, weights)
            draws.append(z[0]-z[1])
        h = np.mean(draws, axis=0)
        if not np.isfinite(h).all():
            raise ValueError("nonfinite projection")
        scores.append(h[..., ::2]-h[..., 1::2])
    return np.stack(scores, axis=-1), np.stack(hits)


def record(rep):
    cells = COMMON if rep < FIRST else CELLS
    schedules = [base.schedule(rep, c) for c in (0, 1)]
    matches, counts, nearest, _, _ = design(schedules[0][1])
    pairs = np.concatenate(matches[:2])
    counts = counts[:2].sum(axis=0)
    if not len(pairs):
        return counts, None
    gaps = abs(np.diff(nearest.ravel()[pairs], axis=1)).ravel()
    if np.unique(pairs).size != pairs.size or np.any(gaps > LIMIT):
        raise ValueError("invalid matched marks")
    arms = [rates.masks(s, 10, rep, c) for c, s in enumerate(schedules)]
    low, _ = evaluate(rep, RATES[0], schedules, arms, pairs, ("00",))
    high, hits = evaluate(rep, RATES[1], schedules, arms, pairs, cells)
    np.testing.assert_array_equal(hits[0, 0], [len(pairs), 0])
    scores = low-high
    split = len(matches[0])
    strata = np.zeros((2, 2))
    if rep >= FIRST:
        for a, b in ((1, 2), (4, 5)):
            close(scores[:, a]-scores[:, b], high[:, b]-high[:, a])
        difference = scores[0]-scores[1]
        d = (difference[[2, 5]]-difference[[1, 4]]).mean(axis=0)
        for i, group in enumerate((d[:split], d[split:])):
            if len(group):
                strata[i] = group.mean(axis=0)
        close(np.average(strata, axis=0, weights=[split, len(pairs)-split]), d.mean(axis=0))
    return counts, (scores.mean(axis=2), hits, gaps.mean(), gaps.max(), split, strata)


def streams(x):
    return np.column_stack((x, x[:, 0]-x[:, 1]))


def replay(records):
    counts, data = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [2946, 18443, 2794])
    if len(data) != SIZE or any(d is None for d in data):
        raise ValueError("incomplete replay")
    scores = np.stack([d[0] for d in data])
    drops = scores[:, :, 0]-scores[:, :, 1:].mean(axis=2)
    rows = [streams(x).mean(axis=0) for m in range(2)
            for x in (*scores[:, m].swapaxes(0, 1), drops[:, m])]
    rows.append(streams(drops[:, 0]-drops[:, 1]).mean(axis=0))
    observed = np.stack(rows).T[[0, 2]]
    expected = [[.0248817, .0204636, .0214007, .0039495, .0305685, .0111118, .0157145,
                 .0171553, -.0132058],
                [.0301585, .0234369, .0286389, .0041206, .0354665, .0151347, .0233086,
                 .0162449, -.0121243]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-7)
    print("#5092 replay R W pairs", *totals)
    print("Linear 00 EE LL drop, nearest 00 EE LL drop, C")
    print("listed", terms.fmt(observed[0]))
    print("net", terms.fmt(observed[1]), flush=True)


def contrasts(cells):
    """Use both orders of the two shifts, splitting the interaction equally."""
    reference, *rest = cells.swapaxes(0, 1)
    tables = []
    for before, after, joint in (rest[:3], rest[3:]):
        p, f, c = reference-before, reference-after, reference-joint
        k = c-p-f
        first, second = p+k/2, f+k/2
        d = p-f
        close(first+second, c)
        close(d, first-second)
        close(d, after-before)
        tables.append({"P": p, "F": f, "C": c, "K": k, "C-F": c-f, "C-P": c-p,
                       "preceding": first, "following": second, "D": d})
    early, late = tables
    return early, late, {k: (early[k]+late[k])/2 for k in early}


def bounds(x, level):
    n = x.shape[-2]
    mean = x.mean(axis=-2)
    half = t.ppf((1+level)/2, n-1)*x.std(axis=-2, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def decision(label, interval, gate=True):
    if not gate:
        return "descriptive only"
    if (interval[[0, 2], 2] < 0).all():
        return "supported" if label == "C" else "preceding"
    if (interval[[0, 2], 1] > 0).all():
        return "contradicted" if label == "C" else "following"
    return "unresolved"


def summarize(label, values, level=.95):
    x = streams(values)
    full = bounds(x, level)
    means = (x.sum(axis=0)-x)/(len(x)-1)
    for i, name in enumerate(("listed", "unrelated", "net")):
        print(label, name, terms.fmt(full[i]), *terms.signs(x[:, i]),
              terms.fmt([means[:, i].min(), means[:, i].max()]))
    return full


def decide(label, values, level, gates):
    full = summarize(label, values, level)
    result = decision(label, full, gates[0])
    x = streams(values)
    omit = bounds(np.stack([np.delete(x, i, axis=0) for i in range(len(x))]), level)
    verdicts = [decision(label, b, gate) for b, gate in zip(omit, gates[1:], strict=True)]
    print(label, "level", level, "decision", result)
    for verdict in sorted(set(verdicts)):
        print(label, "omissions", verdict, verdicts.count(verdict), "of", len(x))
    for i, name in ((0, "listed"), (2, "net")):
        zero = (omit[:, i, 1] <= 0) & (omit[:, i, 2] >= 0)
        print(label, name, "omitted intervals containing zero", zero.sum())
    if result in ("supported", "preceding", "following"):
        print(label, "stable to single omissions", verdicts.count(result) == len(x))
    return [v == "supported" for v in [result, *verdicts]]


def show_strata(counts, split, strata):
    sizes = np.column_stack([split, np.array(counts)[:, 2]-split])
    for i, name in enumerate(("preceding", "following")):
        valid = sizes[:, i] > 0
        print("Nearest", name, "pairs", sizes[:, i].sum(), "records", valid.sum())
        if valid.sum() > 1:
            summarize("D nearest "+name, strata[valid, i])
    complete = (sizes > 0).all(axis=1)
    print("Both sides represented in", complete.sum(), "records")
    if complete.sum() > 1:
        summarize("D equal sides", strata[complete].mean(axis=1))


def output(records):
    counts, data = zip(*records, strict=True)
    if len(counts) != SIZE:
        raise ValueError("incomplete batch")
    r, w, n = np.sum(counts, axis=0)
    print("Runs", FIRST, "through", FIRST+SIZE-1)
    print("R W pairs unmatched R W", r, w, n, r-n, w-n)
    print("Pairs per record min max", np.min(counts, axis=0)[2], np.max(counts, axis=0)[2])
    missing = [FIRST+i for i, d in enumerate(data) if d is None]
    if missing:
        print("Inconclusive, no matches on runs", *missing)
        return
    scores, hits, errors, maxima, split, strata = map(np.stack, zip(*data, strict=True))
    print("Mean and max absolute gap mismatch ms", terms.fmt([1000*errors.mean(), 1000*maxima.max()]))
    for name, row in zip(CELLS, hits[:, 0].sum(axis=0), strict=True):
        print("Contacts", name, "R W", *row)

    show_strata(counts, split, strata)
    linear, nearest = scores[:, 0], scores[:, 1]
    tables = [contrasts(x) for x in (linear, nearest, linear-nearest)]
    for left, right, diff in zip(*tables, strict=True):
        for key in diff:
            close(diff[key], left[key]-right[key])
    early, late, average = tables[-1]
    print("Run R W pairs, net D(E) D(L), then direction averages C D P F K each listed unrelated net")
    rows = np.column_stack([streams(early["D"])[:, 2], streams(late["D"])[:, 2],
                            *(streams(average[key]) for key in ("C", "D", "P", "F", "K"))])
    for i, count in enumerate(counts):
        print(FIRST+i, *count, terms.fmt(rows[i]))
    print("Mean lower upper, signs + 0 -, leave-one-out mean range. Descriptive intervals 95%")
    for name, cells, table in zip(("linear", "nearest", "linear-nearest"),
                                  (linear, nearest, linear-nearest), tables, strict=True):
        for label, x in zip(CELLS, cells.swapaxes(0, 1), strict=True):
            summarize(name+" "+label, x)
        for side, values in zip(("E", "L", "mean"), table, strict=True):
            for key, x in values.items():
                if side == "mean" and name == "linear-nearest" and key in ("C", "D"):
                    continue
                summarize(" ".join((name, side, key)), x)
    gates = decide("C", average["C"], .975, [True]*(SIZE+1))
    decide("D", average["D"], .95, gates)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(pool.map(record, range(REPLAY, FIRST)))
        output(pool.map(record, range(FIRST, FIRST+SIZE)))
