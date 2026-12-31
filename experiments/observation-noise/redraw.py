"""Repeat the T-2648 observation with the forecasts and training held fixed."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

FIRST, SIZE, REPEATS = 2880, 256, 32
LENGTH = 121500
CONTROLS = 8
DRAWS = 8
# Canonical LF bytes of the two tables committed before drawing new noise.
FROZEN = "3a1afc2dad3da3ca02c497d9d5fab24e7cdc51a0b4c332d61caed6274c99a65d"
PRIOR = "d979462de4c0d6c3444a42ab9ce0c17a00575a082dec05a683da2696cf28ee27"
RATE = RATES[1]
CENTERS = np.array([6, 18, 30, 42])
FIXED = np.array([.0100133616, .0000162102, .0099971513])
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


def read_phases(x, n):
    """Split the R positions by read phase, keeping the two renderings apart."""
    y = x[..., :4*n].reshape(*x.shape[:-1], 2, 2, n)
    return np.moveaxis(y, -2, 0)


def linear_vectors(reads, n):
    """Read phase, operator, probe, rendering, pair, then 15 components."""
    return np.moveaxis(read_phases(reads[:, 0].swapaxes(-1, -2), n), -3, -1)


def divisor(pulse, noise):
    sn, sf = np.linalg.norm(pulse+noise, axis=-1)
    k = sn*sf*(sn+sf)
    if not np.isfinite(k).all() or (k <= 0).any():
        raise ValueError("invalid interaction divisor")
    return k


def operators(at):
    """One axis on the common q-4 through q+4 grid, shape (phase, op, pair, 5, 9)."""
    floors = np.floor(at).astype(int)
    q = rates.readout.nearest(at)
    np.testing.assert_array_equal(q[0], q[1])
    np.testing.assert_array_equal(abs(floors[0]-floors[1]), 1)
    # D2 and raw stencils centered on each of the seven interior samples.
    eye = np.eye(9)
    stencils = np.stack([np.diff(eye, n=2, axis=0), eye[1:-1]])
    rows = floors[..., None]-q[..., None]+1+np.arange(5)
    frac = (at-floors)[None, ..., None, None]
    a = (1-frac)*stencils[:, rows]+frac*stencils[:, rows+1]
    return a.swapaxes(0, 1)


def numerator(pulse, a, weights):
    """Only pulse axis one survives expectation. All three axes enter both divisors."""
    # Project both the pulses and the template back onto the nine raw indices.
    pn, pf = np.einsum("honik,homrni->homrnk", a, pulse[..., ::3])
    wn, wf = np.einsum("honik,oi->honk", a, weights[:, ::3])[:, :, None, None]
    terms_by_index = (wn+wf)*(pf-pn)
    return terms_by_index.sum(axis=-1)


def observed(pulse, z, j, weights, k):
    """The projected midpoint difference times the original mixed product."""
    def mixed(noise):
        mn, mf = np.einsum("...i,...i->...", pulse, noise)
        return 2*(mf-mn)

    def project(x):
        return np.einsum("o...i,oi->o...", x, weights)

    pbar, zbar, jbar = pulse.mean(axis=0), z.mean(axis=0), j.mean(axis=0)
    forward, reverse = mixed(z)/k, mixed(-z)/k
    zy, jy = project(pbar+zbar)*forward, project(pbar+jbar)*forward
    close(zy-jy, project(zbar-jbar)*forward)
    close((zy+project(pbar-zbar)*reverse)/2, project(zbar)*forward)
    close((jy+project(pbar+jbar)*reverse)/2, 0.)
    return zy-jy


def probes(x):
    ne, fe, nl, fl = x
    return ((ne-fe)+(nl-fl))/2


def raw_noise(seed, rows):
    return np.random.default_rng(seed).standard_normal((rows, 3))


def prefix_limit(train, late):
    stop = int(train.max())+1
    if stop > late.min():
        raise ValueError("late noise in training")
    return stop


def late(rep, column, ix, linear):
    """Each raw track serves every read and rhythm of one repeat."""
    def draw(j):
        raw = raw_noise([5126, rep, 25, j, column], LENGTH)
        # Remove the singleton probe axis. The noise is common to all four probes.
        return linear(raw[ix])[:, :, 0]

    return np.stack([draw(j) for j in range(1, REPEATS+1)])


def redraw(pulse, z, midpoint_difference, weights, k):
    """Evaluate all repeats of DY without refitting or changing the divisor."""
    # t repeat, h read, o operator, p probe, r rendering, m pair, i component.
    dots = np.einsum("thormi,hoprmi->thoprm", z, pulse)
    mixed = 2*(dots[:, 1]-dots[:, 0])
    projection = np.einsum("tormi,oi->torm", midpoint_difference, weights)
    dy = projection[:, :, None]*(mixed/k)
    return probes((dy[:, 0]-dy[:, 1]).swapaxes(0, 1))


def project(rep, schedules, side, ids, shift, read, mode):
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, LENGTH)
    ix, u = rates.spans(read.ravel(), LENGTH)
    stop = prefix_limit(train, ix)
    n = ids.shape[1]

    def linear(raw):
        return linear_vectors(rates.reads(raw, u)[:, :, None], n)

    noise = raw_noise([28122026, rep, 25], LENGTH if mode == "verify" else stop)
    early_noise = noise[train]
    y = linear(raw_noise([5111, rep, 25], LENGTH)[ix])
    if mode == "verify":
        seeds = [[5124, rep, 25]]
        seeds.extend([5125, rep, 25, k] for k in range(2, DRAWS+1))
        substitutes = [linear(raw_noise(seed, LENGTH)[ix]) for seed in seeds]
        a = operators(read[:2])
        z = linear(noise[ix])
        j = linear(raw_noise([5109, rep, 25], LENGTH)[ix])
    else:
        z = late(rep, 0, ix, linear)
        j = late(rep, 1, ix, linear)
        difference = z.mean(axis=1)-j.mean(axis=1)

    contributions = []
    for stream, schedule_pair in enumerate(schedules):
        masks = rates.masks(schedule_pair, 10, rep, stream)
        render = local_pulses(schedule_pair[1], ids, shift, side, ix)

        def placement(mask):
            signal = rates.plant(schedule_pair, RATE, mask, LENGTH)
            raw = early_noise.copy()
            raw[..., 0] += signal[train]
            vectors = rates.readout.unit(rates.reads(raw, frac)).mean(axis=-2)
            weights = np.array([[base.template(v) for v in op] for op in vectors])
            taps = render(mask[1])
            clean = np.zeros((*taps.shape, 3))
            clean[..., 0] = taps
            return weights, linear_vectors(rates.reads(clean, u), n)

        def score(data, weights):
            _, pulse = data
            k = divisor(pulse, y)
            if mode == "redraw":
                return redraw(pulse, z, difference, weights, k)
            clean = numerator(pulse, a, weights)
            values = [clean/k]
            values.extend(clean/divisor(pulse, v) for v in substitutes)
            values.append(observed(pulse, z, j, weights, k))
            return np.stack([probes(value[0]-value[1]) for value in values])

        kept = placement(masks[0])
        fits, baseline = [], []
        for mask in masks[1:]:
            moved = placement(mask)
            weights = (kept[0]+moved[0]).mean(axis=1)/2
            fits.append(weights)
            baseline.append(score(moved, weights))
        # The kept reads are shared. Apply their mean template once.
        contributions.append(score(kept, np.mean(fits, axis=0))-np.mean(baseline, axis=0))

    parts = np.stack(contributions, axis=-1)
    if not np.isfinite(parts).all():
        raise ValueError("nonfinite projection")
    return parts


def record(rep, mode):
    if mode not in ("verify", "redraw") or not FIRST <= rep < FIRST+SIZE:
        raise ValueError("unexpected batch or mode")
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    if not len(pairs):
        raise ValueError("missing pair set")
    side = near[::2]
    ids, shift, read, _ = layout(late, pairs, side)
    return counts, pairs, cells, project(rep, schedules, side, ids, shift, read, mode)


def streams(x):
    listed = x[..., 0]
    control = x[..., 1:].mean(axis=-1)
    return np.stack([listed, control, listed-control], axis=-1)


def batch(pool, mode):
    return list(pool.map(record, range(FIRST, FIRST+SIZE), [mode]*SIZE))


def averages(row):
    return streams(row[3]).mean(axis=(1, 2))


def fmt(x, digits=10):
    return " ".join(f"{v:.{digits}f}" for v in np.ravel(x))


def forecasts(records):
    """Reproduce the full #5126 table, including the individual substitutes."""
    lines = ["Run pairs, Matched V1 through V8 Average D H each L C8 Net8",
             "Fixed "+fmt(FIXED)]
    rows = []
    for rep, row in enumerate(records, FIRST):
        x = averages(row)[:-1]
        e = x[1:].mean(axis=0)
        h = (e-x[0])**2
        d = (x[1]-x[0])**2-h
        values = np.vstack([x, e, d, h])
        rows.append(values)
        lines.append(f"{rep} {len(row[1])} "+fmt(values[:-2])+" "+fmt(values[-2:], 12))
    means = np.mean(rows, axis=0)
    lines.append("Mean "+fmt(means[:-2])+" "+fmt(means[-2:], 12))
    return "\n".join(lines)+"\n"


def frozen(path):
    text = path.read_text(encoding="utf-8")
    if sha256(text.encode()).hexdigest() != FROZEN:
        raise ValueError("changed frozen inputs")
    rows = np.loadtxt(text.splitlines(), skiprows=1)
    np.testing.assert_array_equal(rows[:, 0], np.arange(FIRST, FIRST+SIZE))
    return rows[:, 1], rows[:, 2:].reshape(SIZE, 3, 3)


def verify(records, pairs, lock):
    if len(records) != SIZE or any(row[3].shape != (10, 2, len(row[1]), 9)
                                   for row in records):
        raise ValueError("incomplete replay")
    np.testing.assert_array_equal([len(r[1]) for r in records], pairs)
    np.testing.assert_array_equal(np.sum([r[0] for r in records], axis=0), [12420, 36732, 0])
    groups = np.bincount(np.concatenate([r[2] for r in records]), minlength=4)
    np.testing.assert_array_equal(groups, [4555, 3386, 2197, 1757])
    if pairs.sum() != 11895 or sha256(forecasts(records).encode()).hexdigest() != PRIOR:
        raise ValueError("prior forecast table changed")
    x = np.stack([averages(row) for row in records])
    got = np.stack([x[:, 0], x[:, 1:-1].mean(axis=1), x[:, -1]], axis=1)
    np.testing.assert_allclose(got, lock, rtol=0, atol=1e-12)
    a, e, old = lock.swapaxes(0, 1)
    rmse = [np.sqrt(np.mean((old[:, 2]-f[:, 2])**2)) for f in (a, e)]
    np.testing.assert_allclose(rmse, [.0065280196, .0063998747], rtol=0, atol=1e-10)
    print("Verified #5126, 2880-3135, R W ties pairs unmatched R W",
          12420, 36732, 0, int(pairs.sum()), 12420-int(pairs.sum()), 36732-int(pairs.sum()))
    print("Original groups NN NF FN FF", *groups)
    print("Original Net8 RMSE matched average", fmt(rmse))
    print("Frozen H, L C8 Net8", fmt(((e-a)**2).mean(axis=0), 12))


def metrics(lock, y):
    """Keep record and repeat axes separate until after the loss calculation."""
    if y.shape != (SIZE, REPEATS, 3) or lock.shape != (SIZE, 3, 3):
        raise ValueError("incomplete records or draws")
    a, e, _ = lock.swapaxes(0, 1)
    losses = (y[:, :, None]-lock[:, None, :2])**2
    gain = losses[:, :, 1]-losses[:, :, 0]
    h = (e-a)**2
    residual = gain-h[:, None]
    if not all(np.isfinite(v).all() for v in (lock, losses, h, residual)):
        raise ValueError("nonfinite input or score")
    close(residual, 2*(a-e)[:, None]*(y-a[:, None]))
    return losses, gain, h, residual


def bounds(x, family=2):
    """Last axis contains the mean, lower and upper limits."""
    n = len(x)
    mean = x.mean(axis=0)
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack((mean, mean-half, mean+half), axis=-1)


def decision(ci, margin):
    lower, upper = ci[:, 1], ci[:, 2]
    if np.all((lower > -margin) & (upper < margin)):
        return "supported"
    if np.any((lower > margin) | (upper < -margin)):
        return "contradicted"
    return "unresolved"


def intervals(records, draws, frozen_mean):
    cols = [0, 2]
    main = records[:, cols]
    ci = bounds(main)
    gain_ci = ci+frozen_mean[cols, None]
    margin = frozen_mean[cols]/2
    omitted = np.stack([bounds(np.delete(main, i, axis=0)) for i in range(len(main))])
    mc = bounds(draws[:, cols])
    c8 = np.stack([bounds(x[:, 1], 1) for x in (records, draws)])
    return ci, gain_ci, margin, omitted, mc, c8


def report_intervals(record_r, repeat_r, expected):
    ci, gain_ci, margin, omitted, mc, c8 = intervals(record_r, repeat_r, expected)
    full = decision(ci, margin)
    verdicts = [decision(row, margin) for row in omitted]
    print("Scale", full, "stable", all(v == full for v in verdicts))
    for choice in sorted(set(verdicts)):
        print("Omissions", choice, verdicts.count(choice))
    print("Simultaneous 95% within each L and Net8 family, mean lower upper")
    for i, stream in enumerate(("L", "Net8")):
        print(stream, "margin", fmt(margin[i], 12))
        print(stream, "R", fmt(ci[i], 12), "contains zero", ci[i, 1] <= 0 <= ci[i, 2])
        print(stream, "G", fmt(gain_ci[i], 12))
        means = omitted[:, i, 0]
        print(stream, "omitted mean range", fmt([means.min(), means.max()], 12))
        print(stream, "Monte Carlo R", fmt(mc[i], 12))
    print("C8 R, descriptive 95%", fmt(c8[0], 12))
    print("C8 Monte Carlo R, descriptive 95%", fmt(c8[1], 12))


def outcomes(old, new):
    if len(old) != SIZE or len(new) != SIZE:
        raise ValueError("incomplete panel")
    values = []
    for before, after in zip(old, new, strict=True):
        for x, y in zip(before[:3], after[:3], strict=True):
            np.testing.assert_array_equal(x, y)
        if after[3].shape != (REPEATS, 2, len(before[1]), 9) or not len(before[1]):
            raise ValueError("missing pairs or repeated observations")
        values.append(averages(after))
    return np.stack(values)


def output(old, new, lock):
    y = outcomes(old, new)
    losses, gain, h, residual = metrics(lock, y)
    a, e, original = lock.swapaxes(0, 1)
    old_g = (original-e)**2-(original-a)**2
    old_r = (old_g-h).mean(axis=0)
    record_g, record_r = gain.mean(axis=1), residual.mean(axis=1)
    repeat_g, repeat_r = gain.mean(axis=0), residual.mean(axis=0)
    print("Run pairs, mean DY H G R each L C8 Net8")
    for i, row in enumerate(new):
        print(FIRST+i, len(row[1]), fmt(y[i].mean(axis=0)), fmt([h[i], record_g[i], record_r[i]], 12))
    print("Repeat, mean DY G R each L C8 Net8")
    for j in range(REPEATS):
        print(j+1, fmt(y[:, j].mean(axis=0)), fmt([repeat_g[j], repeat_r[j]], 12))

    print("Records repeats outcomes", SIZE, REPEATS, SIZE*REPEATS)
    print("Old G", fmt(old_g.mean(axis=0), 12))
    print("Old R", fmt(old_r, 12))
    print("Repeat R at or below old R", *(repeat_r <= old_r).sum(axis=0))
    print("Mean DY", fmt(y.mean(axis=(0, 1))))
    for name, score in zip(("Matched", "Average"), np.sqrt(losses.mean(axis=(0, 1))), strict=True):
        print("RMSE", name, fmt(score))
    print("Mean G", fmt(record_g.mean(axis=0), 12))
    print("Mean R", fmt(record_r.mean(axis=0), 12))
    print("Monte Carlo SE", fmt(repeat_r.std(axis=0, ddof=1)/np.sqrt(REPEATS), 12))
    for stream, col in zip(STREAMS, record_g.T, strict=True):
        print("G positive zero negative", stream, *terms.signs(col))
    i = np.argmin(record_r[:, 2])
    print("Lowest Net8 R", FIRST+i, fmt(record_r[i, 2], 12))
    report_intervals(record_r, repeat_r, h.mean(axis=0))


def main():
    if sys.argv[1:] not in ([], ["--verify"]):
        raise SystemExit("Usage: redraw.py [--verify]")
    pairs, lock = frozen(Path(__file__).with_name("frozen.txt"))
    with ProcessPoolExecutor(max_workers=6) as pool:
        original = batch(pool, "verify")
        verify(original, pairs, lock)
        if not sys.argv[1:]:
            output(original, batch(pool, "redraw"), lock)


if __name__ == "__main__":
    main()
