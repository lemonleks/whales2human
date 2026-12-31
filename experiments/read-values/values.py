"""Cross interpolated values and both divisors at fixed waveforms, following #5106."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 1472, 1600, 128
CONTROLS = 8
RATE = RATES[1]
CENTERS = np.array([6, 18, 30, 42])
CELLS = ("NNN", "NNF", "NFN", "NFF", "FNN", "FNF", "FFN", "FFF")  # V,S,B
STREAMS = ("L", "C8", "Net8")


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


def phases(t, center, side):
    """R targets in N, F order. The noise and nearest sample stay anchored at q."""
    at = t[center]
    gaps = RATE*np.stack((at-t[center-1], t[center+1]-at))
    d = (4-gaps.max(axis=0))/2
    if not ((d > 0) & (d <= .125)).all():
        raise ValueError("no symmetric phase pair")
    q = rates.readout.nearest(RATE*at)
    direction = np.stack((side, -side))
    target = q+direction*d
    offset = target/RATE-at
    local = RATE*(t[center[:, None]+np.arange(-1, 2)]+offset[..., None])
    floor = np.floor(local)
    np.testing.assert_array_equal(floor[..., 0], np.stack((q-4, q-4)))
    np.testing.assert_array_equal(floor[..., 1], q-(direction < 0))
    np.testing.assert_array_equal(floor[..., 2], np.stack((q+3, q+3)))
    np.testing.assert_array_equal(rates.readout.nearest(local[..., 1]), np.stack((q, q)))
    if not reach(target[..., None], local[..., ::2]).all():
        raise ValueError("neighbor missing from a read")
    return target, offset, d


def layout(times, pairs, side):
    """Rows correspond to whole local blocks, including a separate unchanged W."""
    t = times.ravel()
    r, w = pairs.T
    target, offset, d = phases(t, r, side)
    ids = np.stack((r, r, r, r, w))
    # Cross N and F renderings with N and F reads in that order.
    shift = np.vstack((offset[[0, 0, 1, 1]], np.zeros(len(w))))
    read = np.vstack((target[[0, 1, 0, 1]], RATE*t[w]))
    return ids, shift, read, d


def local_pulses(marks, ids, shift, side, ix):
    """Map local taps to source ordinals once, before applying the 17 masks."""
    row, center = np.unravel_index(ids.ravel(), marks.shape)
    original = marks[row]
    times = original+shift.ravel()[:, None]
    np.testing.assert_allclose(np.diff(times), np.diff(original), atol=1e-10, rtol=0)
    near = np.tile(side, len(ids))
    neighbor = center+np.stack((near, -near, near, -near))
    moves = np.array([-.040, -.040, .040, .040])[:, None]
    at = np.broadcast_to(times, (4, *times.shape)).copy()
    index = np.arange(4)[:, None], np.arange(len(row)), neighbor
    at[index] += moves
    at *= RATE
    pulse = at[index]
    np.testing.assert_allclose(pulse[:2] % 1, pulse[2:] % 1, atol=1e-10, rtol=0)
    for rounding in (np.floor, rates.readout.nearest):
        grid = rounding(at)
        if (np.diff(grid) < 3).any():
            raise ValueError("invalid probe spacing")
        k = grid[index]
        np.testing.assert_array_equal(k[:2]+1, k[2:])

    # Spacing prevents collisions. Clip to the eight samples only after the probe.
    first = np.floor(at).astype(int)
    start = first-ix[:, :1]
    arm, window, mark = np.nonzero((start >= -1) & (start < 8))
    pos = start[arm, window, mark]
    u = (at-first)[arm, window, mark]
    ordinal = row[window], mark

    def render(mask):
        a = .5*np.where(mask[ordinal], 1-u, u)
        b = .5*np.where(mask[ordinal], u, 1-u)
        padded = np.zeros((4, len(row), 10))
        padded[arm, window, pos+1] = a
        padded[arm, window, pos+2] = b
        return padded[..., 1:-1]

    return render


def inverse_length(x):
    length = np.linalg.norm(x, axis=-1)
    if not np.isfinite(length).all() or (length <= 0).any():
        raise ValueError("invalid normalization length")
    return 1/length


def read_phases(x, n):
    """Split the R positions by read phase, keeping the two renderings apart."""
    y = x[..., :4*n].reshape(*x.shape[:-1], 2, 2, n)
    return np.moveaxis(y, -2, 0)


def combinations(v, s, b):
    """Use reciprocal signal and noise lengths. The projection is linear in v."""
    return np.stack([x*(noise-signal) for x in v for signal in s for noise in b])


def margins(x):
    """Four possible backgrounds per factor, ordered NN, NF, FN, FF."""
    return np.stack([x[4:]-x[:4],
                     x[[2, 3, 6, 7]]-x[[0, 1, 4, 5]],
                     x[1::2]-x[::2]])


def allocate(x):
    # Of six switching orders, two put the factor first and two put it last.
    a, b, c, d = margins(x).swapaxes(0, 1)
    contributions = (2*a+b+c+2*d)/6
    close(contributions.sum(axis=0), x[7]-x[0])
    close(x[3]-x[2], x[1]-x[0])
    close(x[7]-x[6], x[5]-x[4])
    return contributions


def noise_check(values, inv_noise, n):
    v = read_phases(values[:, 0].swapaxes(-1, -2), n)
    b = read_phases(inv_noise[:, 0, None], n)
    value, signal, noise = allocate(combinations(v, b, b))
    close(value, 0.)
    close(signal, -noise)


def probes(x):
    ne, fe, nl, fl = x
    return ((ne-fe)+(nl-fl))/2


def project(rep, schedules, side, ids, shift, read):
    noise = next(rates.readout.records(rep, RATE))
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, len(noise))
    ix, u = rates.spans(read.ravel(), len(noise))
    late_noise = noise[ix]
    clean_read = rates.reads(late_noise, u)
    inv_noise = inverse_length(clean_read)
    n = ids.shape[1]
    noise_check(clean_read, inv_noise, n)
    b = read_phases(inv_noise[:, 0, None], n)
    ordinary, crossed = [], []
    for stream, schedule_pair in enumerate(schedules):
        masks = rates.masks(schedule_pair, 10, rep, stream)
        render = local_pulses(schedule_pair[1], ids, shift, side, ix)

        def placement(mask):
            signal = rates.plant(schedule_pair, RATE, mask, len(noise))
            raw = noise[train].copy()
            raw[..., 0] += signal[train]
            vectors = rates.readout.unit(rates.reads(raw, frac)).mean(axis=-2)
            weights = np.array([[base.template(v) for v in op] for op in vectors])
            raw = np.broadcast_to(late_noise, (4, *late_noise.shape)).copy()
            raw[..., 0] += render(mask[1])
            reads = rates.reads(raw, u)
            first, second = read_phases(reads[:, 1].swapaxes(-1, -2), n)
            np.testing.assert_array_equal(first, second)
            return weights, reads, inverse_length(reads)

        def score(data, weights):
            _, reads, inv_signal = data
            p = np.einsum("omcpk,ok->omcp", reads, weights)
            full = p*(inv_noise[:, :, None]-inv_signal)
            standard = probes((full[0, 0]-full[0, 1])-(full[1, 0]-full[1, 1])).reshape(ids.shape)
            if rep < FIRST:
                return standard, None
            # Nearest reads, focal-only terms and W cancel from all changes.
            v = read_phases(p[:, 0], n)
            s = read_phases(inv_signal[:, 0], n)
            mixed = combinations(v, s, b)
            # Independent product identity after linear projection.
            midpoint = v.mean(axis=0)
            direct = [(v[1]-v[0])*(b-s).mean(axis=0),
                      -midpoint*(s[1]-s[0]), midpoint*(b[1]-b[0])]
            close(allocate(mixed), np.stack(direct))
            effect = probes((mixed[:, 0]-mixed[:, 1]).swapaxes(0, 1))
            return standard, effect-effect[:1]

        kept = placement(masks[0])
        fits, baseline, effects = [], [], []
        for mask in masks[1:]:
            moved = placement(mask)
            weights = (kept[0]+moved[0]).mean(axis=1)/2
            fits.append(weights)
            standard, effect = score(moved, weights)
            baseline.append(standard)
            if effect is not None:
                effects.append(effect)
        # Kept reads are shared by all draws. Project once on their mean fit.
        standard, effect = score(kept, np.mean(fits, axis=0))
        result = standard-np.mean(baseline, axis=0)
        diff = result[:-1]-result[-1]
        ordinary.append(diff)
        if effects:
            x = effect-np.mean(effects, axis=0)
            close(x[-1], diff[1::2]-diff[::2])
            crossed.append(x)

    scores = np.stack(ordinary, axis=-1)
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite projection")
    if not crossed:
        return scores, None
    x = np.stack(crossed, axis=-1)
    if not np.isfinite(x).all():
        raise ValueError("nonfinite combination")
    allocate(x)
    return scores, x


def record(rep):
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    if not len(pairs):
        return counts, pairs, cells, None, None
    side = near[::2]
    ids, shift, read, _ = layout(late, pairs, side)
    return counts, pairs, cells, *project(rep, schedules, side, ids, shift, read)


def streams(x):
    listed = x[..., 0]
    control = x[..., 1:].mean(axis=-1)
    return np.stack([listed, control, listed-control], axis=-1)


def replay(records):
    np.testing.assert_array_equal(np.sum([r[0] for r in records], axis=0), [6288, 18288, 0])
    counts = np.bincount(np.concatenate([r[2] for r in records]), minlength=4)
    np.testing.assert_array_equal(counts, [2296, 1802, 1089, 836])
    if len(records) != SIZE or counts.sum() != 6023 or any(r[3] is None for r in records):
        raise ValueError("incomplete replay")
    nn, nf, fn, ff = np.mean([streams(r[3]).mean(axis=1) for r in records], axis=0)
    actual = np.stack([nn, nf, fn, ff, ff-nn, ((nf-nn)+(ff-fn))/2], axis=1)
    expected = [[-.0029674, .0059731, -.0020629, .0068404, .0098079, .0089220],
                [.0006552, .0006049, .0006044, .0006259, -.0000292, -.0000144],
                [-.0036226, .0053682, -.0026674, .0062145, .0098371, .0089364]]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
    print("#5106 replay 6023 pairs, NN NF FN FF switch read")
    for name, row in zip(STREAMS, actual, strict=True):
        print(name, terms.fmt(row), flush=True)


PARTS = ("V", "S", "B", "H", "H-V", "T")


def measure(x):
    v, s, b = allocate(x)
    return np.stack([v, s, b, s+b, s+b-v, x[-1]-x[0]])


def bounds(x, family=1):
    n = len(x)
    mean = x.mean(axis=0)
    if n == 1:
        return mean[..., None]
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def verdict(primary, missing=0):
    if missing or len(primary) < 2:
        return "unresolved"
    ci = bounds(primary, 4)
    if np.all(ci[..., 1] > 0):
        return "supported"
    if np.any(ci[..., 2] < 0):
        return "contradicted"
    return "unresolved"


def decisions(avg, missing):
    # Records, outcomes, streams. C8 is descriptive only.
    primary = avg[:, [5, 4]][:, :, [0, 2]]
    secondary = avg[:, :3, :][:, :, [0, 2]]
    for x, family, names in ((primary, 4, ("T", "H-V")), (secondary, 6, PARTS[:3])):
        print("Simultaneous 95%, family", family, "mean lower upper")
        for name, row in zip(names, bounds(x, family), strict=True):
            for stream, ci in zip(("L", "Net8"), row, strict=True):
                sign = "unresolved"
                if len(ci) == 3:
                    if ci[1] > 0:
                        sign = "positive"
                    elif ci[2] < 0:
                        sign = "negative"
                print(name, stream, terms.fmt(ci), sign)

    full = verdict(primary, missing)
    omitted = [verdict(np.delete(primary, i, axis=0), missing) for i in range(len(avg))]
    if missing:
        omitted.extend([verdict(primary, missing-1)]*missing)
    print("Decision", full, "stable", omitted.count(full) == len(omitted))
    for key in sorted(set(omitted)):
        print("Omissions", key, omitted.count(key))
    if len(avg) > 1:
        means = (primary.sum(axis=0)-primary)/(len(avg)-1)
        if missing:
            means = np.concatenate([means, primary.mean(axis=0, keepdims=True)])
        for name, row in zip(("T", "H-V"), means.swapaxes(0, 1), strict=True):
            for stream, col in zip(("L", "Net8"), row.T, strict=True):
                print("Omitted means", name, stream, terms.fmt([col.min(), col.max()]))


def describe(label, cells):
    print("Rendering", label, "descriptive 95%, mean lower upper, signs + 0 -")
    for name, x in zip(CELLS+PARTS, [*cells, *measure(cells)], strict=True):
        for stream, ci, col in zip(STREAMS, bounds(x), x.T, strict=True):
            print(name, stream, terms.fmt(ci), *terms.signs(col))
    print("Range of mean marginal changes over four settings")
    for name, row in zip(PARTS[:3], margins(cells.mean(axis=1)), strict=True):
        for stream, col in zip(STREAMS, row.T, strict=True):
            print(name, stream, terms.fmt([col.min(), col.max()]))


def output(records):
    if len(records) != SIZE:
        raise ValueError("incomplete batch")
    r, w, ties = np.sum([row[0] for row in records], axis=0)
    n = sum(len(row[1]) for row in records)
    print("Fresh runs", FIRST, "through", FIRST+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, n, r-n, w-n)
    print("Original strata NN NF FN FF", *np.bincount(np.concatenate([r[2] for r in records]),
                                                       minlength=4))
    print("Run R W ties pairs, T and H-V each L C8 Net8, then V S B each L C8 Net8")
    rows = []
    for rep, (count, pairs, _, _, x) in enumerate(records, FIRST):
        if not len(pairs):
            print(rep, *count, 0, "NA")
            continue
        row = streams(x).mean(axis=2)
        rows.append(row)
        avg = measure(row.mean(axis=1))
        print(rep, *count, len(pairs), terms.fmt(avg[[5, 4, 0, 1, 2]].ravel()))
    print("Nonempty records", len(rows))
    if not rows:
        print("Decision unresolved, no pairs")
        return
    cells = np.stack(rows, axis=1)  # combination, record, rendering, stream
    avg = cells.mean(axis=2)
    decisions(measure(avg).swapaxes(0, 1), SIZE-len(rows))
    describe("N", cells[:, :, 0])
    describe("F", cells[:, :, 1])
    describe("average", avg)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(list(pool.map(record, range(REPLAY, FIRST))))
        output(list(pool.map(record, range(FIRST, FIRST+SIZE))))
