"""Cross the sampling grid with the grid choosing pulse groups and score labels."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pulse-neighbors"))
from neighbors import N, base, parent, per_mark, readout, runs, spans, stages, terms, windows

RATES = (10, 12.5)
STARTS = (160, 256)


def masks(times, grid, rep, stream):
    """F and the 16 G draws by ordinal, shared between both renderings."""
    result = []
    for marks, start in zip(times, (0, base.EARLY), strict=True):
        keep = terms.protected(np.diff(np.floor(grid * marks), axis=1))
        seed = rep, int(2 * grid), stream
        moved = [[terms.choose(row, (*seed, draw, start+j))[1]
                  for j, row in enumerate(keep)] for draw in range(parent.DRAWS)]
        group = np.stack([keep, *moved])
        np.testing.assert_array_equal(group.sum(-1), np.broadcast_to(keep.sum(-1), group.shape[:2]))
        result.append(group)
    return list(zip(*result, strict=True))


def plant(times, rate, pair, length):
    """Only orientations come from the reference grid. Check physical D2 energy."""
    signal = np.zeros(length)
    for marks, keep in zip(times, pair, strict=True):
        at = rate * marks
        i = np.floor(at).astype(int)
        gaps = np.diff(i, axis=1)
        if gaps.min() < 3 or np.diff(readout.nearest(at), axis=1).min() < 3:
            raise ValueError("invalid pulse spacing")
        u = at - i
        a = .5 * np.where(keep, 1-u, u)
        b = .5 * np.where(keep, u, 1-u)
        signal[i], signal[i+1] = a, b
        width = int(120 * rate)
        rows = i[:, 0] // width
        if np.any(i[:, 0] % width < 2) or np.any(i[:, -1]+3 >= (rows+1)*width):
            raise ValueError("insufficient block padding")
        blocks = signal.reshape(-1, width)[rows]
        measured = (np.diff(blocks, n=2, axis=1)**2).sum(axis=1)
        isolated = (6*(a*a + b*b) - 8*a*b).sum(axis=1)
        cross = np.where(gaps == 3, 2*b[:, :-1]*a[:, 1:], 0.).sum(axis=1)
        np.testing.assert_allclose(measured, isolated + cross, rtol=1e-12, atol=1e-12)
    return signal


def reads(raw, u):
    """Eight raw positions to D2/I x linear/nearest x ... x 15."""
    u = u[..., None, None]
    out = []
    for d in (np.diff(raw, n=2, axis=-2), raw[..., 1:-1, :]):
        a, b = d[..., :-1, :], d[..., 1:, :]
        out.append([(1-u)*a + u*b, np.where(u >= .5, b, a)])
    return np.array(out).reshape(2, 2, *raw.shape[:-2], -1)


def noise_norm(raw, u):
    d = np.linalg.norm(reads(raw, u), axis=-1, keepdims=True)
    if not np.isfinite(d).all() or np.any(d <= 0):
        raise ValueError("invalid noise length")
    return d


def compare(early, free, moved, d, u):
    """Unshifted F-G for complete and single reads on each scale."""
    f, x = free
    g, y = moved
    ordinary = readout.unit(f) - readout.unit(g)
    fixed = f/d - g/d
    # Noise cancels on the fixed scale. Only the first axis carries pulses.
    direct = reads((x-y)[..., None], u) / d
    np.testing.assert_allclose(fixed[..., ::3], direct, rtol=1e-12, atol=1e-12)
    np.testing.assert_array_equal(fixed[..., 1::3], 0)
    np.testing.assert_array_equal(fixed[..., 2::3], 0)
    both = np.stack((ordinary, fixed), axis=2)
    return np.stack([stages.cross([w[:, :1] for w in weights], v)[:, 0]
                     for (weights, _), v in zip(early, both, strict=True)])


def cell(rate, rep, assignments, labels, *, origin=0.):
    # Translate both streams before planting and reading. Keep masks by ordinal.
    schedules = [tuple(block - origin for block in base.schedule(rep, c)) for c in (0, 1)]
    times = schedules[0]
    train, test, _ = readout.indices(*times, rate)
    inputs = rate, *times, train[0], test[:, :, :2]
    noise = next(readout.records(rep, rate))
    at = rate * times[1]
    ix, u = spans(at, len(noise))
    d = noise_norm(noise[ix], u)[:, :, None]

    def prepare(raw):
        ops = readout.operators(raw)
        return [parent.parts(op, *inputs) for op in ops], [terms.units(op, at) for op in ops], raw

    def signals(stream):
        schedule = schedules[stream]
        pos = np.floor(rate * schedule[1]).astype(int)
        focal = (ix == pos[..., None]) | (ix == pos[..., None]+1)
        for pair in assignments[stream]:
            signal = plant(schedule, rate, pair, len(noise))
            raw = noise.copy()
            raw[:, 0] += signal
            full = prepare(raw)
            clean = np.stack((signal[ix], signal[ix]*focal))
            local = np.broadcast_to(noise[ix], (*clean.shape, 3)).copy()
            local[..., 0] += clean
            v = reads(local, u)
            np.testing.assert_allclose(readout.unit(v[:, :, 0]), full[1], rtol=1e-12, atol=1e-12)
            yield full, (v, clean)

    empty = prepare(noise)
    arms = [terms.project(empty, empty, inputs)]
    streams = zip(signals(0), signals(1), strict=True)
    free = next(streams)
    arms.extend(terms.project(x, x, inputs) for x, _ in free)
    draws = []
    for moved in streams:
        for first, second in ((free, moved), (moved, free), (moved, moved)):
            arms.extend(terms.project(a[0], b[0], inputs) for a, b in zip(first, second, strict=True))
        draws.append([[compare(e[c][0][0], free[c][1], moved[c][1], d, u)
                       for c in (0, 1)] for e in (free, moved)])
    values, _, counts, ties = map(np.stack, zip(*arms))
    # Scale, subset (complete, single), filter, stream, fit, method, draw, block, mark.
    z = np.array(draws).transpose(5, 6, 3, 2, 1, 4, 0, 7, 8)
    np.testing.assert_allclose(z[0, 0], terms.changes(values), rtol=1e-12, atol=1e-12)
    if not np.isfinite(z).all():
        raise ValueError("nonfinite projection")
    h = (z[:, 0] - z[:, 1]).mean(axis=(3, 4, 5))
    # Repartition the very same projections without changing masks or refitting.
    summary = np.array([[per_mark(h, o, once)[..., 2] for o in labels] for once in (False, True)])
    return summary, counts, ties, z


def record(rep):
    assignments = [[masks(base.schedule(rep, stream), g, rep, stream) for stream in (0, 1)]
                   for g in RATES]
    labels = [a[0][0][1] for a in assignments]
    rows = [cell(f, rep, a, labels)[:3] for f in RATES for a in assignments]
    grids = [np.stack(x).reshape(2, 2, *x[0].shape) for x in zip(*rows, strict=True)]
    return *grids, np.stack(labels)


def decompose(y):
    """Record, rendering, placement grid, label grid, stream."""
    aa, ab = y[:, 0, 0, 0], y[:, 0, 1, 1]
    ba, bb = y[:, 1, 0, 0], y[:, 1, 1, 1]
    a, b = aa-ba, ab-bb
    rendering = (a+b)/2
    assignment = ((aa-ab) + (ba-bb))/2
    total = aa-bb
    common = y[:, 0, 0] - y[:, 1, 1]
    if np.isfinite(y).all():
        np.testing.assert_allclose(rendering + assignment, total, atol=1e-12, rtol=1e-12)
        np.testing.assert_allclose(rendering - assignment, ab-ba, atol=1e-12, rtol=1e-12)
    return {"T native": total, "A keep 10": a, "B keep 12.5": b,
            "R rendering": rendering, "M assignment": assignment,
            "R-M": rendering-assignment, "A-B interaction": a-b,
            "labels only held 10": common[:, 0], "labels only held 12.5": common[:, 1],
            "relabeling part": total-common.mean(axis=1)}


def direction(pair):
    listed, unrelated = pair.T
    if not np.isfinite(pair).all():
        return "missing"
    intervals = np.stack([base.interval(x) for x in (listed, listed-unrelated)])
    if np.all(intervals[:, 1] > 0):
        return "positive"
    if np.all(intervals[:, 2] < 0):
        return "negative"
    return "unresolved"


def verdict(total, a, b, controls):
    if not controls or "missing" in (total, a, b):
        return "inconclusive"
    if total == "positive":
        if a == b == "positive":
            return "supported"
        if "negative" in (a, b):
            return "contradicted"
    return "unresolved"


def replay(h, accuracy, total):
    # Published #4931 estimates in order 10 D2, 10 I, 12.5 D2, 12.5 I.
    native = np.stack([h[:, i, i, 0, i, :, :, 0] for i in range(2)])
    actual = native.mean(axis=1).transpose(1, 0, 2).reshape(2, 4)
    np.testing.assert_allclose(actual, [[.2460493, .0159436, -.0322673, .0033850],
                                        [.2696598, .0115267, -.0592309, .0028147]], atol=1e-7, rtol=0)
    np.testing.assert_allclose(accuracy, [1.0869344, .0826518, -.1721700, -.0951131],
                               atol=1e-6, rtol=0)
    listed, unrelated = total.mean(axis=0)
    np.testing.assert_allclose([listed, listed-unrelated], [.0544207, .0573601], atol=3e-7, rtol=0)
    print("#4931 replay and comment passed")


def show(name, pair, start=None):
    x, u = pair.T
    for suffix, values in (("listed", x), ("unrelated", u), ("net", x-u)):
        label = name + " " + suffix
        terms.show(label, values)
        if start is not None and suffix != "unrelated":
            runs(label, values, start)


def membership(labels):
    for name, mask in (("unique", labels), ("occurrences", windows(labels))):
        code = 2*mask[:, 0].astype(int) + mask[:, 1]
        print(name, "neither 12.5-only 10-only both", *np.bincount(code.ravel(), minlength=4))
    for g, o in zip(RATES, windows(labels).swapaxes(0, 1), strict=True):
        print(g, "windows missing O B", (~o.any(-1)).sum(), o.all(-1).sum())


def output(start, records):
    h, counts, ties, labels = map(np.stack, zip(*records, strict=True))
    print("Runs", start, "through", start+N-1)
    membership(labels)
    # H axes: record, rendering, assignment, counting rule, labels, scale, filter, stream.
    change = h[..., 1, :, :] - h[..., 0, :, :]
    y = change[..., 0, :] - change[..., 1, :]
    main = decompose(y[:, :, :, 0])
    controls, accuracy = [], []
    for i, f in enumerate(RATES):
        for j, g in enumerate(RATES):
            for op, name in enumerate(("D2", "I")):
                print("Hz", f, "assignment", g, name, "ties", ties[:, i, j, :, op].sum())
                votes = counts[:, i, j, :, op]
                controls.append(terms.controls(votes))
                groups = {r: votes[:, parent.listed(r)].mean(axis=1) for r in parent.RULES}
                gain = parent.contrasts(**groups)["V"][..., 0, 0].mean(axis=-1)*100/(2*base.LATE)
                terms.show("ordinary accuracy points", gain)
                if i == j:
                    accuracy.append(gain.mean())
                for k, scale in enumerate(("ordinary", "fixed")):
                    show(scale + " H", h[:, i, j, 0, j, k, op])
                show("change H", change[:, i, j, 0, j, op])
            for k, grid in enumerate(RATES):
                show("Y labels " + str(grid), y[:, i, j, 0, k])
    if start == STARTS[0]:
        replay(h, accuracy, main["T native"])
    print("Paired estimates and individual 95% intervals")
    for name, pair in main.items():
        show(name, pair, start if name in ("T native", "A keep 10", "B keep 12.5") else None)
    for name, pair in decompose(y[:, :, :, 1]).items():
        show(name + " once", pair)
    signs = [direction(main[k]) for k in ("T native", "A keep 10", "B keep 12.5")]
    print("T A B", *signs, "controls", all(controls))
    print("Exploratory" if start == STARTS[0] else "Primary", verdict(*signs, all(controls)))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        for first in STARTS:
            output(first, pool.map(record, range(first, first+N)))
