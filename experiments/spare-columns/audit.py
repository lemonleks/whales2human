"""Run the timing, direction and adjacent-event checks. See plan.md."""

from itertools import product
from pathlib import Path
import csv
import runpy
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

direction = runpy.run_path(str(Path(__file__).with_name("direction.py")))
timing = direction["m"]
R = timing["RATE"]
FILES = timing["FILES"]
ROOT = timing["ROOT"]
predict = timing["predict"]
joint = timing["joint"]
votes = timing["votes"]
winners = timing["winners"]
num = direction["num"]


def challenge(data, models):
    corners = []
    for ch in range(2):
        bounds = []
        for file, (k, _, c) in zip(FILES[:2], data[:2]):
            opts = winners(votes(k[k < 32 * R], c[ch]))
            print(file, ch + 2, "ties lo hi", len(opts), min(opts), max(opts))
            bounds.append((opts.min(), opts.max()))
        corners.append(list(product(*bounds)))
    full = np.zeros((2, 15361), int)
    fitted = 0
    for i, (k, _, c) in enumerate(data):
        if i < 2:
            k = k[k >= 32 * R]
        here = []
        s = timing["START"][i]
        for j, t in enumerate(c):
            opt = winners(votes(k, t))
            here.append(min(opt, key=lambda x: (abs(x), x)))
            full[j] += votes(k, t, True)
        fitted += joint(k, c, [predict(k, s, m) for m in models]).sum()
        print(FILES[i], "oracle", *here, "joint", joint(k, c, here).sum())
        stats = []
        for a, b in product(*corners):
            p = [predict(k, s, m) for m in (a, b)]
            h = [
                joint(k, c, [x + added for x in p]).sum() for added in timing["DELAYS"]
            ]
            rival = max(joint(k, c, [0, 0]).sum(), *h[1:])
            stats.append([h[0], (h[0] - rival) / len(k)])
        print(
            "corners hits min max, worst margin",
            num(
                [
                    min(x for x, y in stats),
                    max(x for x, y in stats),
                    min(y for x, y in stats),
                ]
            ),
        )
    print("pooled line, single-column ceilings", fitted, *full.max(axis=1))


def challenge_ties(data):
    """Evaluate every tied training fit at both timing tolerances."""
    models = []
    for ch in (0, 1):
        choices = [winners(votes(k[k < 32 * R], c[ch])) for k, _, c in data[:2]]
        models.append(np.array(list(product(*choices)), dtype=np.int64).T[:, :, None])

    for source, radius in ((0, 128), (0, 64), (1, 128)):
        passed = np.ones((models[0].shape[1], models[1].shape[1]), dtype=bool)
        for i, (loc, valid, events) in enumerate(data):
            k = (loc, valid)[source]
            if i < 2:
                k = k[k >= 32 * R]
            targets = [k + predict(k, timing["START"][i], m) for m in models]

            def hits(points):
                columns = []
                for target, t in zip(points, events):
                    err, ok = timing["errors"](target, t)
                    columns.append((ok & (abs(err) <= radius)).astype(np.float32))
                # Exact integer counts: only 0s and 1s, at most 928 terms.
                return (columns[0] @ columns[1].T).astype(np.int32)

            observed = hits(targets)
            best = hits([k[None, :], k[None, :]])
            for offset in timing["DELAYS"][1:]:
                best = np.maximum(best, hits([u + offset for u in targets]))
            gap = observed - best
            passed &= (2 * observed >= len(k)) & (20 * gap >= 3 * len(k))
            print(
                ("loc", "validated")[source],
                radius,
                FILES[i],
                len(k),
                "hits min max",
                observed.min(),
                observed.max(),
                "min margin count",
                gap.min(),
            )
        print("pass all three", passed.sum(), "of", passed.size)


def normalized(x):
    y = x - x.mean(axis=-1, keepdims=True)
    norm = np.linalg.norm(y, axis=-1, keepdims=True)
    assert np.all(norm > 0)
    return y / norm


def compare(x, k, centers, neighbor):
    out = []
    for batch in np.array_split(np.arange(len(k)), max(1, len(k) // 24)):
        start = k[batch]
        template = normalized(x[0, start[:, None] + np.arange(256)])
        peak = []
        for ch in (1, 2):
            t = centers[ch - 1, neighbor[batch]]
            z = x[ch, t[:, None] + np.arange(-160, 416)]
            windows = np.lib.stride_tricks.sliding_window_view(z, 256, axis=1)
            scores = np.einsum("ij,ikj->ik", template, normalized(windows))
            peak.append(abs(scores).max(axis=1))
        out.append(np.minimum(*peak))
    return np.concatenate(out)


def grouped(rows, named):
    groups = {}
    for i, o in enumerate(rows):
        if named and not (
            o["final_ID"] in ("Ali", "Daren") and float(o["optical_subset"]) == 1
        ):
            continue
        key = (o["scene_id"], o["final_ID"], int(float(o["track"]))) if named else "all"
        groups.setdefault(key, []).append(i)
    return [np.array(group) for group in groups.values() if len(group) > 1]


def waves(d, origin, file, models, coef, table):
    k = d["k"]
    keep = d["hit"] & ((file == FILES[2]) | (k >= 32 * R))
    centers = np.array([k + predict(k, origin, m) for m in models])
    complete = (
        (k + 256 <= 24714720)
        & (centers.min(0) >= 160)
        & (centers.max(0) + 416 <= 24714720)
    )
    print(file, "excluded", sum(keep & ~complete))
    assert complete[keep].all()
    order = np.flatnonzero(keep)[np.argsort(k[keep])]
    rows = [table[j - 1] for j in d["idx"][order]]
    x = np.empty((3, 24714720))
    with sf.SoundFile(ROOT / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
        cursor = 0
        for z in f.blocks(blocksize=65536):
            x[:, cursor : cursor + len(z)] = z[:, [0, 2, 3]].T
            cursor += len(z)
    for y in x:
        y[:] = sosfiltfilt(butter(4, 3000, "highpass", fs=R, output="sos"), y)
    for named in (False, True):
        groups = grouped(rows, named)
        if not groups:
            continue
        ix = order[np.concatenate(groups)]
        edges = np.cumsum([0] + [len(g) for g in groups])
        sets = [np.arange(a, b) for a, b in zip(edges, edges[1:])]
        indices = [
            np.concatenate([np.roll(g, step) for g in sets]) for step in (0, 1, -1)
        ]
        scores = [compare(x, k[ix], centers[:, ix], q) for q in indices]
        print(
            file,
            "named",
            int(named),
            "n groups",
            len(ix),
            len(groups),
            "median scores",
            num([np.median(s) for s in scores]),
        )
        strict = []
        for q, s in zip(indices[1:], scores[1:]):
            diff = scores[0] - s
            win = diff > 1e-10
            rate = win + 0.5 * (abs(diff) <= 1e-10)
            close = abs(k[ix] - k[ix[q]]) < 2048
            print(
                "wins, rate, median difference",
                num([rate.sum(), rate.mean(), np.median(diff)]),
                "near and nonwins",
                sum(close),
                sum(close & ~win),
            )
            strict.append(win)
        print("beats both", sum(strict[0] & strict[1]))
        if named:
            fitted = direction["feature"](d["x"][ix]) @ coef
            print(
                "named lag MAE original previous next",
                num([np.mean(abs(fitted - d["y"][ix[q], 0])) for q in indices]),
            )


if __name__ == "__main__":
    data, models = timing["measure"]()
    challenge(data, models)
    series = direction["extract"](data, models)
    coef = direction["evaluate"](series, True)
    direction["evaluate"](series, False)
    with (ROOT / "ground_truth_optical/localization_optical_dataset.csv").open() as f:
        table = list(csv.DictReader(f))
    for d, origin, file in zip(series, timing["START"], FILES):
        waves(d, origin, file, models, coef, table)
    challenge_ties(data)
