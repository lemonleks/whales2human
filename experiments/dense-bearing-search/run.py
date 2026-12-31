"""Four hidden bearings and dense trains. See plan.md for all scoring rules."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import lfilter

F, RATE, READY = 4096, 16000, 425
N, STEPS = 137 * F, 128
OFFSETS = np.arange(4) * (F // 4)
DELAYS = np.array([[2, 0, 0, -2], [-2, 0, 0, 2], [2, 0, -2, 0], [-2, 0, 2, 0]])
READERS = ("full", "three", "four", "five")
VIEWS = ("positive", "target_switched", "all_switched", "noise")
T = np.arange(-22, 23)
ENV = np.exp(-0.5 * (T / 3.5)**2)
KERNEL = ENV * np.exp(2j * np.pi * 3300 * T / RATE)


def stream(split, i):
    rng = np.random.default_rng([51883107, split, i])
    a = rng.uniform(.10, .47)
    noise = lfilter([np.sqrt(1-a*a)], [1., -a], rng.standard_normal((4, N)))
    views = [noise.copy() for _ in range(3)] + [noise]
    labels = rng.permutation(8)
    target = rng.integers(4, size=8)
    rival = np.full(8, -1)
    times = np.empty((8, 5), dtype=int)
    for j, label in enumerate(labels):
        last = (16 + 16*j) * F + rng.integers(F)
        if label & 2:
            rival[j] = target[j] ^ rng.integers(2, 4)
        for other, b in enumerate((target[j], rival[j])):
            if b == -1:
                continue
            end = last + (rng.integers(-1024, 1025) if other else 0)
            low, high = (704, 1216) if label & 4 else (1664, 2304)
            gaps = rng.integers(low, high + 1, size=4)
            centers = end - np.r_[0, gaps.cumsum()][::-1]
            if other:
                assert centers[0] < times[j, -1] and centers[-1] > times[j, 0]
            else:
                times[j] = centers
            freq = rng.uniform(2800, 3800)
            amp = rng.uniform(1.7, 2.7) + (label & 1)
            flip = rng.integers(2)
            for k, s in enumerate(centers):
                level = amp * rng.uniform(.85, 1.15)
                phase = rng.uniform(0, 2*np.pi)
                pulse = level * ENV * np.cos(2*np.pi * freq * T / RATE + phase)
                for v in range(3):
                    swap = (k == flip) and (v == 2 or (v == 1 and not other))
                    for ch, delay in enumerate(DELAYS[b ^ int(swap)]):
                        views[v][ch, s - delay + T] += pulse
    return views, dict(times=times, labels=labels, target=target, rival=rival)


def peaks(x, bearing):
    beam = np.zeros(x.shape[1])
    for row, d in zip(x, DELAYS[bearing]):
        if d > 0:
            beam[d:] += row[:-d]
        elif d < 0:
            beam[:d] += row[-d:]
        else:
            beam += row
    z = np.abs(np.convolve(beam / 4, KERNEL, mode="same"))
    loc = np.flatnonzero(z == maximum_filter1d(z, 801, mode="constant"))
    loc = loc[(loc >= READY - 1) & (loc + READY <= len(z))]
    return loc + READY, z[loc]


def rank(t, p):
    """Score one bearing on every grid. A peak at a frame end is already usable."""
    result = np.empty((4, STEPS, len(READERS)))
    for g, offset in enumerate(OFFSETS):
        edges = np.searchsorted(t, offset + np.arange(STEPS + 8)*F, side="right")
        size = np.diff(edges)
        rows = np.repeat(np.arange(len(size)), size)
        col = np.arange(edges[0], edges[-1]) - edges[rows]
        frame = np.zeros((len(size), max(5, size.max())))
        frame[rows, col] = p[edges[0]:edges[-1]]
        best = np.sort(frame, axis=1)
        for r, kept in enumerate((frame, best[:, -3:], best[:, -4:], best[:, -5:])):
            windows = np.lib.stride_tricks.sliding_window_view(kept, 8, axis=0)
            result[g, :, r] = np.partition(windows.reshape(STEPS, -1), -5, axis=-1)[:, -5]
    assert np.array_equal(result[..., 0], result[..., 3])
    assert np.all(result[..., 1] <= result[..., 2]) and np.all(result[..., 2] <= result[..., 0])
    return result


def simulate(job):
    split, i, trace = job
    views, truth = stream(split, i)
    if split == 0:
        views = [views[2]]
    data = np.empty((len(views), 4, STEPS, 4, len(READERS)))
    saved = {}
    for v, x in enumerate(views):
        for b in range(4):
            t, p = peaks(x, b)
            data[v, :, :, b] = rank(t, p)
            if trace:
                saved[f"t{v}_{b}"], saved[f"p{v}_{b}"] = t, p
    if trace:
        np.savez(trace / f"{split}-{i}.npz", **truth, **saved)
    return data, truth


def holdoff(raw):
    """Single global emission clock per reader, time on the penultimate axis."""
    ready = np.zeros(raw.shape[:-2] + raw.shape[-1:], dtype=int)
    fired = np.zeros_like(raw)
    for j in range(STEPS):
        yes = raw[..., j, :] & (j >= ready)
        fired[..., j, :] = yes
        ready[yes] = j + 8
    return fired


def fit(maxima):
    values = np.unique(maxima[maxima > 0])
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if holdoff((maxima >= values[mid])[..., None]).sum() <= 512:
            hi = mid
        else:
            lo = mid + 1
    return values[lo] if lo < len(values) else np.nextafter(values.max(initial=0.), np.inf)


def measure(data, truth, cuts):
    # Axes of data are stream, view, grid, tick, bearing, reader.
    n = len(data)
    end = truth["times"][:, None, :, -1]
    target = truth["target"][:, None, :, None]
    rival = truth["rival"][:, None, :, None]
    offset = OFFSETS[None, :, None]
    first = (end - offset + F - 1) // F - 8
    assert first.min() >= 0 and first.max() + 1 < STEPS
    ix = first[..., None] + np.arange(8)
    delay = (8 + ix)*F + offset[..., None] - end[..., None]
    assert (delay[..., :2] >= 0).all() and (delay[..., :2] < 2*F).all()
    i = np.arange(n)[:, None, None, None]
    g = np.arange(4)[None, :, None, None]
    w = ix[..., :2]
    maximum = data.max(axis=-2)
    winner = data.argmax(axis=-2)
    raw = maximum >= cuts
    fired = holdoff(raw)
    emitted = np.where(fired, winner, -1)
    pos = emitted[i, 0, g, w]
    neg = emitted[i, 1, g, w]
    on_target = pos == target[..., None]
    hits = on_target.any(axis=3)
    shadow = (neg == target[..., None]).any(axis=3)
    which = pos.max(axis=3)
    other = (which >= 0) & ~hits
    hit_delay = np.where(on_target, delay[..., :2, None], N).min(axis=3)
    late = (ix < STEPS)[..., None] & (delay[..., None] > hit_delay[..., None, :])
    safe = np.minimum(ix, STEPS-1)
    # At the full cutoff, compare all emitted times and bearings, even outside windows.
    common = np.where(holdoff(maximum >= cuts[0]), winner, -1)
    different = common != common[..., :1]
    # Use labels only here, after all scores, maxima, emissions and thresholds exist.
    true_raw = (data[i, 0, g, w, target] >= cuts[0]).any(axis=3)
    wins = ((winner[i, 0, g, w] == target[..., None])
            & (maximum[i, 0, g, w] >= cuts[0])).any(axis=3)
    frame = (truth["times"][:, None] + READY-1 - offset[..., None]) // F
    crowded = (frame[..., 3:] == frame[..., :-3]).any(axis=3)
    assert np.array_equal(emitted[..., 0], emitted[..., 3])
    assert not different[..., 3].any()
    assert (wins <= true_raw).all()
    return dict(hits=hits, good=hits & ~shadow, shadow=shadow, other=other,
                rival_win=other & (which == rival), silent=which < 0, delay=hit_delay,
                extra=(late & raw[i, 0, g, safe]).sum(axis=3),
                observed=late.sum(axis=3), repeats=(late & fired[i, 0, g, safe]).sum(axis=3),
                alarms=fired.sum(axis=3), different=different.sum(axis=3),
                true_raw=true_raw, storage=true_raw[..., :1] & ~true_raw,
                selection=true_raw & ~wins, crowded=crowded, which=which)


def groups(labels):
    codes = np.broadcast_to(labels[:, None], (len(labels), 4, 8))
    yield "all", np.ones_like(codes, dtype=bool)
    for b, name in enumerate(("spaced_solo", "spaced_overlap", "dense_solo", "dense_overlap")):
        yield name, codes // 2 == b
    for b, name in enumerate(("moderate", "louder")):
        yield name, codes % 2 == b
        yield "dense_overlap_" + name, codes == 6+b
    for g, offset in enumerate(OFFSETS):
        yield str(offset), np.broadcast_to(np.arange(4)[None, :, None] == g, codes.shape)


def summarize(d, truth, cuts, used, folder):
    masks = dict(groups(truth["labels"]))
    primary = masks["dense_overlap"]
    n = len(primary)
    assert np.all(primary.sum(axis=(1, 2)) == 8)
    assert not d["repeats"].any()
    good = d["good"]
    gain = ((good[..., 0].astype(int) - good[..., 1]) * primary).sum(axis=(1, 2)) / 8
    excess = (d["alarms"][:, 2, :, 1] - d["alarms"][:, 2, :, 0]).mean(axis=1)
    draws = np.random.default_rng(51883108).integers(n, size=(10000, n))

    def interval(x):
        return [float(x.mean()), *np.percentile(x[draws].mean(axis=1), [2.5, 97.5]).tolist()]

    delta, cost = interval(gain), interval(excess)
    loo = (gain.sum() - gain) / (n-1)
    verdict = "unresolved"
    if delta[1] > .02:
        verdict = "material loss"
    elif delta[2] < .02 and cost[2] <= .20:
        verdict = "adequate here"
    result = dict(streams=n, gain=delta, excess_alarms=cost, verdict=verdict,
                  leave_one_out=[float(loo.min()), float(loo.max())])
    rows = []
    for r, name in enumerate(READERS):
        hits = d["hits"][..., r]
        mixed = hits.any(axis=1) != hits.all(axis=1)
        result[name] = dict(cutoff=round(float(cuts[r]), 9), calibration=int(used[r]),
                            mixed_hits=int(mixed.sum()),
                            mixed_dense_overlap=int((mixed & primary[:, 0]).sum()),
                            alarms=dict(zip(VIEWS, d["alarms"][..., r].sum((0, 2)).tolist())),
                            changed_ticks=dict(zip(VIEWS, d["different"][..., r].sum((0, 2)).tolist())))
        for label, mask in masks.items():
            row = dict(group=label, reader=name, n=int(mask.sum()))
            for key in ("hits", "good", "shadow", "other", "rival_win", "silent",
                        "extra", "observed", "repeats", "true_raw", "storage", "selection"):
                row[key] = int(d[key][..., r][mask].sum())
            assert row["hits"] + row["other"] + row["silent"] == row["n"]
            row["full_only"] = int((mask & good[..., 0] & ~good[..., r]).sum())
            row["reader_only"] = int((mask & ~good[..., 0] & good[..., r]).sum())
            packed = mask & d["crowded"]
            row["packed"] = int(packed.sum())
            row["packed_full_raw"] = int((packed & d["true_raw"][..., 0]).sum())
            row["packed_lost"] = int((packed & d["storage"][..., r]).sum())
            delay = d["delay"][..., r][mask & hits] * 1000 / RATE
            row["median_ms"], row["p90_ms"] = (
                np.percentile(delay, [50, 90]).round(3).tolist() if len(delay) else ("", ""))
            rows.append(row)
    with (folder / "counts.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return result


def tests():
    sounds, truth = stream(2, 0)
    assert np.array_equal(np.sort(truth["labels"]), np.arange(8))
    for j, label in enumerate(truth["labels"]):
        start = truth["times"][j, -1] - 3*F
        section = np.s_[:, start:start + 4*F]
        assert not np.array_equal(sounds[0][section], sounds[1][section])
        assert np.array_equal(sounds[1][section], sounds[2][section]) == (not (label & 2))
    cutoff = 34*F + 2048
    disturbed = sounds[0].copy()
    disturbed[:, cutoff:] = 1e4
    for b in range(4):
        t, p = peaks(sounds[0], b)
        u, q = peaks(disturbed, b)
        assert np.array_equal(t[t <= cutoff], u[u <= cutoff])
        assert np.array_equal(p[t <= cutoff], q[u <= cutoff])
        assert np.array_equal(rank(t, p)[2, :27], rank(u, q)[2, :27])
        # A noiseless train on each possible bearing must win its own beam.
        clean = np.zeros((4, 137*F))
        for s in 6*F + np.arange(5)*1024:
            for c, shift in enumerate(DELAYS[b]):
                clean[c, s - shift + T] = KERNEL.real
        assert np.argmax([rank(*peaks(clean, k))[0, 0, 0] for k in range(4)]) == b
    t = np.array([1, 801, 1601, F, 8*F, 8*F+1])
    assert rank(t, np.arange(1., 7))[0, 0].tolist() == [1, 0, 1, 1]
    assert rank(np.arange(1, 6)*800, np.ones(5))[0, 0].tolist() == [1, 0, 0, 1]
    assert not rank(np.array([], int), np.array([])).any()
    # One tick before, both endpoints, one too late. A rival cannot count as the target.
    sample = {k: v[None].copy() for k, v in truth.items()}
    sample["target"][0, 0] = 1
    sample["rival"][0, 0] = 2
    dummy = np.zeros((1, 4, 4, STEPS, 4, 4))
    dummy[0, 0, 0, 8, 1] = 1
    for lag, expected in ((-1, False), (0, True), (2*F-1, True), (2*F, False)):
        sample["times"][0, 0, -1] = 16*F - lag
        assert measure(dummy, sample, np.ones(4))["good"][0, 0, 0, 0] == expected
    sample["times"][0, 0, -1] = 16*F
    dummy[0, 1, 0, 8, 2] = 1
    assert measure(dummy, sample, np.ones(4))["good"][0, 0, 0].all()
    dummy[0, 1, 0, 8, 1] = 1
    assert not measure(dummy, sample, np.ones(4))["good"][0, 0, 0].any()
    dummy[0, 0, 0, 8, 2] = 2
    assert measure(dummy, sample, np.ones(4))["rival_win"][0, 0, 0].all()
    raw = np.zeros((STEPS, 1), dtype=bool)
    raw[[2, 3, 9, 10]] = True
    assert np.flatnonzero(holdoff(raw)).tolist() == [2, 10]
    assert fit(np.ones((33, STEPS))) > 1
    print("OK. Four bearings, future suffix, matched interventions, frame limits, deadline,"
          " ties, alarm separation, rival and switched controls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        tests()
        return
    if not args.out:
        parser.error("Supply --out DIRECTORY or --test")
    for path in (args.out, args.trace):
        if path:
            path.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        def batch(split, n):
            jobs = ((split, i, args.trace) for i in range(n))
            data, meta = zip(*pool.map(simulate, jobs))
            return np.stack(data), {k: np.stack([m[k] for m in meta]) for k in meta[0]}

        cal = batch(0, 128)[0][:, 0].max(axis=-2)
        cuts = np.array([fit(cal[..., r]) for r in range(4)])
        used = holdoff(cal >= cuts).sum(axis=(0, 1, 2))
        assert (used <= 512).all() and cuts[0] == cuts[3]
        print("Frozen thresholds", cuts, "calibration alarms", used, flush=True)
        scores, truth = batch(1, 256)
    d = measure(scores, truth, cuts)
    summary = summarize(d, truth, cuts, used, args.out)
    if args.trace:
        np.savez(args.trace / "decisions.npz", cuts=cuts, **truth, **d)
    text = json.dumps(summary, sort_keys=True, indent=2, allow_nan=False)
    (args.out / "summary.json").write_text(text + "\n", encoding="utf8")
    print(text)


if __name__ == "__main__":
    main()
