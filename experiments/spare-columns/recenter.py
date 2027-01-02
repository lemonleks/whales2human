"""Recheck the timing tolerance with median offsets on the original fitting hits."""

from pathlib import Path
import runpy

import numpy as np
import soundfile as sf

timing = runpy.run_path(str(Path(__file__).with_name("timing.py")))
cutoff = 32 * timing["RATE"]


def load(file):
    loc, valid = timing["load_times"](file)
    events = []
    with sf.SoundFile(timing["ROOT"] / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
        for col in (2, 3):
            f.seek(0)
            trace = np.concatenate(
                [b[:, col].copy() for b in f.blocks(blocksize=65536)]
            )
            events.append(timing["edges"](trace))
    return loc, valid, events


def shifts(k, start, anchors):
    return np.array([timing["predict"](k, start, pair) for pair in anchors])


def fit(data):
    vote = np.array(
        [[timing["peak"](k, t)[0] for t in events] for k, _, events in data[:2]]
    ).T
    medians = []
    for file, start, (k, _, events) in zip(timing["FILES"], timing["START"], data[:2]):
        k = k[k < cutoff]
        p = shifts(k, start, vote)
        keep = timing["joint"](k, events, p)
        offsets = [v + timing["errors"](k + v, t)[0] for v, t in zip(p, events)]
        medians.append([np.median(d[keep]) for d in offsets])
        print(
            file, "training rows, joint hits, medians", len(k), keep.sum(), *medians[-1]
        )
    return vote, np.array(medians).T


def distance(targets, events):
    cols = []
    for target, t in zip(targets, events):
        err, ok = timing["errors"](target, t)
        cols.append(np.where(ok, abs(err), np.inf))
    return np.maximum(*cols)


def compare(k, events, start, models, label):
    zero = distance([k, k], events)
    distances = []
    for anchors in models:
        target = k + shifts(k, start, anchors)
        distances.append(
            np.array([distance(target + d, events) for d in timing["DELAYS"]])
        )
    for radius in (128, 64, 32):
        result = []
        masks = []
        baseline = (zero <= radius).sum()
        for d in distances:
            hit = d <= radius
            masks.append(hit[0])
            n = hit[0].sum()
            best = hit[1:].sum(axis=1).max()
            passed = 2 * n >= len(k) and 20 * (n - max(baseline, best)) >= 3 * len(k)
            result.extend([n, best, passed])
        vote, median = masks
        print(
            label,
            len(k),
            radius,
            baseline,
            *result,
            (median & ~vote).sum(),
            (vote & ~median).sum(),
        )


if __name__ == "__main__":
    timing["check"]()
    data = [load(file) for file in timing["FILES"]]
    models = fit(data)
    print("vote anchors by column", models[0].tolist())
    print("file-list rows radius zero vote decoy pass median decoy pass gained lost")
    for i, (file, start, (loc, valid, events)) in enumerate(
        zip(timing["FILES"], timing["START"], data)
    ):
        far = valid[abs(valid[:, None] - loc).min(axis=1) > 2048]
        for name, k in (("location", loc), ("validated", valid), ("separated", far)):
            compare(
                k[k >= cutoff] if i < 2 else k, events, start, models, file + "-" + name
            )
