"""Hold the cross product fixed while crossing projected and divisor noise."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 1856, 1984, 128
CONTROLS = 8
RATE = RATES[1]
CENTERS = np.array([6, 18, 30, 42])
PARTS = ("ZZ", "JZ", "ZY", "JY", "DZ", "DY", "HZ", "HJ", "I")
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


def linear_vectors(reads, n):
    """Read phase, operator, probe, rendering, pair, then 15 components."""
    return np.moveaxis(read_phases(reads[:, 0].swapaxes(-1, -2), n), -3, -1)


def increments(pulse, noise):
    """F minus N for pulse energy, noise energy and twice the inner product."""
    def delta(x, y):
        return np.einsum("...k,...k->...", x[1], y[1])-np.einsum("...k,...k->...", x[0], y[0])

    a = delta(pulse, pulse)
    q = delta(noise, noise)
    c = 2*delta(pulse, noise)
    return np.stack(np.broadcast_arrays(a, q, c))


def divisor(inv):
    sn, sf = 1/inv
    k = sn*sf*(sn+sf)
    if not np.isfinite(k).all() or (k <= 0).any():
        raise ValueError("invalid energy divisor")
    return k


def split(x, z, inv):
    """Return three multipliers of the midpoint vector, before any averaging."""
    p = x-z
    raw = increments(p, z)
    flipped = increments(p, -z)
    close(flipped[:2], raw[:2])
    close(flipped[2], -raw[2])
    close(raw.sum(axis=0), np.einsum("...k,...k->...", x[1]-x[0], x[1]+x[0]))
    factors = raw/divisor(inv)
    midpoint = x.mean(axis=0)
    close(midpoint*factors.sum(axis=0)[..., None], midpoint*(inv[0]-inv[1])[..., None])
    return factors


def noise_check(z, b):
    # Without pulses only Q survives. Its vector offsets the noise divisor.
    a, q, c = split(z, z, b)
    close(a, 0.)
    close(c, 0.)
    v, s, noise = allocate(combinations(z, b[..., None], b[..., None]))
    close(v, 0.)
    close(s, -noise)
    close(q[..., None]*z.mean(axis=0), -noise)


def probes(x):
    ne, fe, nl, fl = x
    return ((ne-fe)+(nl-fl))/2


def auxiliary(seed, rep, shape, ix, u, n):
    """One new raw record, shared by all probes, windows and streams."""
    raw = np.random.default_rng([seed, rep, 25]).standard_normal(shape)
    reads = rates.reads(raw[ix], u)
    return linear_vectors(reads[:, :, None], n)


def project_noise(factor, pulse, original, independent, weights):
    """Only the midpoint under the fixed projection changes. No renormalization."""
    def apply(vector):
        return factor*np.einsum("o...k,ok->o...", vector, weights)

    cp = apply(pulse)
    cz = apply(original)
    cj = apply(independent)
    ci = apply(pulse+independent)
    opposite = apply(pulse-independent)
    close((ci+opposite)/2, cp)
    return np.stack([cp, cz, cj, ci, opposite, apply(pulse+original)])


def comparison(c, projected):
    """Check identities again after taking all signed differences."""
    cp, cz, cj, ci, opposite, restored = projected
    close(restored, c)
    close(cp+cz, c)
    close(cp+cj, ci)
    close((ci+opposite)/2, cp)
    drop = c-ci
    close(drop, cz-cj)
    return np.stack([cp, cz, cj, ci, c, drop])


def change_divisor(pulse, z, jbar, y, weights, original):
    """Use Y only for the two lengths. M always uses the original Z."""
    m = increments(pulse, z)[2]
    kz = divisor(inverse_length(pulse+z))
    ky = divisor(inverse_length(pulse+y))
    pbar = pulse.mean(axis=0)
    zbar = z.mean(axis=0)
    # Putting Z back in both lengths must reproduce the original projections.
    close(project_noise(m/kz, pbar, zbar, jbar, weights), original)
    new = project_noise(m/ky, pbar, zbar, jbar, weights)
    zy, jy = new[5], new[3]

    # With independent lengths only M and the Z projection see the sign flip.
    reversed_m = -m  # checked in split at both read positions
    reverse_z = reversed_m/ky*np.einsum("o...k,ok->o...", pbar-zbar, weights)
    reverse_j = reversed_m/ky*np.einsum("o...k,ok->o...", pbar+jbar, weights)
    close((zy+reverse_z)/2, new[1])
    close((jy+reverse_j)/2, 0.)
    direct = m*(1/kz-1/ky)*np.einsum("o...k,ok->o...", zbar-jbar, weights)
    close((original[5]-original[3])-(zy-jy), direct)
    return np.stack([zy, jy, direct, new[0], new[4]])


def contrasts(zz, jz, zy, jy, direct):
    dz, dy = zz-jz, zy-jy
    hz, hj = zz-zy, jz-jy
    interaction = dz-dy
    close(interaction, hz-hj)
    close(interaction, direct)
    return np.stack([zz, jz, zy, jy, dz, dy, hz, hj, interaction])


def project(rep, schedules, side, ids, shift, read):
    noise = next(rates.readout.records(rep, RATE))
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, len(noise))
    ix, u = rates.spans(read.ravel(), len(noise))
    late_noise = noise[ix]
    noise_read = rates.reads(late_noise, u)
    inv_noise = inverse_length(noise_read)
    n = ids.shape[1]
    b = read_phases(inv_noise[:, 0, None], n)
    z = linear_vectors(noise_read[:, :, None], n)
    noise_check(z, b)
    zbar = z.mean(axis=0)
    jbar = auxiliary(5109, rep, noise.shape, ix, u, n).mean(axis=0)
    y = auxiliary(5111, rep, noise.shape, ix, u, n) if rep >= FIRST else None
    crossed, contributions = [], []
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
            # W, the focal-only term and nearest reads cancel from the change.
            v = read_phases(p[:, 0], n)
            s = read_phases(inv_signal[:, 0], n)
            mixed = combinations(v, s, b)
            midpoint = v.mean(axis=0)
            direct = [(v[1]-v[0])*(b-s).mean(axis=0),
                      -midpoint*(s[1]-s[0]), midpoint*(b[1]-b[0])]
            close(allocate(mixed), np.stack(direct))
            x = linear_vectors(reads, n)
            factors = split(x, z, s)
            energy = factors*midpoint
            mixed = np.concatenate([mixed, energy])
            pulse = x-z
            extra = project_noise(factors[2], pulse.mean(axis=0), zbar, jbar, weights)
            close(extra[-1], energy[2])
            if y is not None:
                swap = change_divisor(pulse, z, jbar, y, weights, extra)
                extra = np.concatenate([extra, swap])
            mixed = np.concatenate([mixed, extra])
            effect = probes((mixed[:, 0]-mixed[:, 1]).swapaxes(0, 1))
            return standard, effect

        kept = placement(masks[0])
        fits, baseline, effects = [], [], []
        for mask in masks[1:]:
            moved = placement(mask)
            weights = (kept[0]+moved[0]).mean(axis=1)/2
            fits.append(weights)
            standard, effect = score(moved, weights)
            baseline.append(standard)
            effects.append(effect)
        # Projection is linear. Apply the average of the fitted templates once.
        standard, effect = score(kept, np.mean(fits, axis=0))
        result = standard-np.mean(baseline, axis=0)
        diff = result[:-1]-result[-1]
        change = effect-np.mean(effects, axis=0)
        x = change[:8]-change[:1]
        close(x[-1], diff[1::2]-diff[::2])
        crossed.append(x)
        contributions.append(change[8:])

    cube = np.stack(crossed, axis=-1)
    contributions = np.stack(contributions, axis=-1)
    if not np.isfinite(cube).all() or not np.isfinite(contributions).all():
        raise ValueError("nonfinite projection")
    a, q, c = contributions[:3]
    s = allocate(cube)[1]
    close(a+q+c, s)
    original = comparison(c, contributions[3:9])
    if y is None:
        return original, None
    zy, jy, direct, cp_y, opposite_y = contributions[9:]
    close((jy+opposite_y)/2, cp_y)
    return original, contrasts(c, original[3], zy, jy, direct)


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
    np.testing.assert_array_equal(np.sum([r[0] for r in records], axis=0), [6088, 18488, 0])
    counts = np.bincount(np.concatenate([r[2] for r in records]), minlength=4)
    np.testing.assert_array_equal(counts, [2197, 1718, 1124, 839])
    if len(records) != SIZE or counts.sum() != 5878 or any(r[3] is None for r in records):
        raise ValueError("incomplete replay")
    actual = np.mean([streams(r[3]).mean(axis=(1, 2)) for r in records], axis=0).T
    expected = [[-.0001868, .0071469, -.0000232, -.0002100, .0069600, .0071700],
                [-.0000078, -.0000109, -.0000166, -.0000244, -.0000188, .0000056],
                [-.0001790, .0071578, -.0000066, -.0001856, .0069788, .0071644]]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
    print("#5111 replay 5878 pairs, CP CZ CJ CI C Rdrop")
    for name, row in zip(STREAMS, actual, strict=True):
        print(name, terms.fmt(row), flush=True)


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
    primary = avg[:, 4:6][:, :, [0, 2]]
    secondary = avg[:, 6:, :][:, :, [0, 2]]
    for x, family, names in ((primary, 4, PARTS[4:6]), (secondary, 6, PARTS[6:])):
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
        for name, row in zip(PARTS[4:6], means.swapaxes(0, 1), strict=True):
            for stream, col in zip(("L", "Net8"), row.T, strict=True):
                print("Omitted means", name, stream, terms.fmt([col.min(), col.max()]))


def describe(label, cells):
    print("Rendering", label, "descriptive 95%, mean lower upper, signs + 0 -")
    for name, x in zip(PARTS, cells, strict=True):
        for stream, ci, col in zip(STREAMS, bounds(x), x.T, strict=True):
            print(name, stream, terms.fmt(ci), *terms.signs(col))


def output(records):
    if len(records) != SIZE:
        raise ValueError("incomplete batch")
    r, w, ties = np.sum([row[0] for row in records], axis=0)
    n = sum(len(row[1]) for row in records)
    print("Fresh runs", FIRST, "through", FIRST+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, n, r-n, w-n)
    print("Original strata NN NF FN FF", *np.bincount(np.concatenate([r[2] for r in records]),
                                                       minlength=4))
    print("Run R W ties pairs, ZZ JZ ZY JY DZ DY HZ HJ I each L C8 Net8")
    rows = []
    for rep, (count, pairs, _, _, x) in enumerate(records, FIRST):
        if not len(pairs):
            print(rep, *count, 0, "NA")
            continue
        row = streams(x).mean(axis=2)
        rows.append(row)
        avg = row.mean(axis=1)
        print(rep, *count, len(pairs), terms.fmt(avg.ravel()))
    print("Nonempty records", len(rows))
    if not rows:
        print("Decision unresolved, no pairs")
        return
    cells = np.stack(rows, axis=1)  # contribution, record, rendering, stream
    avg = cells.mean(axis=2)
    decisions(avg.swapaxes(0, 1), SIZE-len(rows))
    describe("N", cells[:, :, 0])
    describe("F", cells[:, :, 1])
    describe("average", avg)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(list(pool.map(record, range(REPLAY, FIRST))))
        output(list(pool.map(record, range(FIRST, FIRST+SIZE))))
