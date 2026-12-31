"""Hold training displacement at 400 ms and separate two local pulse contributions."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-grid"))
import simulate as base
from score import unit

SETTINGS = ((10, 4), (12.5, 5), (10, 5))
OPS = ("D2", "raw")
ARMS = ("Full", "NoOwn", "NoNeighbor", "Neither", "Noise", "Unrelated")
RUNS = range(384, 416)


def samples(raw, times, rate, step, noise=None):
    """Eight raw positions cover the five interpolated second differences."""
    at = times * rate
    i = np.floor(at).astype(int)
    ix = i[..., None] + step + np.arange(-3, 5)
    if ix.min() < 0 or ix.max() >= len(raw):
        raise ValueError("read outside the record")
    full = raw[ix]
    u = (at - i)[..., None, None]
    if noise is None:
        return u, full[None]

    # The minimum gap is three samples. Each planted pair is disjoint.
    # -2 is outside the record, including the pulse's second sample.
    neighbor = np.full_like(i, -2)
    if step > 0:
        neighbor[:, :-1] = i[:, 1:]
    else:
        neighbor[:, 1:] = i[:, :-1]

    def support(start):
        return ((ix == start[..., None]) | (ix == start[..., None] + 1))[..., None]

    own, adjacent = support(i), support(neighbor)
    blank = noise[ix]
    variants = [np.where(mask, blank, full) for mask in (own, adjacent, own | adjacent)]
    return u, np.stack([full, *variants])


def interpolate(u, x, op):
    y = np.diff(x, 2, axis=-2) if op == "D2" else x[..., 1:-1, :]
    return y[..., :-1, :] * (1 - u) + y[..., 1:, :] * u


def check_edge(x, u, step, op):
    # Full - NoOwn and NoNeighbor - Neither must isolate the same edge.
    if abs(step) == 4 and op == "D2":
        expected = np.zeros_like(x[0])
        expected[..., 0 if step > 0 else -1, 0] = (.5 * u * (1-u))[..., 0, 0]
        np.testing.assert_allclose(x[::2] - x[1::2], np.stack([expected] * 2),
                                   rtol=0, atol=1e-12)
    elif not np.array_equal(x[::2], x[1::2]):
        raise ValueError("focal pulse outside support changed a read")


def means(x):
    if not np.isfinite(x).all():
        raise ValueError("nonfinite read")
    return unit(x.reshape(*x.shape[:-2], 15)).mean(axis=-2)


def evaluate(raw, noise, schedule, rate, size, op):
    early, late = schedule
    starts = np.stack([late[:, :-1], late[:, 1:]], axis=1)
    reverse = np.stack([base.reversed_gaps(t) for t in starts.reshape(-1, 48)])
    times = np.stack([starts, reverse.reshape(starts.shape)], axis=2)

    def complete(t, step):
        u, x = samples(raw, t, rate, step)
        return means(interpolate(u, x[0], op))

    fixed = complete(times, 0)
    votes = []
    for k in (-size, size):
        before, after = complete(early - 17, k), complete(early + 17, k)
        u, raw_reads = samples(raw, early, rate, k, noise)
        x = interpolate(u, raw_reads, op)
        if noise is not None:
            check_edge(x, u, k, op)
        weights = np.stack([base.template(np.stack([central, before, after], axis=1))
                            for central in means(x)])
        scores = np.einsum("...i,wi->w...", fixed, weights)
        if not np.isfinite(scores).all():
            raise ValueError("nonfinite projection")
        credit = base.credit(scores)
        if noise is not None and (size == 5 or op == "raw"):
            if not np.array_equal(credit[::2], credit[1::2]):
                raise ValueError("identical reads gave different decisions")
        votes.append(credit)
    return np.stack(votes)


def record(rep, rate, size, controls=True):
    listed = base.schedule(rep, 0)
    rng = np.random.default_rng([28122026, rep, int(2 * rate)])
    noise = rng.standard_normal((int(81 * 120 * rate), 3))
    signals = [(base.plant(noise, listed, rate), noise)]
    if controls:
        signals.extend([(noise, None), (base.plant(noise, base.schedule(rep, 1), rate), None)])
    return np.stack([np.concatenate([evaluate(raw, blank, listed, rate, size, op)
                                     for raw, blank in signals], axis=1) for op in OPS])


def replay():
    for rate, expected in [(10, [[3406, 3176], [3788, 2895]]),
                           (12.5, [[3715, 3183], [3997, 2677]])]:
        votes = np.stack([record(r, rate, 5, controls=False) for r in range(352, 384)])
        totals = votes.sum(axis=(0, 2, 4, 5))[:, [0, 2]]
        np.testing.assert_array_equal(totals, expected)
        print("#4980", rate, "Hz Full NoNeighbor for D2 and raw", totals.tolist())


def benefits(counts):
    """Work on paired credit totals before conversion to percentage points."""
    full, no_own, no_neighbor, neither = np.moveaxis(counts[..., :4], -1, 0)
    with_own = full - no_neighbor
    without = no_own - neither
    return np.stack([with_own, without, full - no_own, no_neighbor - neither,
                     with_own - without], axis=-1)


def decision(interval, controls):
    if np.any(np.abs(controls - 50) > 5):
        return "abstain"
    _, low, high = interval
    if low >= 5 or high <= -5:
        return "material"
    if low > -5 and high < 5:
        return "smaller than five"
    return "unresolved"


def show(label, values):
    print(label, *(f"{x:.5f}" for x in base.interval(values)))


def report(votes):
    # run, setting, operator, sign, arm, test block, start
    counts = votes.sum(axis=(-2, -1))
    paired = counts.sum(axis=3)
    per_run = 4 * base.LATE
    effects = 100 * benefits(paired) / per_run
    labels = ("neighbor", "neighbor without own", "own", "own without neighbor", "interaction")
    print("credit and ties by arm (- then +), out of", len(votes) * per_run // 2, "per sign")
    print("contrasts: mean, low, high in percentage points")
    for i, (hz, step) in enumerate(SETTINGS):
        for j, op in enumerate(OPS):
            print(hz, "Hz", step, "steps", op)
            totals = counts[:, i, j].sum(axis=0)
            ties = (votes[:, i, j] == .5).sum(axis=(0, 3, 4))
            for arm, c, t in zip(ARMS, totals.T, ties.T):
                print(arm, *c, "ties", *t)
            for name, effect in zip(labels, effects[:, i, j].T):
                show(name, effect)
    for j, op in enumerate(OPS):
        for k, label in enumerate(labels[:2]):
            x = effects[:, :, j, k]
            show(op + " 10 minus 12.5 Hz at 400 ms " + label, x[:, 0] - x[:, 1])
            show(op + " 400 minus 500 ms at 10 Hz " + label, x[:, 0] - x[:, 2])

    primary = effects[:, 0, 0, -1]
    for sign, name in enumerate(("-", "+")):
        show("interaction " + name, 200 * benefits(counts[:, 0, 0, sign])[:, -1] / per_run)
    omit = (primary.sum() - primary) / (len(primary) - 1)
    print("positive zero negative runs", (primary > 0).sum(), (primary == 0).sum(), (primary < 0).sum())
    print("omit one", *np.round([omit.min(), omit.max()], 5))
    extreme = np.argmax(np.abs(primary))
    print("largest absolute interaction run", RUNS[extreme], "credits", *paired[extreme, 0, 0])
    controls = 100 * paired[:, 0, 0, 4:].mean(axis=0) / per_run
    print("primary control percentages", *np.round(controls, 5))
    print("average change:", decision(base.interval(primary), controls))


if __name__ == "__main__":
    replay()
    results = np.stack([[record(r, hz, step) for hz, step in SETTINGS] for r in RUNS])
    report(results)
