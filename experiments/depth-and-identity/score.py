"""File-weighted forecast metrics, date deletion and exactly matched time and identity controls."""

from collections import defaultdict
from math import fsum, sqrt
from datetime import timedelta, datetime

import numpy as np

SEED = 47843512


def average(xs):
    return fsum(xs) / len(xs)


def groups(items, field):
    out = defaultdict(list)
    for r in items:
        out[r[field]].append(r)
    return out


def blocks(days):
    result = {}
    prev = None
    for d in sorted(set(days)):
        t = datetime.strptime(d, "%Y%m%d")
        if prev is None or t - prev > timedelta(days=1):
            current = d
        result[d] = current
        prev = t
    return result


def vector(rows, field):
    return np.array([r[field] for r in rows], float)


def dates_interval(rows, parts):
    """Sum rows within each recording, then give recordings equal weight within each draw.

    Parts is one vector per metric component. Return component means by file.
    """
    idx = sorted({r["file"] for r in rows})
    bins = {k: j for j, k in enumerate(idx)}
    fids = np.array([bins[r["file"]] for r in rows])
    means = np.array([np.bincount(fids, weights=a) / np.bincount(fids) for a in parts])
    observed = means.mean(axis=1)
    out = {}
    for key in ("day", "block"):
        label = {r["file"]: r[key] for r in rows}
        names = sorted(set(label.values()))
        codes = np.array([names.index(label[f]) for f in idx])
        sums = np.array([np.bincount(codes, weights=a) for a in means])
        counts = np.bincount(codes)
        pick = np.random.default_rng(SEED).integers(0, len(names), size=(20_000, len(names)))
        num, den = sums[:, pick].sum(axis=2), counts[pick].sum(axis=1)
        divisor = num[1] if len(parts) == 2 else den
        usable = divisor > 0
        draws = num[0, usable] / divisor[usable]
        result = dict(
            n=len(names),
            undefined_draws=int((~usable).sum()),
            interval=np.quantile(draws, [0.025, 0.975]).tolist() if len(draws) else None,
        )
        result["groups"] = {}
        for j, (k, m) in enumerate(zip(names, counts, strict=True)):
            scale = sums[1, j] if len(parts) == 2 else m
            result["groups"][k] = dict(
                files=int(m), estimate=float(sums[0, j] / scale) if scale > 0 else None
            )
        if len(names) > 1:
            leave = sums.sum(1)[:, None] - sums
            divisor = leave[1] if len(parts) == 2 else counts.sum() - counts
            use = divisor > 0
            result["undefined_deletions"] = int((~use).sum())
            if use.any():
                estimates = leave[0, use] / divisor[use]
                result["leave"] = [float(np.min(estimates)), float(np.max(estimates))]
        out[key] = result
    if len(parts) == 2 and observed[1] <= 0:
        raise ValueError("relative gain requires a positive reference loss")
    return float(observed[0] / (observed[1] if len(parts) == 2 else 1)), out


def mean(rows, values):
    by = defaultdict(list)
    for r, x in zip(rows, values, strict=True):
        by[r["file"]].append(float(x))
    return average([average(a) for a in by.values()])


def summary(rows):
    return dict(
        n=len(rows),
        files=len(groups(rows, "file")),
        days=len(groups(rows, "day")),
        blocks=len(groups(rows, "block")),
    )


def score(rows, target, models, full=False):
    valid = [r for r in rows if all(r[k] is not None for k in [target, *models])]
    result = summary(valid)
    if not valid:
        return result
    losses = {}
    y = vector(valid, target)
    for model in models:
        losses[model] = (y - vector(valid, model)) ** 2
    mse = {k: mean(valid, v) for k, v in losses.items()}
    result["rmse"] = {key: sqrt(m) for key, m in mse.items()}
    for base, new in [("H", "P"), ("E", "Q"), ("pre", "pre_P"), ("pre", "pre_Q")]:
        if base not in losses or new not in losses:
            continue
        delta = 100 * (losses[base] - losses[new])
        if full:
            value, bands = dates_interval(valid, [delta, losses[base]])
            result[base + new + "_checks"] = bands
        else:
            value = mean(valid, delta) / mse[base]
        result[base + new] = value
    return result


def time_contrast(rows, base, new, full=True):
    rows = [r for r in rows if r["pre"] is not None and r["post"] is not None]
    out = summary(rows)
    if not rows:
        return out
    c, d, y, z = map(lambda f: vector(rows, f), (base, new, "pre", "post"))
    before = (c - y) ** 2 - (d - y) ** 2
    after = (c - z) ** 2 - (d - z) ** 2
    contrast = 2 * (d - c) * (z - y)
    np.testing.assert_allclose(contrast, after - before, rtol=0, atol=1e-8)
    out.update(
        pre_saved=mean(rows, before),
        post_saved=mean(rows, after),
        delta=mean(rows, contrast),
        scaled_pct=100 * mean(rows, contrast) / mean(rows, (c - z) ** 2),
    )
    if full:
        out["checks"] = dates_interval(rows, [contrast])[1]
    return out


def assignment(rows, base, new, multi=False):
    """Hold losses against the original matched baseline scale throughout."""
    samples = []
    used = []
    for part in groups([r for r in rows if r["post"] is not None], "file").values():
        if multi and len(part) < 2:
            continue
        assert len({r["m"] for r in part}) == 1
        y = vector(part, "post")
        h = vector(part, base)
        p = vector(part, new)
        slopes = 2 * (p - h)
        c = fsum(h * h - p * p)
        value = fsum((y - h) ** 2)
        lo = c + fsum(np.sort(slopes) * np.sort(y)[::-1])
        hi = c + fsum(np.sort(slopes) * np.sort(y))
        typical = c + fsum(slopes) * average(y)
        actual = c + fsum(slopes * y)
        assert lo - 1e-6 <= min(typical, actual) and max(typical, actual) <= hi + 1e-6
        samples.append(np.array([value, lo, typical, actual, hi]) / len(y))
        used += part
    if not samples:
        return summary(used)
    loss, *v = np.mean(samples, axis=0)
    return dict(
        **summary(used),
        **{
            n: 100 * float(x) / loss
            for n, x in zip(["worst", "random", "actual", "best"], v, strict=True)
        },
    )


def panel(rows, full=True):
    models = ["H", "P", "E", "Q"]
    result = summary(rows)
    pair = [r for r in rows if r["post"] is not None and r["pre"] is not None]
    result.update(
        later=score(rows, "post", models, full),
        earlier=score(rows, "pre", models),
        native=score(rows, "y", models),
        native_matched=score([r for r in rows if r["post"] is not None], "y", models),
        later_matched=score([r for r in rows if r["y"] is not None], "post", models),
        recovered=score([r for r in rows if r["y"] is None], "post", models),
        own=score(rows, "post", models + ["last"]),
        extrapolate=score(rows, "post", models + ["now", "linear", "linear90"]),
        paired_before=score(pair, "pre", models),
        paired_after=score(pair, "post", models),
        persistence=score(pair, "post", ["pre", "pre_P", "pre_Q"], full),
    )
    for base, new in (("H", "P"), ("E", "Q")):
        result[base + new] = time_contrast(rows, base, new, full)
        result[base + new + "_identity"] = assignment(rows, base, new)
        result[base + new + "_multi"] = assignment(rows, base, new, True)
    return result
