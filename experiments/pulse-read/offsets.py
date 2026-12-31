"""Move late pulses and read positions independently with fixed early weights."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gap-match"))
import matched
from matched import N, RATES, base, rates, terms
from subsets import endpoints

REPLAY, FIRST = 448, 480
SHIFT = .040
COMMON = ((0, 0), (1, 1))
CROSS = ((0, 0), (0, 1), (1, 0), (1, 1))


def vectors(raw, positions):
    """Operator, read method, step, windows, coordinates. Pool only over marks."""
    ix, u = positions
    if ix.min() < 1 or ix.max()+1 >= len(raw):
        raise ValueError("no room for the two shifted windows")
    return np.stack([rates.readout.unit(rates.reads(raw[ix+step], u)).mean(axis=-2)
                     for step in base.STEPS], axis=2)


def fit(raw, positions):
    return [[np.column_stack([base.template(x) for x in method]) for method in op]
            for op in vectors(raw, positions)]


def read_grid(noise, late, rate):
    starts = np.stack((late[:, :-1], late[:, 1:]), axis=1)
    reverse = np.stack([[base.reversed_gaps(x) for x in row] for row in starts])
    choices = rates.spans(rate * np.stack((starts, reverse), axis=2), len(noise))
    ix, u = rates.spans(rate * late, len(noise))
    return choices, ix, u, rates.noise_norm(noise[ix], u)[:, :, None]


def local_reads(noise, signal, planted, ix, u):
    # The focal pulse follows its planted ordinal even in the unrelated stream.
    focal = (ix == planted[..., None]) | (ix == planted[..., None]+1)
    clean = np.stack((signal[ix], signal[ix]*focal))
    local = np.broadcast_to(noise[ix], (*clean.shape, 3)).copy()
    local[..., 0] += clean
    return rates.reads(local, u), clean


def render(noise, rate, times, arms, cells):
    """Fit once per stream and placement. Share each planted signal across reads."""
    early, late = times[0]
    background = early[:, None, :] + np.array([0, -17, 17])[:, None]
    train = rates.spans(rate * background, len(noise))
    grids = {q: read_grid(noise, late-q*SHIFT, rate) for q in sorted({j for _, j in cells})}

    def signals(schedule, masks):
        starts, marks = schedule
        for mask in masks:
            weights = None
            result = {}
            for p in sorted({i for i, _ in cells}):
                shifted = marks - p*SHIFT
                pos = np.floor(rate * shifted).astype(int)
                signal = rates.plant((starts, shifted), rate, mask, len(noise))
                raw = noise.copy()
                raw[:, 0] += signal
                if weights is None:
                    weights = fit(raw, train)
                for q, (choices, ix, u, _) in grids.items():
                    if (p, q) not in cells:
                        continue
                    windows = vectors(raw, choices)
                    reads, clean = local_reads(noise, signal, pos, ix, u)
                    full = rates.readout.unit(reads[:, :, 0])
                    both = np.stack([x.mean(axis=-2) for x in (full[..., :-1, :], full[..., 1:, :])],
                                    axis=-2)
                    np.testing.assert_allclose(both, windows[:, :, 0, ..., 0, :],
                                               atol=1e-12, rtol=1e-12)
                    result[p, q] = list(zip(weights, windows, strict=True)), (reads, clean)
            yield result

    empty = fit(noise, train)
    yield grids, {q: list(zip(empty, vectors(noise, g[0]), strict=True)) for q, g in grids.items()}
    yield from zip(*(signals(t, a) for t, a in zip(times, arms, strict=True)), strict=True)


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


def evaluate(rep, rate, times, arms, cells):
    noise = next(rates.readout.records(rep, rate))
    stream = render(noise, rate, times, arms, cells)
    grids, empty = next(stream)
    free = next(stream)
    votes = {cell: [decisions(empty[cell[1]], empty[cell[1]])] for cell in cells}
    draws = {cell: [] for cell in cells}

    def score(first, second):
        for cell in cells:
            votes[cell].extend(decisions(a[cell][0], b[cell][0])
                               for a, b in zip(first, second, strict=True))

    score(free, free)
    for moved in stream:
        for first, second in ((free, moved), (moved, free), (moved, moved)):
            score(first, second)
        for cell in cells:
            _, _, u, d = grids[cell[1]]
            draws[cell].append([[contribution(f[c][cell][0], free[c][cell][1], moved[c][cell][1], d, u)
                                 for c in (0, 1)] for f in (free, moved)])
    return np.mean(list(draws.values()), axis=(1, 2)), np.stack(list(votes.values()))


def record(rep):
    times = [base.schedule(rep, c) for c in (0, 1)]
    late = times[0][1]
    matches, counts, nearest, _, _ = matched.design(late)
    pairs = np.concatenate(matches[:2])
    gaps = nearest.ravel()[pairs]
    errors = abs(gaps[:, 0]-gaps[:, 1])
    if np.unique(pairs).size != pairs.size or np.any(errors > matched.LIMIT):
        raise ValueError("invalid matched pairs")
    contacts = []
    for offset in (0., SHIFT):
        edges = np.diff(np.floor(RATES[1]*(late-offset)), axis=1) == 3
        contacts.append(endpoints(edges).ravel()[pairs].sum(axis=0))
    np.testing.assert_array_equal(contacts[0], [len(pairs), 0])
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    low, first = evaluate(rep, RATES[0], times, arms, ((0, 0),))
    high, other = evaluate(rep, RATES[1], times, arms, COMMON if rep < FIRST else CROSS)
    scores = np.stack([matched.paired(low[0]-x, pairs) for x in high])
    if rep >= FIRST:
        np.testing.assert_allclose(scores[1]-scores[2], matched.paired(high[2]-high[1], pairs),
                                   atol=1e-12, rtol=1e-12)
    choices = np.concatenate((first, other))
    return scores, counts[:2].sum(axis=0), errors, choices[:, :, 0], choices[:, :, 1], contacts


def replay(records):
    rows, counts, *_ = zip(*records, strict=True)
    totals = np.sum(counts, axis=0)
    np.testing.assert_array_equal(totals, [720, 4451, 679])
    a, b = np.mean(rows, axis=0)
    listed, unrelated = np.stack([a, b, a-b]).T
    observed = np.stack([listed, listed-unrelated])
    np.testing.assert_allclose(observed, [[.0237232, -.0206744, .0443976],
                                          [.0266231, -.0209272, .0475504]], rtol=0, atol=1e-7)
    print("#5085 replay R W pairs", *totals)
    print("00 11 decrease listed", terms.fmt(observed[0]))
    print("00 11 decrease net", terms.fmt(observed[1]), flush=True)


def contrasts(scores):
    a, b, c, d = scores.swapaxes(0, 1)
    p0, p1, q0, q1 = a-c, b-d, a-b, c-d
    p, q = (p0+p1)/2, (q0+q1)/2
    diff, joint, interaction = p-q, a-d, p0-p1
    for x, y in ((diff, b-c), (diff, p0-q0), (diff, p1-q1),
                 (joint, p+q), (joint, p0+q1), (joint, q0+p1), (interaction, q0-q1)):
        np.testing.assert_allclose(x, y, atol=1e-12, rtol=1e-12)
    return {"00": a, "01": b, "10": c, "11": d, "P0": p0, "P1": p1, "Q0": q0, "Q1": q1,
            "P": p, "Q": q, "D": diff, "J": joint, "I": interaction}


def controls(votes, ties):
    # Average over records and draws within each placement as in terms.controls.
    arms = [[0]] + [rates.parent.listed(rule)+1 for rule in rates.parent.RULES]
    checks = []
    for j, name in enumerate(("10 Hz", "00", "01", "10", "11")):
        p = np.stack([votes[:, j][:, a].mean(axis=(0, 1)) for a in arms]) / (2*base.LATE)
        passed = all(base.neutral(m) for m in p.reshape(-1, 3, 3))
        print(name, "ties", int(ties[:, j].sum()), "control min max max abs training-step difference",
              terms.fmt([p.min(), p.max(), abs(base.lead(p)).max()]), passed)
        checks.append(passed)
    return all(checks)


def output(records):
    rows, counts, errors, votes, ties, contacts = zip(*records, strict=True)
    scores = contrasts(np.stack(rows))
    r, w, k = np.sum(counts, axis=0)
    print("R W pairs unmatched R W", r, w, k, r-k, w-k)
    for p, n in enumerate(np.sum(contacts, axis=0)):
        print("Plant", p, "touching a three-sample gap R W", *n)
    print("Runs without pairs", sum(len(x) == 0 for x in errors))
    if all(len(x) for x in errors):
        print("Mean and max absolute gap mismatch ms",
              terms.fmt([1000*np.mean([x.mean() for x in errors]),
                         1000*max(x.max() for x in errors)]))
    ok = controls(np.stack(votes), np.stack(ties))
    print("Run eligible R W pairs, P0 Q0 D each listed unrelated net")
    for i, count in enumerate(counts):
        row = []
        for key in ("P0", "Q0", "D"):
            x, u = scores[key][i]
            row.extend((x, u, x-u))
        print(FIRST+i, *count, terms.fmt(row))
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
    print("Primary D", matched.verdict(scores["D"], ok))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        replay(pool.map(record, range(REPLAY, REPLAY+N)))
        output(pool.map(record, range(FIRST, FIRST+N)))
