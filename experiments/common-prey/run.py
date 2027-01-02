"""Simulated paired attempts. No input files. Python 3, NumPy."""

from collections import defaultdict
import math
from statistics import NormalDist

import numpy as np


def patches(u):
    flips = u < 0.1
    flips[:, 0] = u[:, 0] < 0.5
    return flips.cumsum(axis=1) % 2


def masks(u, v):
    keep = np.ones_like(u, dtype=bool)
    yield "full", keep, keep
    for m in (12, 30, 60, 90):

        def scattered(w):
            return w.argsort(axis=1).argsort(axis=1) >= m

        def block(w):
            dt = np.arange(120) - np.floor(w[:, :1] * (121 - m))
            return (dt < 0) | (dt >= m)

        yield f"scatter{m}", scattered(u), scattered(v)
        yield f"apart{m}", block(u), block(v)
        yield f"joint{m}", block(u), block(u)


def score(a, b, h, keep, audit):
    # Cell index omits A until the final split.
    x = b[:, :117] * 2 + b[:, 1:118]
    if h is not None:
        x += 4 * h[:, 1:118]
    cell = x * 2 + a[:, 1:118]
    y = b[:, 2:119]
    train, test = keep[:32], keep[32:]
    sizes = [train.sum(), test.sum(), train.any(1).sum(), test.any(1).sum()]
    if not train.any() or not test.any():
        return [*sizes, 0, np.nan]
    ix = cell[:32][train]
    n = np.bincount(ix, minlength=16).reshape(8, 2)
    s = np.bincount(ix, weights=y[:32][train], minlength=16).reshape(8, 2)
    pooled = (1 + s.sum(1)) / (2 + n.sum(1))
    fallback = n.min(1) < 5
    split = np.where(fallback[:, None], pooled[:, None], (1 + s) / (2 + n))
    records = np.nonzero(test)[0]
    q = pooled[x[32:][test]]
    z = split.ravel()[cell[32:][test]]
    target = y[32:][test]
    diff = (q - target) ** 2 - (z - target) ** 2
    mean = np.bincount(records, weights=diff) / np.maximum(1, np.bincount(records))
    gain = mean[np.unique(records)].mean()
    if audit:
        # Reconstruct each forecast with dictionaries and direct row losses.
        bins = defaultdict(list)
        visits = defaultdict(list)
        j = 0
        for i, k in zip(*np.where(keep)):
            t = k + 1
            base = (int(b[i, t - 1]), int(b[i, t]), None if h is None else int(h[i, t]))
            role = int(a[i, t])
            if i < 32:
                bins[base, role].append(int(b[i, t + 1]))
                continue
            left, right = bins[base, 0], bins[base, 1]

            def estimate(xs):
                return (1 + sum(xs)) / (2 + len(xs))

            m = estimate(left + right)
            p = m if min(len(left), len(right)) < 5 else estimate(bins[base, role])
            assert (m, p) == (q[j], z[j])
            visits[i].append((m - b[i, t + 1]) ** 2 - (p - b[i, t + 1]) ** 2)
            j += 1
        assert j == len(q)
        assert abs(gain - np.mean([np.mean(row) for row in visits.values()])) < 1e-14
    return [*sizes, fallback[x[32:][test]].sum(), gain]


def trial(r, rows):
    u, v, aa, bb, ma, mb = np.random.default_rng(
        np.random.SeedSequence([193, r])
    ).random((6, 48, 120))
    h, other = patches(u), patches(v)
    conditions = {}
    audit = r in (0, 200)
    for name, x, y in masks(ma, mb):
        keep = x[:, 1:118] & y[:, :117] & y[:, 1:118] & y[:, 2:119]
        conditions[name] = keep
        if audit:
            for i in range(48):
                m = int("".join(k for k in name if k.isdigit()) or 0)

                def missing(uniforms):
                    if name.startswith("scatter"):
                        return set(sorted(range(120), key=uniforms.__getitem__)[:m])
                    start = int((121 - m) * uniforms[0])
                    return set(range(start, start + m))

                ax = missing(ma[i])
                by = missing(ma[i] if name.startswith("joint") else mb[i])
                valid = [
                    t not in ax and not {t - 1, t, t + 1} & by for t in range(1, 118)
                ]
                assert valid == keep[i].tolist()
    for env, g in (("shared", h), ("separate", other)):
        pa = 0.1 + 0.35 * g
        a = aa < pa
        for beta in (0, 0.20):
            p = 0.1 + 0.35 * h
            p[:, 1:] += beta * (a[:, :-1] - pa[:, :-1])
            assert p.min() >= 0 and p.max() <= 1
            b = bb < p
            for name, keep in conditions.items():
                for state in (False, True):
                    key = (env, name, int(state), beta)
                    rows[key].append(score(a, b, h if state else None, keep, audit))


def wilson(k):
    z = NormalDist().inv_cdf(0.975)
    mid = k + z * z / 2
    half = z * math.sqrt(k * (1 - k / 200) + z * z / 4)
    return [(mid - half) / (200 + z * z), (mid + half) / (200 + z * z)]


def main():
    for h in (0.1, 0.45):
        for g in (0.1, 0.45):
            low = h - 0.2 * g
            high = h + 0.2 * (1 - g)
            assert (
                abs(low * (1 - g) + high * g - h) < 1e-14
                and abs(high - low - 0.2) < 1e-14
            )
    rows = defaultdict(list)
    for r in range(400):
        trial(r, rows)
    print(
        "environment mask H beta calibration_n threshold eval_n train_rows test_rows train_records test_records fallback_fraction gain_05 gain_50 gain_95 over_0 over_001 calls lower upper decision"
    )
    for key in rows:
        if key[-1] != 0:
            continue
        alt = key[:-1] + (0.20,)
        cal = np.array(rows[key])[:200, -1]
        cal = np.sort(cal[np.isfinite(cal)])
        cutoff = cal[math.ceil(0.95 * len(cal)) - 1] if len(cal) else np.nan
        summaries = []
        for k in [key, alt]:
            a = np.array(rows[k])[200:]
            scores = a[np.isfinite(a[:, -1]), -1]
            calls = int((scores > cutoff).sum())
            fallback = a[:, 4].sum() / max(1, a[:, 1].sum())
            quant = (
                np.quantile(scores, [0.05, 0.5, 0.95]) if scores.size else [np.nan] * 3
            )
            summaries.append(
                [
                    *k,
                    len(cal),
                    cutoff,
                    len(scores),
                    *a[:, :4].mean(0),
                    fallback,
                    *quant,
                    (scores > 0).sum(),
                    (scores > 0.001).sum(),
                    calls,
                    *wilson(calls),
                ]
            )
        verdict = (
            "unresolved"
            if min(len(cal), *[m[6] for m in summaries]) < 180
            else (
                "pass" if summaries[0][-3] <= 20 and summaries[1][-3] >= 160 else "fail"
            )
        )
        for line in summaries:
            print(*(f"{v:.8f}" if isinstance(v, float) else v for v in line), verdict)


if __name__ == "__main__":
    main()
