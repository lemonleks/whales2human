"""Independent recount from the peak traces. No generator or detector imports."""
import argparse
import json
from pathlib import Path

import numpy as np

F = 4096
PHASE = np.arange(4) * (F // 4)
TICK = PHASE[:, None] + F * np.arange(8, 136)
NAMES = ("long", "two", "three", "five", "last")


def scores(t, p):
    """Rank peaks within frames by sorting, then sort the pooled frames separately."""
    assert t.ndim == 1 and p.shape == t.shape and np.all(np.diff(t) >= 0)
    assert np.isfinite(p).all() and (p >= 0).all()
    result = np.zeros((5, 4, 128))
    for h, phase in enumerate(PHASE):
        group = (t.astype(np.int64) - phase - 1) // F
        use = (group >= 0) & (group < 135)
        row = group[use]
        counts = np.bincount(row, minlength=135)
        frame = np.zeros((135, max(5, counts.max())))
        rank = np.arange(len(row)) - (counts.cumsum() - counts)[row]
        frame[row, rank] = p[use]
        frame.sort(axis=1)
        for j, k in enumerate((frame.shape[1], 2, 3, 5)):
            w = np.lib.stride_tricks.sliding_window_view(frame[:, -k:], 8, axis=0)
            result[j, h] = np.sort(w.reshape(128, -1), axis=1)[:, -5]
        result[-1, h] = frame[7:, -5]
    assert np.array_equal(result[0], result[3])
    assert (result[1] <= result[2]).all() and (result[2] <= result[0]).all()
    return result


def emit(raw):
    a = raw.copy()
    for j in range(127):
        a[..., j + 1:j + 8] &= ~a[..., j:j + 1]
    return a


def cutoff(values):
    # Earliest-first packs the maximum number of separated ticks, so count is monotone.
    levels = np.unique(values[values > 0])
    levels = np.append(levels, np.nextafter(levels[-1], np.inf))
    lo, hi = -1, len(levels) - 1
    def alarms(i):
        return int(emit(values >= levels[i]).sum())

    while hi - lo > 1:
        mid = (hi + lo) // 2
        if alarms(mid) <= 512:
            hi = mid
        else:
            lo = mid
    assert alarms(hi) <= 512 and (lo == -1 or alarms(lo) > 512)
    return levels[hi], alarms(hi), alarms(lo) if lo >= 0 else None


def read(root, split, n):
    x, centers, labels = [], [], []
    for i in range(n):
        with np.load(root / f"{split}-{i}.npz", allow_pickle=False) as trace:
            x.append([scores(trace[f"t{j}"], trace[f"p{j}"]) for j in range(3 if split else 1)])
            if split:
                centers.append(trace["times"])
                labels.append(trace["labels"])
    return np.moveaxis(np.array(x), 0, 2), np.array(centers), np.array(labels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="Directory produced by run.py --trace")
    root = parser.parse_args().trace
    ref = json.loads(Path(__file__).with_name("summary.json").read_text(encoding="utf8"))
    cal = read(root, 0, 128)[0][0]
    fits = [cutoff(v) for v in cal]
    for name, (threshold, actual, prior) in zip(NAMES, fits):
        assert ref[name]["cutoff"] == round(float(threshold), 9)
        assert ref[name]["calibration"] == actual
        print(name, "cutoff", float(threshold), "cal alarms", actual, "next lower", prior, flush=True)
    x, centers, labels = read(root, 1, 256)
    assert centers.shape == (256, 8, 5) and (np.sort(labels, axis=1) == np.arange(8)).all()
    assert (np.diff(centers[:, :, -1], axis=1) > 8 * F).all()
    delay = TICK[None, :, None, :] - centers[:, None, :, -1, None]
    valid = (delay >= 0) & (delay < 2 * F)
    assert (valid.sum(axis=-1) == 2).all()
    coverage = ((delay >= 0) & (delay < 8 * F)).sum(-1)
    print("fewer than eight ticks through the repeat window", (coverage < 8).sum())
    per = {}
    for j, name in enumerate(NAMES):
        raw = x[:, j] >= fits[j][0]
        alerts = emit(raw)
        good, bad = [(valid & a[:, :, None, :]).any(-1) for a in alerts[:2]]
        first = np.where(valid & alerts[0, :, :, None, :], delay, 10 * F).min(-1)
        extra = (delay > first[..., None]) & (delay < 8 * F)
        unique = good & ~bad
        per[name] = unique, alerts[1].sum(axis=(1, 2)) / 4
        check = dict(hits=good.sum(), misses=good.size - good.sum(), shadow_hits=bad.sum(),
                     also_shadow=(bad & good).sum(), good=unique.sum(),
                     negative_alarms=alerts[1].sum(), noise_alarms=alerts[2].sum(),
                     unmatched=alerts[0].sum() - good.sum(),
                     duplicates=(extra & raw[0, :, :, None, :]).sum(),
                     repeats=(extra & alerts[0, :, :, None, :]).sum(),
                     mixed_hit=(good.any(1) != good.all(1)).sum(),
                     mixed_good=(unique.any(1) != unique.all(1)).sum(),
                     latency_ms=np.round(np.percentile(first[good], (50, 90)) / 16, 3).tolist())
        for key, value in check.items():
            assert value == ref[name][key], (name, key, value)
        print(name, "timely, paired successes", good.sum(), unique.sum(),
              "before 425 samples", (first < 425).sum(), ((first < 425) & unique).sum(),
              "extra raw / available", check["duplicates"], extra.sum())

    long, two = per["long"][0], per["two"][0]
    delta = long.astype(int) - two.astype(int)
    assert (delta > 0).sum() == ref["two"]["long_only"]
    assert (delta < 0).sum() == ref["two"]["reader_only"]
    print("paired wins/losses", (delta > 0).sum(), (delta < 0).sum())
    ids = np.random.default_rng(31670422).integers(256, size=(10000, 256))
    for name, value in (("gain", delta.mean((1, 2))), ("excess_alarms", per["long"][1] - per["two"][1])):
        ci = np.percentile(value[ids].mean(1), (2.5, 97.5))
        assert np.round([value.mean(), *ci], 6).tolist() == ref[name]
        print(name, value.mean(), ci)

    frames = (centers[:, None] + 424 - PHASE[None, :, None, None]) // F
    crowded = (frames[..., 2:] == frames[..., :-2]).any(-1)
    rawhit = [(valid & (a[:, :, None, :] >= fits[0][0])).any(-1) for a in x[0, :3]]
    for j in (1, 2):
        lost = rawhit[0] & ~rawhit[j]
        assert lost.sum() == ref[NAMES[j]]["raw_lost"]
        assert (lost & crowded).sum() == ref[NAMES[j]]["raw_lost_crowded"]
        print(NAMES[j], "same-cutoff timely raw losses", lost.sum(), "of", rawhit[0].sum(),
              "crowded losses", (lost & crowded).sum(), "of", (rawhit[0] & crowded).sum(),
              "total crowded", crowded.sum())

    # Compare all decision ticks, including out-of-window ticks.
    for z, name in ((cal[None], "calibration"), (x, "test")):
        left, right = z[:, 0] >= fits[0][0], z[:, 2] >= fits[2][0]
        assert np.array_equal(left, right)
        for label, difference in (("score", z[:, 0] != z[:, 2]), ("mask", left != right),
                                  ("emitted", emit(left) != emit(right))):
            print(name, label, "diff long vs 3", difference.sum((1, 2, 3)), "of", difference[0].size)
    # Inspect the two examples from the report using zero-based stream, phase and event.
    for i, h, j in ((3, 3, 0), (208, 2, 0)):
        assert rawhit[0][i, h, j] and not rawhit[1][i, h, j]
        print("case", i, h, j, "centers", centers[i, j])
        for q in (0, h):
            jj = np.flatnonzero(valid[i, q, j])
            print("phase", PHASE[q], "frames", frames[i, q, j], "timely ticks", TICK[q, jj],
                  "long scores", x[0, 0, i, q, jj], "two", x[0, 1, i, q, jj],
                  "paired success long/two", int(long[i, q, j]), int(two[i, q, j]))
        with np.load(root / f"1-{i}.npz", allow_pickle=False) as z:
            t, p = z["t0"], z["p0"]
            t1 = TICK[h, valid[i, h, j]][0]
            above = (p >= fits[0][0]) & (t > t1 - 8 * F) & (t <= t1)
            print("peaks before first timely tick (sample, frame, magnitude)",
                  [(int(a) - 425, int(a - PHASE[h] - 1) // F, float(b)) for a, b in zip(t[above], p[above])])
    print("OK, recount agrees with the reported decisions and intervals")


if __name__ == "__main__":
    main()
