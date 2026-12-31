"""Switch which adjacent pulse touches the center with the same inter-pulse gaps."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 1344, 1472, 128
CONTROLS = 8
RATE = RATES[1]
CENTERS = np.array([6, 18, 30, 42])
PHASES = ("NN", "NF", "FN", "FF")  # R rendering, R read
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


def layout(times, pairs, side, switch):
    """Rows correspond to whole local blocks, including a separate unchanged W."""
    t = times.ravel()
    r, w = pairs.T
    if not switch:
        ids = np.stack((r, w))
        return ids, np.zeros(ids.shape), RATE*t[ids], None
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


def project(rep, schedules, side, ids, shift, read):
    noise = next(rates.readout.records(rep, RATE))
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, len(noise))
    ix, u = rates.spans(read.ravel(), len(noise))
    late_noise = noise[ix]
    lengths = rates.noise_norm(late_noise, u)
    scores = []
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
            if len(ids) == 5:
                nearest = reads[:, 1].reshape(2, 4, *ids.shape, 15)
                np.testing.assert_array_equal(nearest[:, :, :4:2], nearest[:, :, 1:4:2])
            # Focal-only terms cancel between the two probes in each phase.
            return weights, reads / lengths[:, :, None] - rates.readout.unit(reads)

        original, free = placement(masks[0])
        draws = []
        for mask in masks[1:]:
            moved, other = placement(mask)
            weights = (original+moved).mean(axis=1)/2
            z = np.einsum("omcpk,ok->omcp", free-other, weights)
            draws.append(z[0]-z[1])
        h = np.mean(draws, axis=0)
        ne, fe, nl, fl = h[0]-h[1]
        scores.append(((ne-fe+nl-fl)/2).reshape(ids.shape))
    by_mark = np.stack(scores, axis=-1)
    if not np.isfinite(by_mark).all():
        raise ValueError("nonfinite projection")
    diff = by_mark[:-1]-by_mark[-1]
    if len(diff) == 4:
        close(diff[3]-diff[0], by_mark[3]-by_mark[0])
    return diff


def record(rep):
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    side = near[::2]
    if not len(pairs):
        return counts, pairs, cells, side, None, None
    ids, shift, read, d = layout(late, pairs, side, rep >= FIRST)
    scores = project(rep, schedules, side, ids, shift, read)
    return counts, pairs, cells, side, d, scores


def streams(x):
    listed = x[..., 0]
    control = x[..., 1:].mean(axis=-1)
    return np.stack([listed, control, listed-control], axis=-1)


def replay(records):
    counts = np.sum([r[0] for r in records], axis=0)
    np.testing.assert_array_equal(counts, [6113, 18463, 0])
    n = np.stack([np.bincount(r[2], minlength=4) for r in records])
    np.testing.assert_array_equal(n.sum(axis=0), [2239, 1663, 1065, 881])
    if len(records) != SIZE or n.sum() != 5848 or not n.all():
        raise ValueError("incomplete replay")
    values = []
    for _, _, cell, _, _, x in records:
        values.append([x[0, cell == j].mean(axis=0) for j in range(4)])
    a, b, c, d = np.mean(values, axis=0)
    interaction = a-b-c+d
    # C8 alone would miss a permutation of the eight original controls.
    draws = [.0108374, .0061898, .0020015, -.0018230, .0008740, -.0060799, -.0032334, .0029060]
    np.testing.assert_allclose(interaction[1:], draws, rtol=0, atol=1e-7)
    actual = streams(np.stack([a, b, c, d, interaction])).T
    expected = [[-.0133054, -.0000472, .0036604, .0182448, .0013262],
                [-.0007805, -.0000179, -.0013209, .0009007, .0014590],
                [-.0125249, -.0000293, .0049813, .0173441, -.0001328]]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
    print("#5105 replay 5848 pairs, original NN NF FN FF interaction")
    for name, row in zip(STREAMS, actual, strict=True):
        print(name, terms.fmt(row), flush=True)


def changes(x):
    """Rendering first, reading second. Both contrasts use the same four phases."""
    nn, nf, fn, ff = x
    render = ((fn-nn)+(ff-nf))/2
    read = ((nf-nn)+(ff-fn))/2
    close(render+read, ff-nn)
    return np.stack([ff-nn, render, read])


def bounds(x, family=1):
    n = len(x)
    mean = x.mean(axis=0)
    if n == 1:
        return mean[..., None]
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def verdict(x, missing=0):
    if missing or len(x) < 2:
        return "unresolved"
    ci = bounds(x[:, [0, 2]], family=2)
    if np.all(ci[:, 1] > 0):
        return "supported"
    if np.any(ci[:, 2] < 0):
        return "contradicted"
    return "unresolved"


def decisions(x, missing):
    """Exclude each full record, including empty records, once."""
    print("Primary family 95%, mean lower upper")
    for name, ci in zip(("L", "Net8"), bounds(x[:, [0, 2]], 2), strict=True):
        print("Switch", name, terms.fmt(ci))
    full = verdict(x, missing)
    omitted = [verdict(np.delete(x, i, axis=0), missing) for i in range(len(x))]
    if missing:
        omitted.extend([verdict(x, missing-1)]*missing)
    print("Decision", full, "stable", omitted.count(full) == len(omitted))
    for key in sorted(set(omitted)):
        print("Omissions", key, omitted.count(key))
    if len(x) > 1:
        means = (x.sum(axis=0)-x)/(len(x)-1)
        if missing:
            means = np.vstack([means, x.mean(axis=0)])
        for name, col in zip(STREAMS, means.T, strict=True):
            print("Omitted means", name, terms.fmt([col.min(), col.max()]))


def describe(label, x):
    if not len(x):
        return
    for name, ci, col in zip(STREAMS, bounds(x), x.T, strict=True):
        print(label, name, terms.fmt(ci), *terms.signs(col))


def output(records):
    if len(records) != SIZE:
        raise ValueError("incomplete batch")
    r, w, ties = np.sum([row[0] for row in records], axis=0)
    n = sum(len(row[1]) for row in records)
    print("Fresh runs", FIRST, "through", FIRST+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, n, r-n, w-n)
    print("Run R W ties pairs, T listed control net, net rendering and read,",
          "net D by phase NN NF FN FF")
    subgroups = ("near-before", "near-after", "original R=N", "original R=F", "W=N", "W=F")
    by_group = [[] for _ in subgroups]
    totals = np.zeros(len(subgroups), dtype=int)
    phases_by_record, effects, separations = [], [], []
    for rep, (count, pairs, cells, side, d, scores) in enumerate(records, FIRST):
        if not len(pairs):
            print(rep, *count, 0, "NA")
            continue
        phase = streams(scores).mean(axis=1)
        per_pair = streams(changes(scores))
        effect = per_pair.mean(axis=1)
        close(effect, changes(phase))
        effects.append(effect)
        phases_by_record.append(phase)
        separations.append(2000*d/RATE)
        print(rep, *count, len(pairs), terms.fmt([*effect[0], *effect[1:, 2], *phase[:, 2]]))
        for j, group in enumerate((side < 0, side > 0, cells < 2, cells >= 2,
                                   cells % 2 == 0, cells % 2 == 1)):
            totals[j] += group.sum()
            if group.any():
                by_group[j].append(per_pair[0, group].mean(axis=0))

    print("Nonempty records", len(effects))
    if not effects:
        print("Decision unresolved, no pairs")
        return
    ms = np.concatenate(separations)
    print("Phase separation ms, pair min median max", terms.fmt([ms.min(), np.median(ms), ms.max()]))
    effects = np.stack(effects)
    decisions(effects[:, 0], SIZE-len(effects))
    print("Descriptive 95%, mean lower upper, signs + 0 -")
    by_phase = np.stack(phases_by_record).swapaxes(0, 1)
    before, after = by_phase[[0, 3], :, 2]
    print("Net8 signs N to F, negative to positive", ((before < 0) & (after > 0)).sum(),
          "positive to negative", ((before > 0) & (after < 0)).sum())
    for name, x in zip(PHASES, by_phase, strict=True):
        describe("Phase "+name, x)
    for name, x in zip(("Switch", "Rendering", "Read"), effects.swapaxes(0, 1), strict=True):
        describe(name, x)
    for name, total, rows in zip(subgroups, totals, by_group, strict=True):
        print(name, "pairs", total, "records", len(rows))
        describe(name, np.array(rows))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(list(pool.map(record, range(REPLAY, FIRST))))
        output(list(pool.map(record, range(FIRST, FIRST+SIZE))))
