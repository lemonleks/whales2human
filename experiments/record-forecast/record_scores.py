"""Test the #5117 forecast against fixed and randomly reassigned predictions."""

from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

REPLAY, FIRST, SIZE = 2112, 2368, 256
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


def forecast(pulse, a, weights, k):
    """Only pulse axis one survives expectation. All three axes enter K_Y."""
    # Project both the pulses and the template back onto the nine raw indices.
    pn, pf = np.einsum("honik,homrni->homrnk", a, pulse[..., ::3])
    wn, wf = np.einsum("honik,oi->honk", a, weights[:, ::3])[:, :, None, None]
    terms_by_index = (wn+wf)*(pf-pn)
    return terms_by_index.sum(axis=-1)/k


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
                values.append(forecast(pulse, a, weights, k))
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
    np.testing.assert_array_equal(np.sum([r[0] for r in records], axis=0), [12246, 36906, 0])
    groups = np.bincount(np.concatenate([r[2] for r in records]), minlength=4)
    np.testing.assert_array_equal(groups, [4412, 3390, 2222, 1710])
    if sum(len(row[1]) for row in records) != 11734:
        raise ValueError("incorrect replay pairs")
    means = np.mean([averages(row) for row in records], axis=0)
    expected = [FIXED, [.0096348741, .0001252493, .0095096248]]
    np.testing.assert_allclose(means, expected, rtol=0, atol=1e-10)


def circle(n):
    return np.random.default_rng([5117, 2368, 2623]).permutation(n)


def fmt(x, digits=10):
    return " ".join(f"{v:.{digits}f}" for v in np.ravel(x))


def forecasts(records):
    if len(records) != SIZE:
        raise ValueError("incomplete forecast batch")
    lines = ["Run pairs Full_L Full_C8 Full_Net8", "Fixed "+fmt(FIXED)]
    runs, rows = [], []
    for rep, row in enumerate(records, FIRST):
        if not len(row[1]):
            lines.append(f"{rep} 0 NA")
            continue
        runs.append(rep)
        rows.append(averages(row)[0])
        lines.append(f"{rep} {len(row[1])} "+fmt(rows[-1]))
    lines.append("Circle "+" ".join(map(str, np.asarray(runs)[circle(len(runs))])))
    if rows:
        f = np.stack(rows)
        lines.append("Mean "+fmt(f.mean(axis=0)))
        lines.append("Expected gain Fixed "+fmt(((f-FIXED)**2).mean(axis=0), 12))
        if len(f) > 1:
            lines.append("Expected gain Random "+fmt(2*f.var(axis=0, ddof=1), 12))
    return "\n".join(lines)


def locked(records, path):
    if forecasts(records)+"\n" != path.read_text(encoding="utf-8"):
        raise ValueError("predictions differ from the published table")


BASELINES = ("Fixed", "Random")


def losses(f, y):
    """Record losses in order Own, Fixed, Random and the illustrative first shift."""
    n = len(f)
    own, fixed = (y-f)**2, (y-FIXED)**2
    if n < 2:
        return np.stack([own, fixed], axis=1), None
    order = circle(n)
    donors = np.empty((n, n-1), dtype=int)
    donors[order] = order[(np.arange(n)[:, None]+np.arange(1, n)) % n]
    moved = (y[:, None]-f[donors])**2
    return np.stack([own, fixed, moved.mean(axis=1), moved[:, 0]], axis=1), donors[:, 0]


def gains(f, y):
    """Mean reductions in squared error. Reassignment excludes the diagonal."""
    fixed = ((y-FIXED)**2-(y-f)**2).mean(axis=0)
    random = 2*((f-f.mean(axis=0))*(y-y.mean(axis=0))).sum(axis=0)/(len(f)-1)
    return np.stack([fixed, random])


def intervals(f, y):
    """Recalculate the donor pool inside every delete-one jackknife estimate."""
    n = len(f)
    if n < 3:
        raise ValueError("at least three records for intervals")
    theta = gains(f, y)
    dropped = np.array([gains(np.delete(f, i, axis=0), np.delete(y, i, axis=0))
                        for i in range(n)])
    se = np.sqrt((n-1)/n*((dropped-dropped.mean(axis=0))**2).sum(axis=0))
    half = t.ppf(1-.025/4, n-1)*se
    return np.stack([theta, theta-half, theta+half], axis=-1)[:, [0, 2]]


def verdict(ci, missing=0):
    if missing or ci is None:
        return "unresolved"
    if np.all(ci[..., 1] > 0):
        return "supported"
    if np.any(ci[..., 2] < 0):
        return "contradicted"
    return "unresolved"


def decisions(f, y, missing):
    ci = intervals(f, y) if len(f) >= 3 else None
    full = verdict(ci, missing)
    if ci is not None:
        print("Simultaneous 95%, m=4, gain lower upper")
        for name, row in zip(BASELINES, ci, strict=True):
            print(name, verdict(row, missing))
            for stream, estimate in zip(("L", "Net8"), row, strict=True):
                print(name, stream, fmt(estimate, 12))

    # Omission of an empty record leaves the data but changes eligibility.
    omitted = [verdict(ci, missing-1)]*missing if missing else []
    ranges = [ci]*missing if ci is not None else []
    for i in range(len(f)):
        subset = None
        if len(f) >= 4:
            subset = intervals(np.delete(f, i, axis=0), np.delete(y, i, axis=0))
            ranges.append(subset)
        omitted.append(verdict(subset, missing))
    print("Joint", full, "stable", omitted.count(full) == len(omitted))
    for key in sorted(set(omitted)):
        print("Omissions", key, omitted.count(key))
    if ranges:
        x = np.stack(ranges)
        print("Omissions, min gain, max gain, lowest lower, highest upper")
        for j, name in enumerate(BASELINES):
            for k, stream in enumerate(("L", "Net8")):
                mean, lo, hi = x[:, j, k].T
                print(name, stream, fmt([mean.min(), mean.max(), lo.min(), hi.max()], 12))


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
        rows.append([averages(pred)[0], averages(obs)[0]])
    print("Complete", len(rows), "missing", len(missing), *missing)
    if not rows:
        print("Joint unresolved, no pairs")
        return
    f, y = np.stack(rows, axis=1)
    loss, donor = losses(f, y)
    if not np.isfinite(loss).all():
        raise ValueError("nonfinite loss")
    diff = loss[:, 1:3]-loss[:, :1]
    if donor is not None:
        close(diff.mean(axis=0), gains(f, y))
    print("Run R W ties pairs donor1, DY Error GainFixed GainRandom each L C8 Net8")
    for i, rep in enumerate(runs):
        counts, matched = observations[rep-FIRST][:2]
        first = "NA" if donor is None else runs[donor[i]]
        print(rep, *counts, len(matched), first, fmt(y[i]), fmt(y[i]-f[i]),
              fmt(diff[i], 12)+(" NA NA NA" if donor is None else ""))
    print("Means, L C8 Net8")
    print("Forecast", fmt(f.mean(axis=0)))
    print("DY", fmt(y.mean(axis=0)))
    for name, mse in zip(("Own", "Fixed", "Random", "FirstShift"), loss.mean(axis=0)):
        print("RMSE", name, fmt(np.sqrt(mse)))
    print("Gains, mean, own better equal worse")
    for name, delta in zip(BASELINES, diff.swapaxes(0, 1)):
        for stream, col in zip(STREAMS, delta.T, strict=True):
            print(name, stream, fmt(col.mean(), 12), *terms.signs(col))
        i = np.argmin(delta[:, 2])
        print("Worst Net8", name, runs[i], fmt(delta[i, 2], 12))
    decisions(f, y, len(missing))
