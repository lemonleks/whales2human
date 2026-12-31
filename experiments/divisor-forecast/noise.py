"""Measure the cost of replacing the noise in the forecast divisor."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 2368, 2624, 256
LENGTH = 121500
CONTROLS = 8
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


def project(rep, schedules, side, ids, shift, read, mode):
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, LENGTH)
    ix, u = rates.spans(read.ravel(), LENGTH)
    stop = prefix_limit(train, ix)
    n = ids.shape[1]

    def linear(raw):
        return linear_vectors(rates.reads(raw, u)[:, :, None], n)

    # In prediction mode no late original noise or projected replacement exists.
    noise = raw_noise([28122026, rep, 25], stop if mode == "predict" else LENGTH)
    early_noise = noise[train]
    y = linear(raw_noise([5111, rep, 25], LENGTH)[ix])
    if mode == "predict":
        # One independent track per record, shared by every window and stream.
        v = linear(raw_noise([5124, rep, 25], LENGTH)[ix])
    if mode != "observe":
        a = operators(read[:2])
    if mode != "predict":
        z = linear(noise[ix])
        j = linear(raw_noise([5109, rep, 25], LENGTH)[ix])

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
            values = []
            if mode != "observe":
                clean = numerator(pulse, a, weights)
                values.append(clean/k)
                if mode == "predict":
                    values.append(clean/divisor(pulse, v))
            if mode != "predict":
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
    if mode not in ("replay", "predict", "observe"):
        raise ValueError("unknown scoring mode")
    if mode == "replay" and not REPLAY <= rep < FIRST:
        raise ValueError("replay is restricted to the old batch")
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    if not len(pairs):
        return counts, pairs, cells, None
    side = near[::2]
    ids, shift, read, _ = layout(late, pairs, side)
    return counts, pairs, cells, project(rep, schedules, side, ids, shift, read, mode)


def streams(x):
    listed = x[..., 0]
    control = x[..., 1:].mean(axis=-1)
    return np.stack([listed, control, listed-control], axis=-1)


def batch(pool, mode):
    first = REPLAY if mode == "replay" else FIRST
    return list(pool.map(record, range(first, first+SIZE), [mode]*SIZE))


def averages(row):
    return streams(row[3]).mean(axis=(1, 2))


def replay(records):
    if len(records) != SIZE or any(r[3] is None for r in records):
        raise ValueError("incomplete replay")
    np.testing.assert_array_equal(np.sum([r[0] for r in records], axis=0), [12250, 36902, 0])
    groups = np.bincount(np.concatenate([r[2] for r in records]), minlength=4)
    np.testing.assert_array_equal(groups, [4515, 3314, 2210, 1698])
    if sum(len(row[1]) for row in records) != 11737:
        raise ValueError("incorrect replay pairs")
    x = np.stack([averages(row) for row in records])
    expected = [[.0098647363, -.0000047252, .0098694614],
                [.0098490346, -.0001082839, .0099573185]]
    np.testing.assert_allclose(x.mean(axis=0), expected, rtol=0, atol=1e-10)
    pred, obs = x[:, 0, 2], x[:, 1, 2]
    rmse = [np.sqrt(np.mean((obs-f)**2)) for f in (pred, FIXED[2])]
    np.testing.assert_allclose(rmse, [.0066795814, .0076039499], rtol=0, atol=1e-10)


def fmt(x, digits=10):
    return " ".join(f"{v:.{digits}f}" for v in np.ravel(x))


def forecasts(records):
    if len(records) != SIZE:
        raise ValueError("incomplete forecast batch")
    lines = ["Run pairs, Matched Substitute D each L C8 Net8", "Fixed "+fmt(FIXED)]
    rows = []
    for rep, row in enumerate(records, FIRST):
        if not len(row[1]):
            lines.append(f"{rep} 0 NA")
            continue
        a, b = averages(row)
        d = (a-b)**2
        rows.append(np.stack([a, b, d]))
        lines.append(f"{rep} {len(row[1])} "+fmt([a, b])+" "+fmt(d, 12))
    if rows:
        a, b, d = np.mean(rows, axis=0)
        lines.append("Mean "+fmt([a, b])+" "+fmt(d, 12))
    return "\n".join(lines)


def locked(records, path):
    if forecasts(records)+"\n" != path.read_text(encoding="utf-8"):
        raise ValueError("predictions differ from the published table")


NAMES = ("Matched", "Substitute", "Fixed")
CONTRASTS = ("B-A", "C-A", "C-B")


def metrics(a, b, y):
    """Axis order is record, method or comparison, then stream."""
    errors = np.stack([y-a, y-b, y-FIXED], axis=1)
    matched, substitute, fixed = (errors**2).swapaxes(0, 1)
    change = substitute-matched
    d = (a-b)**2
    close(change, d+2*(a-b)*(y-a))
    gains = np.stack([change, fixed-matched, fixed-substitute], axis=1)
    if not np.isfinite(gains).all():
        raise ValueError("nonfinite loss")
    return errors, gains, d


def bounds(x, family=1):
    n = len(x)
    if n < 2:
        return None
    mean = x.mean(axis=0)
    half = t.ppf(1-.025/family, n-1)*x.std(axis=0, ddof=1)/np.sqrt(n)
    return np.stack([mean, mean-half, mean+half], axis=-1)


def verdict(ci, missing=0):
    if missing or ci is None:
        return "unresolved"
    if np.all(ci[..., 1] > 0):
        return "supported"
    if np.any(ci[..., 2] < 0):
        return "contradicted"
    return "unresolved"


def decisions(gains, missing):
    primary = gains[:, 0, [0, 2]]
    ci = bounds(primary, 2)
    full = verdict(ci, missing)
    print("Primary B-A", full, "m=2, simultaneous 95%, mean lower upper")
    if ci is not None:
        for stream, row in zip(("L", "Net8"), ci, strict=True):
            print("B-A", stream, fmt(row, 12))

    secondary = bounds(gains[:, 1:, :][:, :, [0, 2]], 4)
    print("Secondary m=4, simultaneous 95%, mean lower upper")
    for j, name in enumerate(CONTRASTS[1:]):
        ci2 = secondary[j] if secondary is not None else None
        print(name, verdict(ci2, missing))
        if ci2 is not None:
            for stream, row in zip(("L", "Net8"), ci2, strict=True):
                print(name, stream, fmt(row, 12))

    omitted = [verdict(bounds(np.delete(primary, i, axis=0), 2), missing)
               for i in range(len(primary))]
    if missing:
        omitted.extend([verdict(ci, missing-1)]*missing)
    print("Stable", omitted.count(full) == len(omitted))
    for key in sorted(set(omitted)):
        print("Omissions", key, omitted.count(key))
    if len(primary) > 1:
        means = (primary.sum(axis=0)-primary)/(len(primary)-1)
        if missing:
            means = np.vstack([means, primary.mean(axis=0)])
        for stream, col in zip(("L", "Net8"), means.T, strict=True):
            print("Omitted mean range", stream, fmt([col.min(), col.max()], 12))


def output(predictions, observations):
    if len(predictions) != SIZE or len(observations) != SIZE:
        raise ValueError("incomplete batch")
    r, w, ties = np.sum([row[0] for row in observations], axis=0)
    pairs = sum(len(row[1]) for row in observations)
    print("Replay", REPLAY, "through", FIRST-1, "passed")
    print("Fresh runs", FIRST, "through", FIRST+SIZE-1)
    print("R W ties pairs unmatched R W", r, w, ties, pairs, r-pairs, w-pairs)
    print("Original groups NN NF FN FF",
          *np.bincount(np.concatenate([r[2] for r in observations]), minlength=4))
    rows, runs, missing = [], [], []
    for rep, (pred, obs) in enumerate(zip(predictions, observations, strict=True), FIRST):
        for a, b in zip(pred[:3], obs[:3], strict=True):
            np.testing.assert_array_equal(a, b)
        if not len(obs[1]):
            missing.append(rep)
            continue
        runs.append(rep)
        a, b = averages(pred)
        rows.append([a, b, averages(obs)[0]])
    print("Complete", len(rows), "missing", len(missing), *missing)
    if not rows:
        print("Primary unresolved, no pairs")
        return
    a, b, y = np.stack(rows, axis=1)
    errors, gains, d = metrics(a, b, y)
    print("Run R W ties pairs, DY errors(Matched Substitute Fixed) B-A C-A C-B each L C8 Net8")
    for i, rep in enumerate(runs):
        counts, matched = observations[rep-FIRST][:2]
        print(rep, *counts, len(matched), fmt(y[i]), fmt(errors[i]), fmt(gains[i], 12))
    print("Means, L C8 Net8")
    for name, x in zip(("Matched", "Substitute", "DY"), (a, b, y), strict=True):
        print(name, fmt(x.mean(axis=0)))
    for name, x in zip(NAMES, errors.swapaxes(0, 1), strict=True):
        print("RMSE", name, fmt(np.sqrt((x**2).mean(axis=0))))
    print("Gains, mean positive zero negative")
    for name, delta in zip(CONTRASTS, gains.swapaxes(0, 1), strict=True):
        for stream, col in zip(STREAMS, delta.T, strict=True):
            print(name, stream, fmt(col.mean(), 12), *terms.signs(col))
    i = np.argmin(gains[:, 0, 2])
    print("Worst Net8 B-A", runs[i], fmt(gains[i, 0, 2], 12))
    decisions(gains, len(missing))
    print("Descriptive m=1, mean and 95% bounds when available")
    for name, x in (("G-D", gains[:, 0]-d), ("D/2", d/2)):
        ci = bounds(x)
        for j, stream in enumerate(STREAMS):
            print(name, stream, fmt(x[0, j] if ci is None else ci[j], 12))


def main():
    if sys.argv[1:] not in ([], ["--predict"]):
        raise SystemExit("Usage: noise.py [--predict]")
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(batch(pool, "replay"))
        predictions = batch(pool, "predict")
        if sys.argv[1:]:
            print(forecasts(predictions))
        else:
            locked(predictions, Path(__file__).with_name("forecast.txt"))
            output(predictions, batch(pool, "observe"))


if __name__ == "__main__":
    main()
