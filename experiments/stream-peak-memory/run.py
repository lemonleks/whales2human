"""Continuous synthetic five-pulse search. See plan.md for the frozen comparison."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import lfilter

RATE, F, HOPS = 16000, 4096, 128
OFFSETS = np.arange(4) * (F // 4)
DELAYS = (2, 0, 0, -2)
N = 137 * F
T = np.arange(-22, 23)
BELL = np.exp(-0.5 * (T / 3.5) ** 2)
FILTER = BELL * np.exp(2j * np.pi * 3300 / RATE * T)
READY = 425
NAMES = ("long", "two", "three", "five", "last")
ENDS = OFFSETS[:, None] + (8 + np.arange(HOPS)) * F


def stream(split, i):
    """One continuous background and two insertions with the same terminal pulses."""
    rng = np.random.default_rng([31670421, split, i])
    a = rng.uniform(0.10, 0.47)
    noise = lfilter([np.sqrt(1 - a*a)], [1., -a], rng.standard_normal((4, N)))
    pos, neg = noise.copy(), noise.copy()
    labels = rng.permutation(8)  # bits 2,1,0 = long, strong, clutter
    times = []
    for j, code in enumerate(labels):
        end = (16 + 16*j) * F + rng.integers(F)
        duration = rng.uniform(.80, 1.60) if code & 4 else rng.uniform(.41, .64)
        weights = rng.uniform(.8, 1.2, 4)
        if code & 4:
            weights *= [3, 3, 1, 1]
        offsets = np.rint(np.r_[0, weights.cumsum()] * duration * RATE / weights.sum()).astype(int)
        centers = end + offsets - offsets[-1]
        times.append(centers)
        freq = rng.uniform(2800, 3800)
        level = rng.uniform(1.7, 2.7) if code & 2 else rng.uniform(.75, 1.35)
        flip = rng.integers(2)

        def pulse(amp):
            return amp * BELL * np.cos(2*np.pi*freq/RATE*T + rng.uniform(0, 2*np.pi))

        for k, center in enumerate(centers):
            wave = pulse(level * rng.uniform(.85, 1.15))
            rival = pulse(2.2) if code & 1 else None
            for x, sign in [(pos, 1), (neg, -1 if k == flip else 1)]:
                for ch, delay in enumerate(DELAYS):
                    loc = center - sign*delay + T
                    x[ch, loc] += wave
                    if rival is not None:
                        x[ch, loc + 160] -= .55 * wave
                        x[ch, center + 48 + delay + T] += rival
        assert np.array_equal(pos[:, end-F+1:end+1], neg[:, end-F+1:end+1])
    return (pos, neg, noise), np.array(times), labels


def peaks(x):
    """Only these peak values and their availability times reach the readers."""
    aligned = np.zeros(x.shape[1])
    for row, d in zip(x, DELAYS):
        if d > 0:
            aligned[d:] += row[:-d]
        elif d < 0:
            aligned[:d] += row[-d:]
        else:
            aligned += row
    z = np.abs(np.convolve(aligned / 4, FILTER, mode="same"))
    loc = np.flatnonzero(maximum_filter1d(z, 801, mode="constant") == z)
    loc = loc[(loc >= READY-1) & (loc + READY <= len(z))]
    return loc + READY, z[loc]


def fifth(v):
    return np.partition(v, -5, axis=-1)[..., -5]


def readers(available, power):
    # Group once into short frames per phase, no timing labels used.
    groups = []
    for phase in OFFSETS:
        bins = (available - phase - 1) // F
        ok = (bins >= 0) & (bins < HOPS+7)
        b, mag = bins[ok], power[ok]
        dense = np.zeros((HOPS+7, max(5, np.bincount(b).max(initial=0))))
        _, first, count = np.unique(b, return_index=True, return_counts=True)
        dense[b, np.arange(len(b)) - np.repeat(first, count)] = mag
        short = np.sort(dense, axis=1)[:, -5:]
        all_frames = np.lib.stride_tricks.sliding_window_view(dense, 8, axis=0)
        scores = [fifth(all_frames.reshape(HOPS, -1))]
        for cap in (2, 3, 5):
            ring = np.lib.stride_tricks.sliding_window_view(short[:, -cap:], 8, axis=0)
            scores.append(fifth(ring.reshape(HOPS, -1)))
        scores.append(short[7:, 0])
        assert np.array_equal(scores[0], scores[3])
        groups.append(scores)
    return np.asarray(groups)


def generate(args):
    split, i, trace = args
    sounds, times, labels = stream(split, i)
    # Calibration sees only hard negatives.
    data = [peaks(x) for x in (sounds if split else [sounds[1]])]
    if trace is not None:
        arrays = {f"{k}{j}": v for j, pair in enumerate(data) for k, v in zip("tp", pair)}
        np.savez(trace / f"{split}-{i}.npz", times=times, labels=labels, **arrays)
    return np.stack([readers(*pair) for pair in data]), times, labels


def emit(raw):
    """Greedy refractory period on the decision clock, independently for every stream."""
    alarms = np.zeros_like(raw)
    free = np.zeros(raw.shape[:-1], dtype=int)
    for j in range(HOPS):
        fire = raw[..., j] & (j >= free)
        alarms[..., j] = fire
        free[fire] = j + 8
    return alarms


def calibrate(scores):
    # Maximum number of separated ticks is monotone as the cutoff falls.
    values = np.unique(scores[scores > 0])
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        if emit(scores >= values[mid]).sum() <= 512:
            hi = mid
        else:
            lo = mid + 1
    return values[lo] if lo < len(values) else np.nextafter(values.max(initial=0.), np.inf)


def metrics(scores, times, cuts):
    # scores = stream x view x phase x reader x decision time
    raw = scores >= cuts[None, None, None, :, None]
    fired = emit(raw)
    lag = ENDS[None, :, None, :] - times[:, None, :, -1, None]
    timely = (lag >= 0) & (lag < 2*F)
    def match(events):
        return (events[..., None, :] & timely[:, :, None, :, :]).any(axis=-1)
    hits, shadow = match(fired[:, 0]), match(fired[:, 1])
    good = hits & ~shadow
    alarm = fired[:, 1].sum(axis=-1)
    t = lag[:, :, None, :, :]
    first = np.where(fired[:, 0, :, :, None, :] & timely[:, :, None], t, N).min(axis=-1)
    assert np.array_equal(first < N, hits)
    extra = (t > first[..., None]) & (t < 8*F)
    duplicates = (extra & raw[:, 0, :, :, None, :]).sum(axis=-1)
    repeats = (extra & fired[:, 0, :, :, None, :]).sum(axis=-1)
    pre = match(scores[:, 0] >= cuts[0])
    # A frame belongs to (left, right] in availability coordinates.
    cells = (times[:, None, :, :] + READY - 1 - OFFSETS[None, :, None, None]) // F
    crowded = (cells[..., 2:] == cells[..., :-2]).any(axis=-1)
    return dict(hits=hits, shadow=shadow, good=good, alarm=alarm,
                positive=fired[:, 0].sum(axis=-1), blank=fired[:, 2].sum(axis=-1),
                first=first, duplicates=duplicates, repeats=repeats, pre=pre, crowded=crowded)


def interval(x, draws):
    means = x[draws].mean(axis=1)
    return np.round([x.mean(), *np.percentile(means, [2.5, 97.5])], 6).tolist()


def summarize(d, labels, cuts, used, folder):
    hits, good = d["hits"], d["good"]
    n = len(hits)
    draws = np.random.default_rng(31670422).integers(n, size=(10000, n))
    gain = (good[:, :, 0].astype(int) - good[:, :, 1]).mean(axis=(1, 2))
    cost = (d["alarm"][:, :, 0] - d["alarm"][:, :, 1]).mean(axis=1)
    result = dict(streams=n, opportunities=hits[:, :, 0].size,
                  gain=interval(gain, draws), excess_alarms=interval(cost, draws),
                  leave_one_out_gain=[])
    loo = (gain.sum() - gain) / (n - 1)
    result["leave_one_out_gain"] = np.round([loo.min(), loo.max()], 6).tolist()
    if result["gain"][1] > .05 and result["excess_alarms"][2] <= .20:
        result["verdict"] = "gain"
    elif result["gain"][2] < .05:
        result["verdict"] = "retire"
    else:
        result["verdict"] = "unresolved"
    h = n * 4 * HOPS * F / RATE / 3600
    for r, name in enumerate(NAMES):
        def total(key):
            return int(d[key][:, :, r].sum())
        v = d["first"][:, :, r]
        delay = v[v < N] * 1000. / RATE
        take = good[:, :, r]
        paired = hits[:, :, r]
        missing = d["pre"][:, :, 0] & ~d["pre"][:, :, r]
        result[name] = dict(
            cutoff=round(float(cuts[r]), 9), calibration=int(used[r]),
            hits=total("hits"), misses=take.size-total("hits"), good=total("good"),
            also_shadow=total("hits")-total("good"), shadow_hits=total("shadow"),
            negative_alarms=total("alarm"), negative_per_hour=round(total("alarm")/h, 3),
            noise_alarms=total("blank"), noise_per_hour=round(total("blank")/h, 3),
            unmatched=total("positive")-total("hits"),
            latency_ms=np.round(np.percentile(delay, [50, 90]), 3).tolist() if len(delay) else [],
            duplicates=total("duplicates"), repeats=total("repeats"),
            mixed_hit=int((paired.any(axis=1) & ~paired.all(axis=1)).sum()),
            mixed_good=int((take.any(axis=1) & ~take.all(axis=1)).sum()),
            long_only=int((good[:, :, 0] & ~take).sum()), reader_only=int((take & ~good[:, :, 0]).sum()),
            raw_lost=int(missing.sum()), raw_lost_crowded=int((missing & d["crowded"]).sum()))
    for flag, mask in [("crowded", d["crowded"]), ("other", ~d["crowded"])]:
        result[flag] = [int(mask.sum()), int((mask & d["pre"][:, :, 0]).sum())]
    strata = {"all": np.ones_like(good[:, :, 0])}
    for bit, pair in [(4, ("short", "long")), (2, ("weak", "strong")), (1, ("plain", "clutter"))]:
        for j, tag in enumerate(pair):
            strata[tag] = np.broadcast_to(((labels[:, None] & bit) > 0) == bool(j), strata["all"].shape)
    for i, phase in enumerate(OFFSETS):
        strata[str(phase)] = np.broadcast_to((np.arange(4) == i)[None, :, None], strata["all"].shape)
    with (folder / "counts.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["group", "reader", "n", "hits", "misses", "also_shadow", "good", "long_only", "reader_only"])
        for tag, mask in strata.items():
            for r, name in enumerate(NAMES):
                yes = hits[:, :, r] & mask
                ok = good[:, :, r] & mask
                writer.writerow([tag, name, mask.sum(), yes.sum(), mask.sum()-yes.sum(),
                                 yes.sum()-ok.sum(), ok.sum(), (good[:, :, 0] & mask & ~ok).sum(),
                                 (ok & ~good[:, :, 0]).sum()])
    return result


def tests():
    (x, y, noise), times, codes = stream(2, 0)
    cutoff = 35*F + 1024
    z = x.copy()
    z[:, cutoff:] = 1e4
    a, b = peaks(x)
    c, d = peaks(z)
    assert np.array_equal(a[a <= cutoff], c[c <= cutoff])
    assert np.array_equal(b[a <= cutoff], d[c <= cutoff])
    assert np.array_equal(readers(a, b)[1, :, 27], readers(c, d)[1, :, 27])
    assert not np.array_equal(x, y)
    assert np.array_equal(np.sort(codes), np.arange(8))
    # The fifth strongest spans three frames. The first contains three peaks.
    available = np.array([1, 600, F, F+50, 8*F, 8*F+1])
    values = np.array([1., 2., 3., 4., 5., 10.])
    assert list(readers(available, values)[0, :, 0]) == [1, 0, 1, 1, 0]
    assert readers(np.array([], dtype=int), np.array([])).sum() == 0
    x = np.zeros((2, HOPS), dtype=bool)
    x[1, [1, 2, 8, 9, 16, 17]] = True
    assert np.array_equal(np.where(emit(x)[1])[0], [1, 9, 17])
    # Only an endpoint at or after completion and strictly before the deadline counts.
    dummy = np.zeros((1, 3, 4, 5, HOPS))
    dummy[0, 0, 0, :, 8] = 1.
    for delta, expected in [(-1, False), (0, True), (2*F-1, True), (2*F, False)]:
        times[0, -1] = ENDS[0, 8] - delta
        result = metrics(dummy, times[None], np.ones(5))
        assert result["hits"][0, 0, 0, 0] == expected
    assert calibrate(np.ones((33, HOPS))) > 1.0
    print("OK: causal prefix, paired terminal samples, frame edges, empty, holdoff, deadline, tied cutoffs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--trace", type=Path, help="Optional directory for independent peak recount")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        tests()
        return
    if not args.out:
        parser.error("Supply --out DIRECTORY or --test")
    args.out.mkdir(exist_ok=True, parents=True)
    if args.trace:
        args.trace.mkdir(exist_ok=True, parents=True)

    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        def batch(split, n):
            jobs = ((split, i, args.trace) for i in range(n))
            return tuple(map(np.stack, zip(*pool.map(generate, jobs))))

        calibration = batch(0, 128)[0][:, 0]
        cuts = np.array([calibrate(calibration[:, :, i]) for i in range(len(NAMES))])
        used = emit(calibration >= cuts[None, None, :, None]).sum(axis=(0, 1, 3))
        assert (used <= 512).all()
        print("Calibration completed", cuts, used, flush=True)
        data, times, labels = batch(1, 256)
    details = metrics(data, times, cuts)
    summary = summarize(details, labels, cuts, used, args.out)
    text = json.dumps(summary, indent=2, sort_keys=True, allow_nan=False)
    (args.out / "summary.json").write_text(text+"\n", encoding="utf8")
    if args.trace:
        np.savez(args.trace / "decisions.npz", **details, cuts=cuts, times=times, labels=labels)
    print(text)


if __name__ == "__main__":
    main()
