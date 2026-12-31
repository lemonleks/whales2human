"""One control rhythm versus eight on identical pairs.

The single-train score follows #5103. Keep it runnable against the same
upstream matcher and renderer even when that branch is unavailable.
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 1216, 1344, 128
CONTROLS = 8
CENTERS = np.array([6, 18, 30, 42])
CELLS = ("NN", "NF", "FN", "FF")  # R contact, W read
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
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    parts = project(rep, schedules, pairs, near) if len(pairs) else np.empty((0, 2, CONTROLS+1))
    return counts, pairs, cells, parts


def aggregate(records):
    """D by record, matched cell and stream. Never fill an empty cell with zero."""
    counts, sizes, scores = [], [], []
    for count, pairs, cells, parts in records:
        groups = np.arange(4)[:, None] == cells
        np.testing.assert_array_equal(groups.sum(axis=0), np.ones(len(pairs)))
        n = groups.sum(axis=1)
        total = groups @ parts.sum(axis=1)
        means = np.full_like(total, np.nan)
        np.divide(total, n[:, None], out=means, where=n[:, None] > 0)
        if not np.isfinite(means[n > 0]).all():
            raise ValueError("nonfinite cell")
        counts.append(count)
        sizes.append(n)
        scores.append(means)
    if len(counts) != SIZE:
        raise ValueError("incomplete batch")
    return np.stack(counts), np.stack(sizes), np.stack(scores)


def summaries(d):
    """Keep the first draw inside the eight but outside the seven new controls."""
    listed, first = d[..., 0], d[..., 1]
    seven = d[..., 2:].mean(axis=-1)
    eight = d[..., 1:].mean(axis=-1)
    close(eight, (first+7*seven)/8)
    return dict(L=listed, C1=first, C7=seven, C8=eight,
                Net1=listed-first, Net8=listed-eight)


def interaction(x):
    return x[:, 0]-x[:, 1]-x[:, 2]+x[:, 3]


def replay(batch):
    counts, sizes, d = batch
    np.testing.assert_array_equal(counts.sum(axis=0), [6148, 18428, 0])
    np.testing.assert_array_equal(sizes.sum(axis=0), [2267, 1697, 1082, 842])
    if sizes.sum() != 5888 or not sizes.all():
        raise ValueError("incomplete replay")
    values = summaries(d)
    actual = []
    for name in ("L", "C1", "Net1"):
        x = values[name]
        actual.append(np.r_[x.mean(axis=0), interaction(x).mean()])
    expected = [[-.0138966, -.0034650, .0028066, .0193859, .0061477],
                [-.0047191, .0048762, .0040901, -.0094531, -.0231385],
                [-.0091775, -.0083411, -.0012835, .0288390, .0292861]]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
    print("#5103 replay 5888 pairs, NN NF FN FF interaction")
    for name, x in zip(("L", "C1", "Net1"), actual, strict=True):
        print(name, terms.fmt(x), flush=True)


def conditional(x):
    nn, nf, fn, ff = x.T
    return np.stack((nn-fn, nf-ff, nn-nf, fn-ff), axis=1)


def bounds(x, family=1):
    n = len(x)
    mean = x.mean(axis=0)
    if n == 1:
        return np.expand_dims(mean, -1)
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack((mean, mean-half, mean+half), axis=-1)


def verdict(intervals):
    """Orient every target toward negative before checking the joint signs."""
    if intervals.shape[-1] < 3:
        return "unresolved"
    if np.all(intervals[..., 2] < 0):
        return "supported"
    if np.any(intervals[..., 1] > 0):
        return "contradicted"
    return "unresolved"


def decisions(primary, secondary):
    joint = bounds(primary * [1, -1], family=2)
    r, w = np.split(bounds(secondary, family=8), 2)
    return verdict(joint), verdict(r), verdict(w)


def test(values):
    primary = np.column_stack([interaction(values[key]) for key in ("C8", "Net8")])
    print("Primary, family 95%, mean lower upper")
    for name, ci in zip(("I(C8)", "I(Net8)"), bounds(primary, 2), strict=True):
        print(name, terms.fmt(ci))

    secondary = np.stack([conditional(values[key]) for key in ("L", "Net8")], axis=2)
    print("Secondary, family 95%, mean lower upper")
    for name, (listed, net) in zip(TESTS, bounds(secondary, 8), strict=True):
        print(name, "L", terms.fmt(listed), "Net8", terms.fmt(net))
    print("Net1 for context, descriptive 95%")
    for name, ci in zip(TESTS, bounds(conditional(values["Net1"])), strict=True):
        print(name, terms.fmt(ci))

    full = decisions(primary, secondary)
    omissions = []
    if len(primary) >= 2:
        for i in range(len(primary)):
            omissions.append(decisions(np.delete(primary, i, axis=0),
                                       np.delete(secondary, i, axis=0)))
    for k, name in enumerate(("Primary", "R", "W")):
        results = [row[k] for row in omissions]
        print(name, full[k], "stable", bool(results) and results.count(full[k]) == len(results))
        for item in sorted(set(results)):
            print(name, "omissions", item, results.count(item))


def output(batch, start):
    counts, sizes, d = batch
    r, w, ties = counts.sum(axis=0)
    n = sizes.sum()
    complete = sizes.min(axis=1) > 0
    print("Runs", start, "through", start+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, n, r-n, w-n)
    print("NN NF FN FF pairs, all", *sizes.sum(axis=0), "complete", *sizes[complete].sum(axis=0))
    print("Complete records", complete.sum(), "pairs", sizes[complete].sum())
    print("Incomplete runs", *(start+np.flatnonzero(~complete)))
    print("Run R W ties NN NF FN FF, interactions listed, draws 1-8, mean 2-8, mean 1-8, Net1 Net8,",
          "Net8 differences R at N/F then W at N/F")
    for i, row in enumerate(d):
        if not complete[i]:
            print(start+i, *counts[i], *sizes[i], "NA")
            continue
        scores = interaction(row[None])[0]
        controls = scores[1:]
        net8 = row[:, 0]-row[:, 1:].mean(axis=1)
        print(start+i, *counts[i], *sizes[i], terms.fmt([*scores, controls[1:].mean(),
              controls.mean(), scores[0]-controls[0], scores[0]-controls.mean(),
              *conditional(net8[None])[0]]))
    if not complete.any():
        print("No complete records, all predictions unresolved")
        return

    d = d[complete]
    values = summaries(d)
    print("Cells, descriptive 95%, mean lower upper")
    for key in ("L", "C1", "C8", "Net1", "Net8"):
        for cell, ci in zip(CELLS, bounds(values[key]), strict=True):
            print(cell, key, terms.fmt(ci))
    print("Interactions and paired differences, descriptive 95%, mean lower upper, signs + 0 -")
    score = {key: interaction(x) for key, x in values.items()}
    draws = interaction(d)[:, 1:]
    close(score["C8"], draws.mean(axis=1))
    close(score["Net8"]-score["Net1"], score["C1"]-score["C8"])
    for i, draw in enumerate(draws.T, 1):
        print("Draw", i, terms.fmt(bounds(draw)), *terms.signs(draw))
    score["C1-C7"] = score["C1"]-score["C7"]
    score["Net8-Net1"] = score["Net8"]-score["Net1"]
    score["abs(C1)"] = abs(score["C1"])
    score["abs(C8)"] = abs(score["C8"])
    score["abs(C8)-abs(C1)"] = score["abs(C8)"]-score["abs(C1)"]
    for name, x in score.items():
        print(name, terms.fmt(bounds(x)), *terms.signs(x))
    print("Within-record SD of control interaction", terms.fmt(bounds(draws.std(axis=1, ddof=1))))
    if start == FIRST:
        test(values)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        old = aggregate(pool.map(record, range(REPLAY, FIRST)))
        replay(old)
        output(old, REPLAY)
        output(aggregate(pool.map(record, range(FIRST, FIRST+SIZE))), FIRST)
