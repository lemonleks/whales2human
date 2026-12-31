"""Blend old and fresh correlation estimates for T-2648."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
from matched import RATES, LIMIT, base, match, partition, rates, terms

FIRST, SIZE, REPEATS = 7232, 1024, 32
LENGTH = 121500
CONTROLS = 8
COEFFICIENTS = (.3, .5, .7, 0.)
LENGTHS = (50, 125)
BOOTSTRAPS = 100000
THRESHOLD = .15
WHITE_LIMIT = .01
CONDITIONS = ("AR3", "AR5", "AR7", "White")
# SHA256 of forecast.txt with LF endings, locked before generating observations.
FROZEN = "f38fdd002a1379b1be830fa2189948c6fe65bf57598f18246b989dfbe4cc8ea9"
RATE = RATES[1]
CENTERS = np.array([6, 18, 30, 42])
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


def numerator(pulse, a, weights, sigma):
    """Only pulse axis one survives expectation. All three axes enter the shared divisor."""
    # Project both the pulses and the template back onto the nine raw indices.
    pn, pf = np.einsum("honik,homrni->homrnk", a, pulse[..., ::3])
    wn, wf = np.einsum("honik,oi->honk", a, weights[:, ::3])[:, :, None, None]
    # Only lag matters on this common grid. Apply covariance once, before projection.
    projected = np.einsum("fij,...j->f...i", sigma, wn+wf)
    return (projected*(pf-pn)).sum(axis=-1)


def covariances(coefficients):
    grid = np.arange(9)
    lag = np.abs(grid[:, None]-grid)
    return np.asarray(coefficients)[:, None, None]**lag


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


def ar1(raw, rho):
    """Stationary from sample zero, with no resets between windows or axes."""
    if rho == 0:
        return raw
    result = np.empty_like(raw, dtype=float)
    result[0] = raw[0]
    result[1:], _ = lfilter([np.sqrt(1-rho**2)], [1., -rho], raw[1:],
                            axis=0, zi=rho*raw[:1])
    return result


def estimate(segment):
    """One segment, no condition label and no access to the other segment."""
    if (segment.ndim != 2 or len(segment) not in LENGTHS or
            segment.shape[1] != 3 or not np.isfinite(segment).all()):
        raise ValueError("invalid noise segment")
    x = segment-segment.mean(axis=0)
    p, q = x[:-1], x[1:]
    energy = (p*p).sum()+(q*q).sum()
    if not np.isfinite(energy) or energy <= 0:
        raise ValueError("invalid calibration energy")
    value = 2*(p*q).sum()/energy
    if not np.isfinite(value) or abs(value) >= 1:
        raise ValueError("invalid correlation estimate")
    return value


def calibrate(rep):
    old = raw_noise([5135, rep, 25], LENGTHS[1])
    fresh = raw_noise([5143, rep, 25], LENGTHS[0])
    return np.array([estimate(ar1(old, t)) for t in (.5, 0.)] +
                    [estimate(ar1(fresh, t)) for t in COEFFICIENTS])


def update(old, fresh):
    """The switch sees only two estimates. Exact ties stay on the old segment."""
    return abs(fresh-old) > THRESHOLD


def decisions(rho):
    return update(rho[..., [0, 0, 0, 1]], rho[..., 2:])


def blend(rho):
    """Use only the old and fresh estimates. Mix before taking covariance powers."""
    old, fresh = rho[..., [0, 0, 0, 1]], rho[..., 2:]
    delta = fresh-old
    weight = delta**2/(delta**2+THRESHOLD**2)
    mixed = old+weight*delta
    if (not np.isfinite(weight).all() or (weight < 0).any() or (weight > 1).any()
            or (mixed < np.minimum(old, fresh)-1e-12).any()
            or (mixed > np.maximum(old, fresh)+1e-12).any()):
        raise ValueError("invalid calibration blend")
    return weight, mixed, (old+fresh)/2


def late(rep, column, ix, linear):
    """Each raw track serves every read and rhythm of one repeat."""
    def draw(j):
        raw = raw_noise([5126, rep, 25, j, column], LENGTH)
        # Remove the singleton probe axis. The noise is common to all four probes.
        return np.stack([linear(ar1(raw, t)[ix])[:, :, 0] for t in COEFFICIENTS])

    return np.stack([draw(j) for j in range(1, REPEATS+1)], axis=1)


def redraw(pulse, z, midpoint_difference, weights, k):
    """Evaluate all repeats of DY without refitting or changing the divisor."""
    # t repeat, h read, o operator, p probe, r rendering, m pair, i component.
    dots = np.einsum("thormi,hoprmi->thoprm", z, pulse)
    mixed = 2*(dots[:, 1]-dots[:, 0])
    projection = np.einsum("tormi,oi->torm", midpoint_difference, weights)
    dy = projection[:, :, None]*(mixed/k)
    return probes((dy[:, 0]-dy[:, 1]).swapaxes(0, 1))


def project(rep, schedules, side, ids, shift, read, estimates):
    early = schedules[0][0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train, frac = rates.spans(RATE*background, LENGTH)
    ix, u = rates.spans(read.ravel(), LENGTH)
    stop = prefix_limit(train, ix)
    n = ids.shape[1]

    def linear(raw):
        return linear_vectors(rates.reads(raw, u)[:, :, None], n)

    early_noise = raw_noise([28122026, rep, 25], stop)[train]
    y = linear(raw_noise([5111, rep, 25], LENGTH)[ix])
    if estimates is not None:
        a = operators(read[:2])
        _, mixed, half = blend(estimates)
        sigma = covariances([*COEFFICIENTS, *estimates, *mixed, *half])
    else:
        z = late(rep, 0, ix, linear)
        j = late(rep, 1, ix, linear)
        difference = z.mean(axis=2)-j.mean(axis=2)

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
            if estimates is None:
                return np.stack([redraw(pulse, track, diff, weights, k)
                                 for track, diff in zip(z, difference, strict=True)])
            values = numerator(pulse, a, weights, sigma)/k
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
    if mode not in ("predict", "redraw") or not FIRST <= rep < FIRST+SIZE:
        raise ValueError("unexpected batch or mode")
    schedules = [schedule(rep, c) for c in range(CONTROLS+1)]
    late = schedules[0][1]
    counts, pairs, near = triplets(late)
    cells = labels(late, pairs.ravel(), near)
    if not len(pairs):
        raise ValueError("missing pair set")
    side = near[::2]
    ids, shift, read, _ = layout(late, pairs, side)
    estimates = calibrate(rep) if mode == "predict" else None
    parts = project(rep, schedules, side, ids, shift, read, estimates)
    return counts, pairs, cells, parts, estimates


def streams(x):
    listed = x[..., 0]
    control = x[..., 1:].mean(axis=-1)
    return np.stack([listed, control, listed-control], axis=-1)


def batch(pool, mode):
    return list(pool.map(record, range(FIRST, FIRST+SIZE), [mode]*SIZE))


def averages(row):
    return streams(row[3]).mean(axis=(-3, -2))


def fmt(x, digits=10):
    return " ".join(f"{v:.{digits}f}" for v in np.ravel(x))


def forecasts(records):
    """Keep all estimates and weights alongside the forecasts they produced."""
    if len(records) != SIZE:
        raise ValueError("missing predictions")
    rows = []
    for rep, row in enumerate(records, FIRST):
        counts, pairs, labels, parts, rho = row
        if parts.shape != (18, 2, len(pairs), CONTROLS+1) or rho.shape != (6,):
            raise ValueError("incomplete predictions")
        groups = np.bincount(labels, minlength=4)
        rows.append(np.r_[rep, len(pairs), counts, groups, rho,
                          decisions(rho), *blend(rho), averages(row).ravel()])
    table = np.array(rows)
    if not np.isfinite(table).all():
        raise ValueError("nonfinite forecast")
    return table


def write_forecasts(table):
    print("Run pairs R W ties NN NF FN FF, old 5 0, fresh 3 5 7 0, update 3 5 7 0,"
          " weights Mix Half each 3 5 7 0, a3 a5 a7 b old5 old0"
          " fresh3 fresh5 fresh7 fresh0 mix3 mix5 mix7 mix0 half3 half5 half7 half0 each L C8 Net8")
    for row in table:
        print(*row[:9].astype(int), *(f"{v:.17g}" for v in row[9:15]),
              *row[15:19].astype(int), *(f"{v:.17g}" for v in row[19:]))


def frozen(path):
    text = path.read_text(encoding="utf-8")
    if sha256(text.encode()).hexdigest() != FROZEN:
        raise ValueError("changed forecast file")
    return np.loadtxt(text.splitlines(), skiprows=1, ndmin=2)


def verify(table):
    if table.shape != (SIZE, 85) or not np.isfinite(table).all():
        raise ValueError("incomplete forecast file")
    np.testing.assert_array_equal(table[:, 0], np.arange(FIRST, FIRST+SIZE))
    np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
    rho = np.stack([calibrate(i) for i in range(FIRST, FIRST+SIZE)])
    np.testing.assert_allclose(table[:, 9:15], rho, atol=1e-12, rtol=0)
    flags = decisions(rho)
    np.testing.assert_array_equal(flags, table[:, 15:19])
    np.testing.assert_array_equal(flags, decisions(table[:, 9:15]))
    for col, values in zip((19, 23, 27), blend(rho), strict=True):
        np.testing.assert_allclose(table[:, col:col+4], values, atol=1e-12, rtol=0)
    return table[:, 31:].reshape(SIZE, 18, 3), flags


def policies(lock, flags):
    """Map the frozen forecasts into a common model order in each condition."""
    if lock.shape != (SIZE, 18, 3) or flags.shape != (SIZE, 4) or flags.dtype != bool:
        raise ValueError("invalid policy inputs")
    # Conditions .3, .5, .7, white. All correlated cases use the same old forecast.
    keep, fresh = lock[:, [4, 4, 4, 5]], lock[:, 6:10]
    switch = np.where(flags[..., None], fresh, keep)
    baseline = np.broadcast_to(lock[:, 3:4], keep.shape)
    return np.stack([baseline, lock[:, :4], keep, fresh, switch,
                     lock[:, 10:14], lock[:, 14:18]], axis=2)


def metrics(models, y):
    if y.shape != (SIZE, 4, REPEATS, 3) or models.shape != (SIZE, 4, 7, 3):
        raise ValueError("incomplete panel")
    errors = y[:, :, :, None]-models[:, :, None]
    losses = errors**2
    if not np.isfinite(losses).all():
        raise ValueError("nonfinite score")
    delta = models[:, :, 1:2]-models
    close(losses-losses[:, :, :, 1:2],
          delta[:, :, None]**2+2*delta[:, :, None]*errors[:, :, :, 1:2])
    return losses, delta**2


MODELS = ("Baseline", "Known", "Keep", "Fresh", "Switch", "Mix", "Half")
RIVALS = (2, 3, 4, 6)
MIX = 5
SIMULTANEOUS = tuple("Mean"+MODELS[i] for i in RIVALS)+("WhiteCost",)
NAMES = SIMULTANEOUS+tuple(name+"_"+MODELS[i] for name in CONDITIONS for i in RIVALS)
TESTS = {"Joint": tuple(range(len(SIMULTANEOUS))), "Switch": (2,)}


def statistics(mse):
    """Normalize within each condition before giving all four equal weight."""
    if (mse.shape[-2:] != (4, len(MODELS)) or not np.isfinite(mse).all()
            or (mse < 0).any() or (mse[..., 0] <= 0).any()):
        raise ValueError("invalid loss or baseline")
    rms = np.sqrt(mse)
    base = rms[..., :1]
    mix = rms[..., MIX:MIX+1]
    gains = (rms[..., RIVALS]-mix)/base
    white_cost = mix[..., 3, :]/base[..., 3, :]-1
    return np.concatenate([gains.mean(axis=-2), white_cost,
                           gains.reshape(*mse.shape[:-2], -1)], axis=-1)


def margins(values):
    result = values[..., :len(SIMULTANEOUS)].copy()
    result[..., -1] = WHITE_LIMIT-result[..., -1]
    return result


def decision(ci, columns):
    oriented = margins(ci.T)[:, columns]
    if np.all(oriented > 0):
        return "supported"
    if np.any(np.all(oriented < 0, axis=0)):
        return "contradicted"
    return "unresolved"


def compare(records):
    n = len(records)
    point = statistics(records.mean(axis=0))
    # Preserve the row order of the single bootstrap stream without holding 100M indices.
    rng = np.random.default_rng([5135, FIRST, 90])
    draws = np.empty((BOOTSTRAPS, len(NAMES)))
    for start in range(0, BOOTSTRAPS, 250):
        chunk = draws[start:start+250]
        ids = rng.integers(0, n, size=(len(chunk), n), dtype=np.int64)
        chunk[:] = statistics(records[ids].mean(axis=1))

    tail = .025/len(SIMULTANEOUS)
    ci = np.quantile(draws, [.025, .975], axis=0, method="linear").T
    count = len(SIMULTANEOUS)
    ci[:count] = np.quantile(draws[:, :count], [tail, 1-tail], axis=0, method="linear").T
    omitted = statistics((records.sum(axis=0)-records)/(n-1))
    return point, ci, draws, omitted


def influence(point, omitted):
    delta = omitted[:, :len(SIMULTANEOUS)]-point[:len(SIMULTANEOUS)]
    return np.argmax(abs(delta), axis=0)


def report_comparison(records):
    point, ci, draws, omitted = compare(records)
    print("Net8 paired record bootstrap", len(draws))
    print("Statistic point lower upper omitted min max")
    print("Simultaneous 95%")
    for i, name in enumerate(NAMES):
        if i == len(SIMULTANEOUS):
            print("Descriptive 95%")
        col = omitted[:, i]
        print(name, fmt([point[i], *ci[i], col.min(), col.max()]))
    passed = margins(omitted) > 0
    for name, cols in TESTS.items():
        count = passed[:, cols].all(axis=1).sum()
        print(name, decision(ci, cols), "omissions passing point rule", count)
    print("Individual point rules passed", *passed.sum(axis=0))
    for j, i in enumerate(influence(point, omitted)):
        print(SIMULTANEOUS[j], "largest change omitting", FIRST+i, fmt(omitted[i, j]-point[j]))


def outcomes(table, rows):
    if len(rows) != SIZE:
        raise ValueError("incomplete observations")
    values = []
    for saved, row in zip(table, rows, strict=True):
        counts, pairs, labels, parts, _ = row
        np.testing.assert_array_equal(saved[1:9], np.r_[len(pairs), counts,
                                                       np.bincount(labels, minlength=4)])
        if parts.shape != (4, REPEATS, 2, len(pairs), CONTROLS+1) or not len(pairs):
            raise ValueError("missing pairs or repeats")
        values.append(averages(row))
    return np.stack(values)


def record_gain(mean, rival, mix):
    """Rival MSE minus Mix MSE. Factoring preserves tiny forecast differences."""
    return (mix-rival)*((mean-rival)+(mean-mix))


def output(table, flags, models, y):
    losses, expected = metrics(models, y)
    records = losses.mean(axis=2)
    means = y.mean(axis=2)
    print("Run pairs, mean DY then mean losses. Each AR3 AR5 AR7 White, losses Baseline Known"
          " Keep Fresh Switch Mix Half, each L C8 Net8")
    for i, row in enumerate(table):
        print(FIRST+i, int(row[1]), fmt(means[i]), fmt(records[i], 12))
    print("Repeat, mean DY then mean losses in the same order")
    mean_y, mean_loss = y.mean(axis=0), losses.mean(axis=0)
    for j in range(REPEATS):
        print(j+1, fmt(mean_y[:, j]), fmt(mean_loss[:, j], 12))

    print("Records repeats paired draws", SIZE, REPEATS, SIZE*REPEATS)
    pairs, r, w, ties, *groups = table[:, 1:9].sum(axis=0).astype(int)
    print("R W ties pairs unmatched R W", r, w, ties, pairs, r-pairs, w-pairs)
    print("Original groups NN NF FN FF", *groups)
    for k, name in enumerate(CONDITIONS):
        weight = table[:, 19+k]
        print(name, "Switch updates", flags[:, k].sum())
        print(name, "weights mean SD p10 p50 p90",
              fmt([weight.mean(), weight.std(ddof=1),
                   *np.quantile(weight, [.1, .5, .9], method="linear")]))
        mse = records[:, k].mean(axis=0)
        for i, model in enumerate(MODELS):
            print(name, "RMSE", model, fmt(np.sqrt(mse[i])))
            if i >= 2:
                print(name, model, "expected extra MSE", fmt(expected[:, k, i].mean(axis=0), 12))
                print(name, model, "observed extra MSE", fmt(mse[i]-mse[1], 12))
            if i in RIVALS:
                gain = record_gain(means[:, k, 2], models[:, k, i, 2], models[:, k, MIX, 2])
                close(gain, records[:, k, i, 2]-records[:, k, MIX, 2])
                worst = np.argmin(gain)
                print(name, model, "Mix better equal worse", *terms.signs(gain))
                print(name, model, "worst Mix gain", FIRST+worst, fmt(gain[worst], 12))
        print(name, "Net8 gains Known Keep Fresh Switch Mix Half", fmt(1-np.sqrt(mse[1:, 2]/mse[0, 2])))
    report_comparison(records[..., 2])


def main():
    if sys.argv[1:] not in ([], ["--predict"]):
        raise SystemExit("Usage: blend.py [--predict]")
    with ProcessPoolExecutor(max_workers=6) as pool:
        if sys.argv[1:]:
            write_forecasts(forecasts(batch(pool, "predict")))
            return
        table = frozen(Path(__file__).with_name("forecast.txt"))
        lock, flags = verify(table)
        models = policies(lock, flags)
        y = outcomes(table, batch(pool, "redraw"))
    output(table, flags, models, y)


if __name__ == "__main__":
    main()
