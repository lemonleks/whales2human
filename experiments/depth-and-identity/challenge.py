"""Sensitivity to fitted mappings, hidden cross-features and outcome errors."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import fsum, sqrt

import numpy as np
from minute import E, H, weights
from score import vector, mean, summary, average, blocks
from identity import centered, occasions, interval


def pava(keys, values):
    """Least-squares fit of nondecreasing corrections. One weight per entry."""
    tied = defaultdict(list)
    for i, k in enumerate(keys):
        tied[k].append(i)
    pool = []
    index = []
    prefix = 0
    for key in sorted(tied):
        ids = tied[key]
        index.extend(ids)
        v = fsum(values[i] for i in ids)
        pool.append((prefix, len(ids), v))
        prefix += len(ids)
        while len(pool) >= 2:
            j, n, x = pool[-2]
            _, m, y = pool[-1]
            if x * m <= y * n:
                break
            pool[-2:] = [(j, n + m, x + y)]
    out = np.empty(len(keys))
    for j, n, x in pool:
        out[index[j : j + n]] = x / n
    # Sum residuals through each distinct key must be nonnegative.
    residual = np.asarray(values)[index] - out[index]
    cumul = np.cumsum(residual)
    for j in range(len(keys) - 1):
        if keys[index[j]] != keys[index[j + 1]]:
            assert cumul[j] >= -1e-7
            assert out[index[j + 1]] >= out[index[j]] - 1e-10
            if out[index[j + 1]] > out[index[j]] + 1e-10:
                assert abs(cumul[j]) < 1e-7
    assert abs(cumul[-1]) < 1e-7
    return out


def envelope(rs, target, models):
    keys = [Fraction(round(r["peers"] * r["A"]), r["peers"]) for r in rs]
    use = occasions(rs)
    y = vector(rs, target)
    ans = summary(rs)
    for b in ("H", "E", "P", "Q"):
        z = vector(rs, b)
        if b in ("P", "Q"):
            z -= models[b][1]["A"] * vector(rs, "A")
        residual = y - z
        reference = centered(residual, use) ** 2
        out = {"mse": mean(rs, reference)}
        for direction in (1, -1):
            adjustments = np.zeros(len(rs))
            for g in use:
                adjustments[g] = pava([keys[j] * direction for j in g], residual[g])
            improved = (residual - adjustments) ** 2
            delta = reference - improved
            assert all(fsum(delta[g]) >= -1e-6 for g in use)
            out["inc" if direction == 1 else "dec"] = interval(rs, delta, reference)
        ans[b] = out
    return ans


def measurement(rs, target, b, p):
    """Signed loss difference in m^2. A common additive offset drops out."""
    base = vector(rs, b)
    enhanced = vector(rs, p)
    parts = occasions(rs)
    h = centered(base, parts)
    q = centered(enhanced, parts)
    slopes = 2 * (q - h)
    missing = np.array([r[target] is None for r in rs])
    y = np.array([0 if r[target] is None else r[target] for r in rs], float)
    constants = h * h - q * q
    out = summary(rs)
    out["missing"] = int(missing.sum())
    assert all(abs(fsum(slopes[g])) < 1e-8 for g in parts)

    def score(a):
        return mean(rs, constants + slopes * a)

    if missing.any():
        out["min_m2"] = score(np.where(missing & (slopes < 0), 1500.0, y))
        out["max_m2"] = score(np.where(missing & (slopes > 0), 1500.0, y))
        return out
    sensitivity = mean(rs, abs(slopes))
    nominal = score(y)
    out.update(
        nominal_m2=nominal,
        per_metre=sensitivity,
        zero_m=abs(nominal) / sensitivity if sensitivity > 0 else None,
    )
    out["bounds"] = {}
    for k in [5, 10, 25, 50]:
        lo, hi = score(y - k * np.sign(slopes)), score(y + k * np.sign(slopes))
        assert (
            abs(nominal + k * sensitivity - hi) < 1e-7
            and abs(nominal - k * sensitivity - lo) < 1e-7
        )
        out["bounds"][str(k)] = [lo, hi]
    return out


def pairs(rows, files, target, include_missing=False):
    out = []

    def features(r, c):
        peers = [k for k in r["ids"] if k != c["track"]]
        if not peers:
            return None
        assert set(peers).isdisjoint({c["track"], r["track"]})
        z = average([files[r["file"]].depth(k, r["m"]) for k in peers])
        return dict(r, external=z, count=len(peers))

    for g in occasions(rows):
        for i, j in combinations(g, 2):
            a = features(rows[i], rows[j])
            b = features(rows[j], rows[i])
            if a is None or b is None:
                continue
            missing = a[target] is None or b[target] is None
            if missing and not include_missing:
                continue
            u = {
                k: a[k] - b[k] if a[k] is not None and b[k] is not None else None
                for k in (*E, "A", "count", "external", "prev", "now")
            }
            u.update(
                delta=None if missing else a[target] - b[target],
                file=a["file"],
                day=a["day"],
                block=a["block"],
                m=a["m"],
                src=a["track"],
                dst=b["track"],
                left=a[target],
                right=b[target],
            )
            out.append(u)
    return out


def matrix(rs, fields):
    return np.array([[r[k] for k in fields] for r in rs], float)


def fit_pairs(train, keys, penalty):
    w = weights(train)
    x = matrix(train, keys)
    scale = np.sqrt(np.einsum("i,ij,ij->j", w, x, x))
    scale[scale == 0] = 1
    X = x / scale
    aug = np.vstack([np.sqrt(w[:, None]) * X, sqrt(penalty) * np.eye(len(keys))])
    target = np.r_[np.sqrt(w) * vector(train, "delta"), np.zeros(len(keys))]
    return np.linalg.lstsq(aug, target, rcond=None)[0] / scale


def contrast(train, test):
    output = {}
    for designation, cols in (("history", H), ("elevation", E), ("measured", E + ("prev", "now"))):
        a, b = [
            (
                [r for r in sample if r["prev"] is not None and r["now"] is not None]
                if designation == "measured"
                else sample
            )
            for sample in [train, test]
        ]
        results = summary(b)
        results["train"] = summary(a)
        if not a or not b:
            output[designation] = results
            continue
        y = vector(b, "delta")
        if designation == "measured":
            now, prev = vector(b, "now"), vector(b, "prev")
            results.update(
                repeat=sqrt(mean(b, (now - y) ** 2)),
                linear=sqrt(mean(b, (2 * now - prev - y) ** 2)),
            )
        for strength in [1.0, 0.01]:
            out = {}
            for mode, count, depth in [
                ("disjoint", "count", "external"),
                ("cross_used", "peers", "A"),
            ]:
                keys = tuple(k if k != "peers" else count for k in cols)
                own = fit_pairs(a, keys, strength)
                prev_hat = np.einsum("ij,j->i", matrix(b, keys), own)
                previous = (y - prev_hat) ** 2
                extra = keys + (depth,)
                both = fit_pairs(a, extra, strength)
                pred = np.einsum("ij,j->i", matrix(b, extra), both)
                loss = (y - pred) ** 2
                # Reuse the baseline coefficients on B and C in the one-variable diagnostic.
                # For symmetric pairs, RMS normalization makes the denominator (1+lambda)*E[x^2].
                v = vector(a, depth)
                residual = vector(a, "delta") - np.einsum("ij,j->i", matrix(a, keys), own)
                w = weights(a)
                beta = fsum(v * residual * w) / ((1 + strength) * fsum(v * v * w)) if any(v) else 0
                one = (y - prev_hat - beta * vector(b, depth)) ** 2
                out[mode] = dict(
                    own=sqrt(mean(b, previous)),
                    augmented=sqrt(mean(b, loss)),
                    beta=both[-1],
                    gain=interval(b, previous - loss, previous),
                    fixed_beta=beta,
                    fixed_gain=interval(b, previous - one, previous),
                )
            results[str(strength)] = out
        output[designation] = results
    return output


def challenges(files, issues, linked, models):
    groups = blocks(r["day"] for r in issues if r["day"] >= "2019")
    held = [dict(r, block=groups[r["day"]]) for r in issues if r["day"] >= "2019"]
    train = [dict(r, block=r["day"]) for r in issues if r["day"] < "2019"]
    train_pairs = pairs(train, files, "y")
    out = {}
    for label, rs, target in (("original", held, "y"), ("linked", linked, "post")):
        part = [r for r in rs if r[target] is not None]
        cases = {}
        for n in [2, 3]:
            indices = [i for g in occasions(part) if len(g) >= n for i in g]
            if indices:
                cases[str(n)] = envelope([part[k] for k in indices], target, models)
        meas = {
            k: {a + b: measurement(sub, target, a, b) for a, b in (("H", "P"), ("E", "Q"))}
            for k, sub in (("all", rs), ("measured", part))
        }
        out[label] = dict(
            envelopes=cases,
            measurement=meas,
            contrast=contrast(train_pairs, pairs(rs, files, target)),
        )
    return out
