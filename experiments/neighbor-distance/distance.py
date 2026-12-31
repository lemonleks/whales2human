"""Move one adjacent pulse at a time, keeping all the others and the reads fixed."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, design, rates, terms

REPLAY, FIRST, SIZE = 832, 960, 128
SHIFT = {"0": 0., "E": -.040, "L": .040}
CELLS = ("00", "NE", "FE", "NL", "FL")
GROUPS = ("both-reachable", "not-both-reachable", "both-original",
          "closer-before", "closer-after", "rank-stable")


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-12, atol=1e-12)


def select(times, pairs):
    """Filter whole pairs after matching. Rank neighbors in the listed train only."""
    columns = pairs % times.shape[1]
    edge = ((columns == 0) | (columns == times.shape[1]-1)).any(axis=1)
    interior = pairs[~edge]
    t = times.ravel()
    before, after = t[interior]-t[interior-1], t[interior+1]-t[interior]
    tied = (before == after).any(axis=1)
    direction = np.where(before < after, -1, 1)[~tied]
    np.testing.assert_array_equal(direction[:, 0], direction[:, 1])
    stable = (abs(before-after) > .040).all(axis=1)[~tied]
    return interior[~tied], direction.ravel(), stable, edge.sum(), tied.sum()


def coverage(times, ids, near, stable):
    """A pulse at floor i-4 can still put its second tap at the left edge i-3."""
    t = times.ravel()
    focal = np.floor(RATES[1]*t[ids])[:, None]
    adjacent = t[np.column_stack((ids+near, ids-near))]
    reach = [abs(np.floor(RATES[1]*(adjacent+dt))-focal) <= 4 for dt in SHIFT.values()]
    possible = np.any(reach, axis=0)
    both = possible.reshape(-1, 4).all(axis=1)
    original = reach[0].reshape(-1, 4).all(axis=1)
    groups = np.stack([both, ~both, original, near[::2] < 0, near[::2] > 0, stable])
    counts = np.stack([possible.sum(axis=0), reach[0].sum(axis=0)])
    return possible, groups, counts


def taps(ix, position):
    start = np.floor(position)[:, None]
    return (ix == start) | (ix == start+1)


def geometry(positions, ids, ix, near):
    """Masks for removing the original taps and adding the new ones."""
    block, mark = np.unravel_index(ids, positions["0"].shape)
    offset = np.arange(positions["0"].shape[1])-mark[:, None]
    fixed = positions["0"][block]
    focal = positions["0"][block, mark]
    center = taps(ix, focal)
    hits, moves = [], []

    def contacts(mixed):
        for index in (np.floor, rates.readout.nearest):
            if np.any(np.diff(index(mixed), axis=1) < 3):
                raise ValueError("invalid mixed placement")
        touched = abs(np.floor(mixed)-np.floor(focal)[:, None]) == 3
        hits.append(touched.any(axis=1).reshape(-1, 2).sum(axis=0))

    contacts(fixed)
    if "E" in positions:
        early, late = positions["E"], positions["L"]
        np.testing.assert_allclose(early % 1, late % 1, rtol=0, atol=1e-10)
        for index in (np.floor, rates.readout.nearest):
            np.testing.assert_array_equal(index(early)+1, index(late))
        first = -np.ones_like(mark) if near is None else near
        for key in ("E", "L"):
            shifted = positions[key]
            for side in (first, -first):
                # Whole sides only for replay, otherwise one selected ordinal.
                def whole(grid):
                    start = np.floor(grid[block, mark])[:, None]
                    return np.where(side[:, None] < 0, ix < start, ix > start+1)

                full = whole(positions["0"]), whole(shifted)
                if near is None:
                    change = offset * side[:, None] > 0
                    masks = full
                else:
                    change = offset == side[:, None]
                    masks = (taps(ix, positions["0"][block, mark+side]),
                             taps(ix, shifted[block, mark+side]))
                contacts(np.where(change, shifted[block], fixed))
                moves.append((key, masks, full))
    return center, moves, np.stack(hits)


def assemble(windows, center, moves, verify_side):
    original = windows["0"]
    rows = [original]
    for key, (remove, add), (old_side, new_side) in moves:
        shifted = windows[key]
        changed = original * ~remove + shifted * add
        if verify_side:
            np.testing.assert_array_equal(changed, original * ~old_side + shifted * new_side)
        rows.append(changed)
    complete = np.stack(rows)
    return np.stack([complete, np.broadcast_to(original*center, complete.shape)])


def neighbor_terms(raw, clean, frac, lengths):
    # Operator, late method, complete/focal, placement, mark, vector element.
    samples = np.broadcast_to(raw, (*clean.shape, 3)).copy()
    samples[..., 0] += clean
    reads = rates.reads(samples, frac)
    fixed = (reads[:, :, 0]-reads[:, :, 1])/lengths[:, :, None]
    unit = rates.readout.unit(reads)
    ordinary = unit[:, :, 0]-unit[:, :, 1]
    return fixed-ordinary


def evaluate(rep, rate, schedules, arms, pairs, near, possible):
    """Fit only on early data. Compute the late projection only for matched marks."""
    noise = next(rates.readout.records(rep, rate))
    early, late = schedules[0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(rate*background, len(noise))
    ids = pairs.ravel()
    ix, u = rates.spans(rate*late.ravel()[ids], len(noise))
    lengths = rates.noise_norm(noise[ix], u)
    hits, scores = [], []
    for stream, ((starts, marks), masks) in enumerate(zip(schedules, arms, strict=True)):
        shifts = SHIFT if rate == RATES[1] else {"0": 0.}
        shifted = {i: marks+dt for i, dt in shifts.items()}
        positions = {i: rate*x for i, x in shifted.items()}
        center, moves, contacts = geometry(positions, ids, ix, near)
        hits.append(contacts)

        def placement(mask):
            windows = {}
            for i, x in shifted.items():
                signal = rates.plant((starts, x), rate, mask, len(noise))
                if i == "0":
                    raw = noise[train].copy()
                    raw[..., 0] += signal[train]
                    vectors = rates.readout.unit(rates.reads(raw, frac)).mean(axis=-2)
                    weights = np.array([[base.template(v) for v in op] for op in vectors])
                windows[i] = signal[ix]
            clean = assemble(windows, center, moves, stream == 0 and near is not None)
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
        if stream == 0 and possible is not None and moves:
            for k, mask in enumerate(possible.T):
                for cell in (1+k, 3+k):
                    close(h[:, cell, ~mask], h[:, 0, ~mask])
        scores.append(h[..., ::2]-h[..., 1::2])
    return np.stack(scores, axis=-1), np.stack(hits)


def record(rep):
    schedules = [base.schedule(rep, c) for c in (0, 1)]
    late = schedules[0][1]
    matches, counts, nearest, _, _ = design(late)
    pairs = np.concatenate(matches[:2])
    counts = counts[:2].sum(axis=0)
    near = possible = None
    if rep >= FIRST:
        pairs, near, stable, edges, ties = select(late, pairs)
        counts = np.r_[counts, edges, ties, len(pairs)]
        possible, groups, reach = coverage(late, pairs.ravel(), near, stable)
    if not len(pairs):
        return counts, None
    gaps = abs(np.diff(nearest.ravel()[pairs], axis=1)).ravel()
    if np.unique(pairs).size != pairs.size or np.any(gaps > LIMIT):
        raise ValueError("invalid matched marks")
    arms = [rates.masks(s, 10, rep, c) for c, s in enumerate(schedules)]
    low, _ = evaluate(rep, RATES[0], schedules, arms, pairs, near, possible)
    high, hits = evaluate(rep, RATES[1], schedules, arms, pairs, near, possible)
    np.testing.assert_array_equal(hits[0, 0], [len(pairs), 0])
    scores = low-high
    data = scores.mean(axis=2), hits, gaps.mean(), gaps.max()
    if rep >= FIRST:
        for a, b in ((1, 2), (3, 4)):
            close(scores[:, b]-scores[:, a], high[:, a]-high[:, b])
        d = contrasts(scores[0]-scores[1])[-1]["D"]
        totals = groups @ d
        data += reach, groups.sum(axis=1), totals
    return counts, data


def contrasts(x):
    """Cell axis first, for each matched pair or each record."""
    reference, ne, fe, nl, fl = x
    tables = []
    for near, far in ((ne, fe), (nl, fl)):
        n, f = reference-near, reference-far
        close(n-f, far-near)
        tables.append({"N": n, "F": f, "D": n-f})
    early, late = tables
    return early, late, {k: (early[k]+late[k])/2 for k in early}


def streams(x):
    return np.column_stack((x, x[:, 0]-x[:, 1]))


def replay(records):
    counts, data = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [2902, 18312, 2724])
    if len(data) != SIZE or any(d is None for d in data):
        raise ValueError("incomplete replay")
    scores = np.stack([d[0] for d in data])
    cells = scores.reshape(SIZE, 10, 2).swapaxes(0, 1)
    d = contrasts((scores[:, 0]-scores[:, 1]).swapaxes(0, 1))[-1]["D"]
    observed = np.stack([streams(x).mean(axis=0) for x in (*cells, d)]).T[[0, 2]]
    expected = [[.0309983, .0126899, .0439713, .0450093, .0093268, .0343995,
                 .0172277, .0301829, .0318692, .0164213, -.0009542],
                [.0243338, .0041981, .0387745, .0421264, .0106945, .0250875,
                 .0097157, .0246497, .0286874, .0145318, .0011831]]
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-7)
    print("#5094 replay R W pairs", *totals)
    print("Linear 00 E0 0E L0 0L, nearest same order, D preceding minus following")
    print("listed", terms.fmt(observed[0]))
    print("net", terms.fmt(observed[1]), flush=True)


def bounds(x):
    n = x.shape[-2]
    mean = x.mean(axis=-2)
    half = t.ppf(.975, n-1)*x.std(axis=-2, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def decision(interval):
    if (interval[[0, 2], 2] < 0).all():
        return "supported"
    if (interval[[0, 2], 1] > 0).all():
        return "contradicted"
    return "unresolved"


def summarize(label, values):
    x = streams(values)
    if len(x) == 1:
        print(label, "one record listed unrelated net", terms.fmt(x[0]))
        return
    full = bounds(x)
    means = (x.sum(axis=0)-x)/(len(x)-1)
    for i, name in enumerate(("listed", "unrelated", "net")):
        print(label, name, terms.fmt(full[i]), *terms.signs(x[:, i]),
              terms.fmt([means[:, i].min(), means[:, i].max()]))


def decide(values):
    x = streams(values)
    result = decision(bounds(x))
    omit = bounds(np.stack([np.delete(x, i, axis=0) for i in range(len(x))]))
    verdicts = [decision(b) for b in omit]
    print("D decision", result)
    for verdict in sorted(set(verdicts)):
        print("D omissions", verdict, verdicts.count(verdict), "of", len(x))
    for i, name in ((0, "listed"), (2, "net")):
        zero = (omit[:, i, 1] <= 0) & (omit[:, i, 2] >= 0)
        print("D", name, "omitted intervals containing zero", zero.sum())
    if result != "unresolved":
        print("D stable to single omissions", verdicts.count(result) == len(x))


def output(records):
    counts, data = zip(*records, strict=True)
    if len(counts) != SIZE:
        raise ValueError("incomplete batch")
    r, w, n, edges, ties, kept = np.sum(counts, axis=0)
    print("Runs", FIRST, "through", FIRST+SIZE-1)
    print("R W pairs unmatched R W", r, w, n, r-n, w-n)
    print("Excluded edges ties retained", edges, ties, kept)
    print("Retained per record min max", np.min(counts, axis=0)[-1], np.max(counts, axis=0)[-1])
    missing = [FIRST+i for i, d in enumerate(data) if d is None]
    if missing:
        print("Inconclusive, no retained pairs on runs", *missing)
        return
    scores, hits, errors, maxima, reach, sizes, totals = map(np.stack, zip(*data, strict=True))
    print("Mean and max absolute gap mismatch ms", terms.fmt([1000*errors.mean(), 1000*maxima.max()]))
    for name, row in zip(CELLS, hits[:, 0].sum(axis=0), strict=True):
        print("Contacts", name, "R W", *row)
    for label, row in zip(("any", "original"), reach.sum(axis=0), strict=True):
        print("Reach", label, "near far", *row, "of", 2*kept)

    linear, nearest = scores[:, 0], scores[:, 1]
    grids = [x.swapaxes(0, 1) for x in (linear, nearest, linear-nearest)]
    tables = [contrasts(grid) for grid in grids]
    for left, right, diff in zip(*tables, strict=True):
        for key in diff:
            close(diff[key], left[key]-right[key])
    early, late, average = tables[-1]
    print("Run R W pairs edges ties kept, net D(E) D(L), mean N F D each listed unrelated net,",
          "pairs with both neighbors in reach and their net D")
    rows = np.column_stack([streams(early["D"])[:, 2], streams(late["D"])[:, 2],
                            *(streams(average[key]) for key in ("N", "F", "D"))])
    for i, count in enumerate(counts):
        n = sizes[i, 0]
        value = (totals[i, 0, 0]-totals[i, 0, 1])/n if n else None
        print(FIRST+i, *count, terms.fmt(rows[i]), n, f"{value:.7f}" if n else "NA")
    print("Mean lower upper (95%), signs + 0 -, leave-one-out mean range")
    for name, grid, table in zip(("linear", "nearest", "linear-nearest"), grids, tables, strict=True):
        for label, x in zip(CELLS, grid, strict=True):
            summarize(name+" "+label, x)
        for direction, effects in zip(("E", "L", "mean"), table, strict=True):
            for key, x in effects.items():
                summarize(" ".join((name, direction, key)), x)
    decide(average["D"])
    for i, name in enumerate(GROUPS):
        valid = sizes[:, i] > 0
        print(name, "pairs", sizes[:, i].sum(), "records", valid.sum())
        if valid.any():
            summarize("D "+name, totals[valid, i]/sizes[valid, i, None])


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(pool.map(record, range(REPLAY, FIRST)))
        output(pool.map(record, range(FIRST, FIRST+SIZE)))
