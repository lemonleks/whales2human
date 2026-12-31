"""Cross the same early templates with both late grids at fixed matched marks."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
import matched
from matched import N, RATES, base, rates, terms

REPLAY, FIRST = 416, 448
HIGH = RATES[1]
ORIGINS = (0., .040)
COMMON = ((0, 0), (1, 1))
CROSS = ((0, 0), (0, 1), (1, 0), (1, 1))


def render(noise, times, assignments, origin):
    """Render each stream once per origin. Yield noise, F, then paired G draws."""
    schedules = [tuple(block - origin for block in t) for t in times]
    early, late = schedules[0]
    train, test, _ = rates.readout.indices(early, late, HIGH)
    at = HIGH * late
    ix, u = rates.spans(at, len(noise))
    d = rates.noise_norm(noise[ix], u)[:, :, None]

    def parts(raw):
        return [rates.parent.parts(op, HIGH, early, late, train[0], test[:, :, :2])
                for op in rates.readout.operators(raw)]

    def signals(schedule, masks):
        pos = np.floor(HIGH * schedule[1]).astype(int)
        focal = (ix == pos[..., None]) | (ix == pos[..., None]+1)
        for mask in masks:
            signal = rates.plant(schedule, HIGH, mask, len(noise))
            raw = noise.copy()
            raw[:, 0] += signal
            clean = np.stack((signal[ix], signal[ix]*focal))
            local = np.broadcast_to(noise[ix], (*clean.shape, 3)).copy()
            local[..., 0] += clean
            reads = rates.reads(local, u)
            templates = parts(raw)
            # Full per-mark reads must reproduce both original-order windows.
            windows = np.stack([v for _, v in templates])[:, :, 0, ..., 0, :]
            full = rates.readout.unit(reads[:, :, 0])
            actual = np.stack([x.mean(axis=-2) for x in (full[..., :-1, :], full[..., 1:, :])],
                              axis=-2)
            np.testing.assert_allclose(actual, windows, atol=1e-12, rtol=1e-12)
            yield templates, (reads, clean)

    yield parts(noise), d, u
    yield from zip(*(signals(t, a) for t, a in zip(schedules, assignments, strict=True)),
                   strict=True)


def decisions(early, late):
    scores = rates.parent.project(early, late)
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite ordinary score")
    votes = base.credit(scores)
    return votes.sum(axis=(-2, -1)), (votes == .5).sum(axis=(-2, -1))


def contribution(early, free, moved, d, u):
    # Operator, method, divisor, subset, block, mark.
    z = rates.compare(early, free, moved, d, u)
    if not np.isfinite(z).all():
        raise ValueError("nonfinite mark projection")
    full_minus_focal = z[:, :, :, 0] - z[:, :, :, 1]
    fixed_minus_ordinary = full_minus_focal[:, :, 1] - full_minus_focal[:, :, 0]
    return (fixed_minus_ordinary[0] - fixed_minus_ordinary[1]).mean(axis=0)


def crossed(rep, times, arms, cells):
    noise = next(rates.readout.records(rep, HIGH))
    streams = zip(*(render(noise, times, arms, p) for p in ORIGINS), strict=True)
    empty = next(streams)
    free = next(streams)
    # Same arm order as #4975 for the ordinary noise/unrelated controls.
    votes = [[decisions(empty[i][0], empty[j][0])] for i, j in cells]
    draws = [[] for _ in cells]

    def score(first, second):
        for k, (i, j) in enumerate(cells):
            votes[k].extend(decisions(a[0], b[0])
                            for a, b in zip(first[i], second[j], strict=True))

    score(free, free)
    for moved in streams:
        score(free, moved)
        score(moved, free)
        score(moved, moved)
        for k, (i, j) in enumerate(cells):
            _, d, u = empty[j]
            draws[k].append([[contribution(fit[i][c][0], free[j][c][1], moved[j][c][1], d, u)
                              for c in (0, 1)] for fit in (free, moved)])
    # Equal weight to all draws and both early placements.
    return np.mean(draws, axis=(1, 2)), np.stack(votes)


def record(rep):
    times = [base.schedule(rep, c) for c in (0, 1)]
    matches, counts, nearest, _, _ = matched.design(times[0][1])
    pairs = np.concatenate(matches[:2])
    gaps = nearest.ravel()[pairs]
    errors = abs(gaps[:, 0]-gaps[:, 1])
    if np.unique(pairs).size != pairs.size or np.any(errors > matched.LIMIT):
        raise ValueError("invalid matched pairs")
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    _, votes, ties, z = rates.cell(10, rep, arms, [arms[0][0][1]])
    h = (z[:, 0] - z[:, 1]).mean(axis=(3, 4, 5))
    low = (h[1, 0]-h[0, 0]) - (h[1, 1]-h[0, 1])
    del z
    high, choices = crossed(rep, times, arms, COMMON if rep < FIRST else CROSS)
    scores = np.stack([matched.paired(low-x, pairs) for x in high])
    if rep >= FIRST:
        np.testing.assert_allclose(scores[0]-scores[1], matched.paired(high[1]-high[0], pairs),
                                   atol=1e-12, rtol=1e-12)
    return (scores, counts[:2].sum(axis=0), errors, np.stack([votes, *choices[:, :, 0]]),
            np.stack([ties, *choices[:, :, 1]]))


def replay(records):
    rows, counts, *_ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [766, 4493, 718])
    a, b = np.mean(rows, axis=0)
    listed, unrelated = np.stack([a, b, a-b]).T
    observed = np.stack([listed, listed-unrelated])
    np.testing.assert_allclose(observed, [[.0188885, -.0227117, .0416002],
                                          [.0155719, -.0210329, .0366048]], rtol=0, atol=1e-7)
    print("#5084 replay R W pairs", *totals)
    print("00 11 decrease listed", terms.fmt(observed[0]))
    print("00 11 decrease net", terms.fmt(observed[1]), flush=True)


def contrasts(scores):
    a, b, c, d = scores.swapaxes(0, 1)
    l0, l1, t0, t1 = a-b, c-d, a-c, b-d
    joint = a-d
    for x, y in ((joint, l0+t1), (joint, t0+l1), (l0-l1, t0-t1)):
        np.testing.assert_allclose(x, y, atol=1e-12, rtol=1e-12)
    return {"00": a, "01": b, "10": c, "11": d, "L0": l0, "L1": l1,
            "T0": t0, "T1": t1, "J": joint, "interaction": l0-l1}


def controls(votes, ties):
    # Average over records and draws within each placement as in terms.controls.
    arms = [[0]] + [rates.parent.listed(rule)+1 for rule in rates.parent.RULES]
    checks = []
    for j, name in enumerate(("10 Hz", "00", "01", "10", "11")):
        p = np.stack([votes[:, j][:, a].mean(axis=(0, 1)) for a in arms]) / (2*base.LATE)
        passed = all(base.neutral(m) for m in p.reshape(-1, 3, 3))
        print(name, "ties", ties[:, j].sum(), "control min max max|D|",
              terms.fmt([p.min(), p.max(), abs(base.lead(p)).max()]), passed)
        checks.append(passed)
    return all(checks)


def output(records):
    rows, counts, errors, votes, ties = zip(*records, strict=True)
    scores = contrasts(np.stack(rows))
    r, w, k = np.sum(counts, axis=0)
    print("R W pairs unmatched R W", r, w, k, r-k, w-k)
    print("Runs without pairs", sum(len(x) == 0 for x in errors))
    if all(len(x) for x in errors):
        print("Mean and max absolute gap mismatch ms",
              terms.fmt([1000*np.mean([x.mean() for x in errors]),
                         1000*max(x.max() for x in errors)]))
    ok = controls(np.stack(votes), np.stack(ties))
    print("Run eligible R W pairs L0 listed unrelated net")
    for i, (count, (x, u)) in enumerate(zip(counts, scores["L0"], strict=True), FIRST):
        print(i, *count, terms.fmt([x, u, x-u]))
    print("Mean 95% lower upper, signs + 0 -, range of leave-one-out means")
    for name, values in scores.items():
        listed, unrelated = values.T
        for label, x in (("listed", listed), ("unrelated", unrelated), ("net", listed-unrelated)):
            if not np.isfinite(x).all():
                print(name, label, "unavailable")
                continue
            omit = (x.sum()-x)/(N-1)
            print(name, label, terms.fmt(base.interval(x)), *terms.signs(x),
                  terms.fmt([omit.min(), omit.max()]))
    print("Primary L0", matched.verdict(scores["L0"], ok))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(record, range(REPLAY, REPLAY+N)))
        output(pool.map(record, range(FIRST, FIRST+N)))
