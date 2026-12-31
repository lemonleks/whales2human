"""A shared unknown label for each missing individual depth across the pair contrasts."""

from collections import Counter, defaultdict
from math import fsum, sqrt

import numpy as np

from challenge import pairs, fit_pairs, matrix
from minute import E, H, weights
from score import blocks, summary, vector
from identity import interval


def roots(a, b, c):
    if b <= 0:
        raise ValueError("a strictly positive minimum squared loss is required")
    if c < 0:
        raise ValueError("projected norm must be nonnegative")
    z = sqrt(a * a + 4 * b * c)
    if a >= 0:
        upper = (z + a) / (2 * b)
        lower = -c / (b * upper) if upper > 0 else 0.0
    else:
        lower = (a - z) / (2 * b)
        upper = -c / (b * lower)
    return lower, upper


def projection(rows, residual, d):
    """Unweighted inside each issue. Different issue times use disjoint unknowns."""
    groups_at = defaultdict(list)
    for i, row in enumerate(rows):
        groups_at[row["file"], row["m"]].append(i)
    z = residual.copy()
    proj = np.zeros(len(rows))
    proof = []
    count = 0
    for idx in groups_at.values():
        keys = {
            key
            for i in idx
            for key, y in [(rows[i]["src"], rows[i]["left"]), (rows[i]["dst"], rows[i]["right"])]
            if y is None
        }
        if not keys:
            continue
        col = {k: i for i, k in enumerate(sorted(keys))}
        m = np.zeros((len(idx), len(keys)))
        count += len(keys)
        for j, i in enumerate(idx):
            for label, sign in (("src", 1), ("dst", -1)):
                if rows[i][label] in col:
                    m[j, col[rows[i][label]]] = sign
        v = np.stack((residual[idx], d[idx]), axis=1)
        beta = np.linalg.lstsq(m, v, rcond=None)[0]
        pr = np.einsum("ij,jk->ik", m, beta)
        z[idx] -= pr[:, 0]
        proj[idx] = pr[:, 1]
        assert np.max(np.abs(np.einsum("ji,jk->ik", m, v - pr))) < 1e-7
        proof.append((idx, m, beta))
    return z, proj, proof, count


def bounds(rows, base, new):
    # The residual is y - base. Use zero only as an origin for each free coordinate.
    residual = np.array([(r["left"] or 0) - (r["right"] or 0) for r in rows], float) - base
    d = new - base
    z, proj, proof, nu = projection(rows, residual, d)
    w = weights(rows)
    missing = np.array([r["delta"] is None for r in rows])
    independent = residual.copy()
    independent[missing] = 0

    def stats(perp, free):
        return np.column_stack((2 * perp * d - d * d, perp * perp, free * free)) * w[:, None]

    measured = stats(z, proj)
    relaxed = stats(independent, d * missing)
    low, high = roots(*measured.sum(0))
    lower, upper = roots(*relaxed.sum(0))
    assert lower <= low + 1e-10 and upper >= high - 1e-10
    for q in (low, high):
        if not q:
            continue
        complete = residual.copy()
        for idx, m, beta in proof:
            values = beta[:, 1] / q - beta[:, 0]
            complete[idx] += np.einsum("ij,j->i", m, values)
        ratio = 1 - fsum(w * (complete - d) ** 2) / fsum(w * complete**2)
        assert abs(q - ratio) < 1e-9
    by = defaultdict(lambda: np.zeros(3))
    for i, row in enumerate(rows):
        by[row["block"]] += measured[i]
    total = measured.sum(0)
    omit = [roots(*(total - v)) for v in by.values()] if len(by) > 1 else []
    a, b, c = total
    return dict(
        coefficients=total.tolist(),
        unknowns=nu,
        missing_pairs=int(missing.sum()),
        observed_pairs=int((~missing).sum()),
        independent_pct=[100 * lower, 100 * upper],
        coupled_pct=[100 * low, 100 * high],
        max_5_margin_m2=a - 0.05 * b + c / 0.05,
        max_upper_after_deletion=100 * max(g[1] for g in omit) if omit else None,
        min_upper_after_deletion=100 * min(g[1] for g in omit) if omit else None,
    )


def regress(train, issued, keys):
    def estimate(variables):
        return np.einsum("ij,j->i", matrix(issued, variables), fit_pairs(train, variables, 1))

    h = estimate(keys)
    ext = estimate(keys + ("external",))
    cross = estimate(keys + ("A",))
    got = np.array([r["delta"] is not None for r in issued])
    obs = [r for r in issued if r["delta"] is not None]
    target = vector(obs, "delta")
    err, outer, mixed = [(target - v[got]) ** 2 for v in (h, ext, cross)]
    assert len(err) == len(obs)
    counts = Counter(r["block"] for r in obs)
    block_files = Counter({k: len({r["file"] for r in obs if r["block"] == k}) for k in counts})
    weights_by_block = weights(obs) / np.array([block_files[r["block"]] for r in obs])
    diagnostic = {}
    for name, loss in (("disjoint", outer), ("cross_used", mixed)):
        keep = np.array([not "20191028" <= r["day"] < "20191117" for r in obs])
        w = weights_by_block
        sizes = Counter(r["file"] for r in obs)
        sole = np.array([sizes[r["file"]] == 1 for r in obs])
        for key, qualify in (("no_overlap", keep), ("single", sole)):
            if not qualify.any():
                continue
            sub = [r for r, m in zip(obs, qualify, strict=True) if m]
            diagnostic[name + "_" + key] = dict(
                **summary(sub), gain=interval(sub, (err - loss)[qualify], err[qualify])
            )
        diagnostic[name + "_equal_block"] = 100 * fsum((err - loss) * w) / fsum(err * w)
    return dict(
        issued=summary(issued),
        observed=summary(obs),
        disjoint=interval(obs, err - outer, err),
        cross_used=interval(obs, err - mixed, err),
        cross_minus_disjoint=interval(obs, outer - mixed, err),
        stressed=diagnostic,
        all_issued=bounds(issued, h, ext),
    )


def complete(files, issues, linked):
    group = blocks(r["day"] for r in issues if r["day"] >= "2019")
    held = [dict(r, block=group[r["day"]]) for r in issues if r["day"] >= "2019"]
    before = [dict(r, block=r["day"]) for r in issues if r["day"] < "2019"]
    train = pairs(before, files, "y")
    full = pairs(held, files, "y", include_missing=True)
    results = {}
    for name, cols in (("history", H), ("elevation", E), ("measured", E + ("prev", "now"))):
        keys = tuple("count" if key == "peers" else key for key in cols)
        a, b = (
            [r for r in sample if all(r[j] is not None for j in keys)] for sample in (train, full)
        )
        results[name] = regress(a, b, keys)
    results["availability"] = {}
    for label, rs in (("original", held), ("linked", linked)):
        table = {}
        for key, test in (
            ("none", lambda r: r["last"] is None),
            ("earlier_only", lambda r: r["now"] is None and r["last"] is not None),
            ("current", lambda r: r["now"] is not None),
        ):
            subset = [r for r in rs if test(r)]
            table[key] = dict(
                issues=len(subset), graded705_or_native=sum(r["y"] is not None for r in subset)
            )
            if label == "linked":
                table[key].update(
                    graded384=sum(r["post"] is not None for r in subset),
                    only384=sum(r["y"] is None and r["post"] is not None for r in subset),
                )
        results["availability"][label] = table
    return results
