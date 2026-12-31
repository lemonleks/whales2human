"""Cross contact at one mark with nearest-read coverage at its matched partner."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 1088, 1216, 128
CENTERS = np.array([6, 18, 30, 42])
CELLS = ("NN", "NF", "FN", "FF")  # R contact, W read
STREAMS = ("listed", "unrelated", "net")
TESTS = ("R at W=N", "R at W=F", "W at R=N", "W at R=F")


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-12, atol=1e-12)


def schedule(rep, stream):
    # Same draws as pulse-grid, with only eight late gaps replaced per block.
    rng = np.random.default_rng([4652, rep, stream])
    row = np.arange(base.EARLY+base.LATE)
    starts = 120*(row+(row >= base.EARLY))+30+rng.random(len(row))
    gaps = rng.uniform(.3, .8, (len(row), 48))
    columns = np.column_stack((CENTERS-1, CENTERS)).ravel()
    short = np.random.default_rng([5098, rep, stream])
    gaps[base.EARLY:, columns] = short.uniform(.300, .320, (base.LATE, len(columns)))
    marks = np.column_stack([starts, starts[:, None]+gaps.cumsum(axis=1)])
    return marks[:base.EARLY, :48], marks[base.EARLY:]


def reach(center, neighbor):
    """At least one of two taps in the eight raw or seven nearest-D2 samples."""
    k = np.floor(neighbor)
    q = rates.readout.nearest(center)
    return np.stack([abs(k-np.floor(center)) <= 4, (q-4 <= k) & (k <= q+3)])


def triplets(times):
    """Label complete blocks, but match only eligible centers from the outset."""
    r, w = partition(times)[:2]
    chosen = np.zeros_like(r)
    chosen[:, CENTERS] = True
    gap = np.diff(times, axis=1)
    before = np.pad(gap, ((0, 0), (1, 0)))
    after = np.pad(gap, ((0, 0), (0, 1)))
    if not (r | w)[chosen].all():
        raise ValueError("missing 10 Hz contact")
    grid = RATES[1]*times
    for side, delta in ((-1, before), (1, after)):
        if not ((delta[chosen] >= .300) & (delta[chosen] < .320)).all():
            raise ValueError("invalid triplet gap")
        raw, _ = reach(grid[:, CENTERS], grid[:, CENTERS+side])
        if not raw.all():
            raise ValueError("neighbor outside original window")

    eligible = chosen & (before != after)
    nearest = np.minimum(before, after)
    pairs = np.concatenate([match(nearest, r & eligible & side, w & eligible & side)
                            for side in (before < after, after < before)])
    counts = [(r & eligible).sum(), (w & eligible).sum(), (chosen & ~eligible).sum()]
    if np.unique(pairs).size != pairs.size or np.any(abs(np.diff(nearest.ravel()[pairs])) > LIMIT):
        raise ValueError("invalid matched marks")
    ids = pairs.ravel()
    near = np.where(before.ravel()[ids] < after.ravel()[ids], -1, 1)
    np.testing.assert_array_equal(near[::2], near[1::2])
    return np.array(counts), pairs, near


def labels(times, ids, near):
    """Pair strata use only the original listed positions."""
    t = times.ravel()
    adjacent = np.column_stack((ids+near, ids-near))
    focal = RATES[1]*t[ids, None]
    raw, nearest = reach(focal, RATES[1]*t[adjacent])
    contact = abs(np.floor(focal)-np.floor(RATES[1]*t[adjacent])) == 3
    if not raw.all():
        raise ValueError("missing original tap")
    np.testing.assert_array_equal(contact.sum(axis=1), np.tile([1, 0], len(ids)//2))
    np.testing.assert_array_equal(nearest.sum(axis=1), np.tile([2, 1], len(ids)//2))
    r, w = contact[::2, 0], nearest[1::2, 0]
    return 2*(~r).astype(int) + (~w)


def shifted_windows(positions, ids, ix, near, listed):
    """Replace only the chosen ordinal, even in the independently timed train."""
    fixed, early, late = positions
    row, mark = np.unravel_index(ids, fixed.shape)
    np.testing.assert_allclose(early % 1, late % 1, rtol=0, atol=1e-10)
    for index in (np.floor, rates.readout.nearest):
        np.testing.assert_array_equal(index(early)+1, index(late))

    def taps(grid, side):
        start = np.floor(grid[row, mark+side])[:, None]
        return (ix == start) | (ix == start+1)

    def whole(grid, side):
        start = np.floor(grid[row, mark])[:, None]
        return np.where(side[:, None] < 0, ix < start, ix > start+1)

    masks = []
    for shifted in (early, late):
        for side in (near, -near):
            mixed = fixed[row].copy()
            mixed[np.arange(len(ids)), mark+side] = shifted[row, mark+side]
            for index in (np.floor, rates.readout.nearest):
                if np.any(np.diff(index(mixed), axis=1) < 3):
                    raise ValueError("invalid mixed placement")
            masks.append((taps(fixed, side), taps(shifted, side),
                          whole(fixed, side), whole(shifted, side)))

    def assemble(windows):
        original, e, l = windows
        result = []
        for x, (old, new, left, right) in zip((e, e, l, l), masks, strict=True):
            y = original * ~old + x * new
            if listed:
                np.testing.assert_array_equal(y, original * ~left + x * right)
            result.append(y)
        return np.stack(result)

    return assemble


def components(h):
    """Input axes are method, movement (NE FE NL FL), alternating R and W marks."""
    ne, fe, nl, fl = h[0]-h[1]
    u = ((ne-fe)+(nl-fl))/2
    parts = np.column_stack((u[::2], -u[1::2]))
    paired = h[..., ::2]-h[..., 1::2]
    near_minus_far = (paired[:, ::2]-paired[:, 1::2]).mean(axis=1)
    close(parts.sum(axis=1), near_minus_far[0]-near_minus_far[1])
    return parts


def project(rep, schedules, pairs, near):
    rate = RATES[1]
    noise = next(rates.readout.records(rep, rate))
    early, late = schedules[0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(rate*background, len(noise))
    ids = pairs.ravel()
    ix, u = rates.spans(rate*late.ravel()[ids], len(noise))
    lengths = rates.noise_norm(noise[ix], u)
    parts = []
    for stream, (starts, marks) in enumerate(schedules):
        masks = rates.masks((starts, marks), 10, rep, stream)
        shifted = (marks, marks-.040, marks+.040)
        assemble = shifted_windows([rate*x for x in shifted], ids, ix, near, stream == 0)

        def placement(mask):
            signal = rates.plant((starts, marks), rate, mask, len(noise))
            raw = noise[train].copy()
            raw[..., 0] += signal[train]
            vectors = rates.readout.unit(rates.reads(raw, frac)).mean(axis=-2)
            weights = np.array([[base.template(v) for v in op] for op in vectors])
            windows = [signal[ix]]
            for x in shifted[1:]:
                windows.append(rates.plant((starts, x), rate, mask, len(noise))[ix])
            raw = np.broadcast_to(noise[ix], (4, *noise[ix].shape)).copy()
            raw[..., 0] += assemble(windows)
            reads = rates.reads(raw, u)
            # The same focal-only read cancels in every near-minus-far difference.
            return weights, reads / lengths[:, :, None] - rates.readout.unit(reads)

        original, free = placement(masks[0])
        draws = []
        for mask in masks[1:]:
            moved, other = placement(mask)
            weights = (original+moved).mean(axis=1)/2
            z = np.einsum("omcpk,ok->omcp", free-other, weights)
            draws.append(z[0]-z[1])
        h = np.mean(draws, axis=0)
        if not np.isfinite(h).all():
            raise ValueError("nonfinite score")
        parts.append(components(h))
    return np.stack(parts, axis=-1)


def record(rep):
    schedules = [schedule(rep, c) for c in (0, 1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    parts = project(rep, schedules, pairs, near) if len(pairs) else np.empty((0, 2, 2))
    return counts, pairs, cells, parts


def streams(x):
    return np.concatenate((x, x[..., :1]-x[..., 1:]), axis=-1)


def aggregate(records):
    """Keep sums so marginal means can use the original pair counts."""
    counts, sizes, totals = [], [], []
    for count, pairs, cells, parts in records:
        groups = np.arange(4)[:, None] == cells
        np.testing.assert_array_equal(groups.sum(axis=0), np.ones(len(pairs)))
        counts.append(count)
        sizes.append(groups.sum(axis=1))
        totals.append(np.einsum("cp,prs->crs", groups, parts))
    if len(counts) != SIZE:
        raise ValueError("incomplete batch")
    return np.stack(counts), np.stack(sizes), streams(np.stack(totals))


def replay(records):
    counts, sizes, totals = aggregate(records)
    np.testing.assert_array_equal(counts.sum(axis=0), [6135, 18441, 0])
    groups = np.array([[1, 1, 0, 0], [0, 0, 1, 1], [1, 0, 1, 0],
                       [0, 1, 0, 1], [1, 1, 1, 1]])
    n = sizes @ groups.T
    np.testing.assert_array_equal(n.sum(axis=0), [3883, 1997, 3254, 2626, 5880])
    if not n.all():
        raise ValueError("empty replay group")
    means = (groups @ totals.sum(axis=2) / n[..., None]).mean(axis=0)
    expected = [[-.0061431, .0081771, -.0054377, .0039935, -.0015150],
                [-.0085150, .0057937, -.0071178, .0017056, -.0037618]]
    np.testing.assert_allclose(means[:, [0, 2]].T, expected, rtol=0, atol=1e-7)
    print("#5101 replay R near, R far, W near, W far, all", *n.sum(axis=0))
    print("listed", terms.fmt(means[:, 0]))
    print("net", terms.fmt(means[:, 2]), flush=True)


def conditional(x):
    nn, nf, fn, ff = x.transpose(1, 0, 2)
    return np.stack((nn-fn, nf-ff, nn-nf, fn-ff), axis=1)


def bounds(x, family=1):
    n = len(x)
    mean = x.mean(axis=0)
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack((mean, mean-half, mean+half), axis=-1)


def decisions(x):
    if len(x) < 2:
        return ("unresolved", "unresolved")
    intervals = bounds(x[:, :, [0, 2]], family=8)
    out = []
    for factor in np.split(intervals, 2):
        if np.all(factor[..., 2] < 0):
            out.append("supported")
        elif np.any(factor[..., 1] > 0):
            out.append("contradicted")
        else:
            out.append("unresolved")
    return tuple(out)


def describe(label, x):
    for name, result in zip(STREAMS, bounds(x), strict=True):
        print(label, name, terms.fmt(result))


def primary(x):
    intervals = bounds(x[:, :, [0, 2]], family=8)
    omitted = [np.delete(x, i, axis=0) for i in range(len(x))]
    means = np.stack([v.mean(axis=0) for v in omitted])
    print("Conditional differences, family 95%, mean lower upper, signs + 0 -, omitted mean range")
    for i, name in enumerate(TESTS):
        for j, k in enumerate((0, 2)):
            m = means[:, i, k]
            print(name, STREAMS[k], terms.fmt(intervals[i, j]), *terms.signs(x[:, i, k]),
                  terms.fmt([m.min(), m.max()]))
    omissions = list(map(decisions, omitted))
    for i, verdict in enumerate(decisions(x)):
        results = [v[i] for v in omissions]
        print("RW"[i], verdict, "stable", results.count(verdict) == len(x))
        for name in sorted(set(results)):
            print("RW"[i], "omissions", name, results.count(name))
    print("Conditional unrelated differences, descriptive 95%")
    for name, result in zip(TESTS, bounds(x[:, :, 1]), strict=True):
        print(name, terms.fmt(result))


def output(records):
    counts, sizes, totals = aggregate(records)
    r, w, ties = counts.sum(axis=0)
    n = sizes.sum()
    print("Runs", FIRST, "through", FIRST+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, n, r-n, w-n)
    complete = sizes.min(axis=1) > 0
    print("NN NF FN FF pairs, all", *sizes.sum(axis=0), "complete", *sizes[complete].sum(axis=0))
    print("Complete records", complete.sum(), "pairs", sizes[complete].sum())
    print("Incomplete runs", *(FIRST+np.flatnonzero(~complete)))
    print("Run R W ties, then NN NF FN FF each count and D listed unrelated net")
    for i, count in enumerate(counts):
        row = []
        for k, total in zip(sizes[i], totals[i], strict=True):
            row.extend([k, terms.fmt(total.sum(axis=0)/k) if k else "NA NA NA"])
        print(FIRST+i, *count, *row)

    if complete.sum() < 2:
        print("Insufficient complete records, R and W unresolved")
        return
    sizes, totals = sizes[complete], totals[complete]
    parts = totals/sizes[:, :, None, None]
    d = parts.sum(axis=2)
    x = conditional(d)
    primary(x)
    print("Descriptive mean lower upper (95%)")
    for i, name in enumerate(CELLS):
        describe(name, d[:, i])
    describe("Equal cells", d.mean(axis=1))
    describe("Pair weights", totals.sum(axis=(1, 2))/sizes.sum(axis=1)[:, None])
    for i, name in enumerate("RW"):
        section = slice(2*i, 2*i+2)
        effect = x[:, section].mean(axis=1)
        from_r = conditional(parts[:, :, 0])[:, section].mean(axis=1)
        from_w = conditional(parts[:, :, 1])[:, section].mean(axis=1)
        close(from_r+from_w, effect)
        describe(name+" average", effect)
        describe(name+" from R", from_r)
        describe(name+" from W", from_w)
    close(x[:, 0]-x[:, 1], x[:, 2]-x[:, 3])
    describe("Interaction", x[:, 0]-x[:, 1])


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(pool.map(record, range(REPLAY, FIRST)))
        output(pool.map(record, range(FIRST, FIRST+SIZE)))
