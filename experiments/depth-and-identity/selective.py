"""Sharp bounds when recovery picks track-minute labels, not isolated pair outcomes."""

from collections import defaultdict
from math import fsum

import numpy as np

from challenge import pairs, fit_pairs, matrix
from completion import roots, projection
from minute import H, E
from score import blocks


def options(rows, base, update):
    """Enumerate the free vertices of one occasion, never omitting known labels."""
    keys = sorted(
        {
            r[id_]
            for r in rows
            for id_, value in [("src", "left"), ("dst", "right")]
            if r[value] is None
        }
    )
    flags = {k: 1 << j for j, k in enumerate(keys)}
    required = [flags.get(r["src"], 0) | flags.get(r["dst"], 0) for r in rows]
    table = []
    choices = []
    for mask in range(1 << len(keys)):
        idx = [i for i, k in enumerate(required) if k & mask == k]
        chosen = [rows[i] for i in idx]
        y0 = np.array([(r["left"] or 0) - (r["right"] or 0) for r in chosen], float)
        r0 = y0 - base[idx]
        d = update[idx]
        z, v, proof, _ = projection(chosen, r0, d)
        table.append((fsum(2 * z * d - d * d), fsum(z * z), fsum(v * v), len(idx)))
        choices.append((r0, d, proof))
    return np.array(table), choices


def combinations(parts):
    """Cartesian sum over minutes, divided by each subset's own scored count."""
    table = np.zeros((1, 4))
    for part, _ in parts:
        table = (table[:, None, :] + part[None, :, :]).reshape(-1, 4)
    table[:, :3] /= np.maximum(1, table[:, 3:4])
    return np.ascontiguousarray(table.T)


def recover(parts, index, q):
    """Replay one collection of depth completions on the selected edges."""
    n = 0
    den = num = 0.0
    for table, choices in reversed(parts):
        index, choice = divmod(index, len(table))
        r, d, proof = choices[choice]
        x = r.copy()
        for idx, m, beta in proof:
            vals = beta[:, 1] / q - beta[:, 0]
            x[idx] += np.einsum("ij,j->i", m, vals)
        n += len(r)
        den += fsum(x * x)
        num += fsum(2 * x * d - d * d)
    assert index == 0
    return num / max(1, n), den / max(1, n), n


def relax(rs, h, d):
    """Dropping the common vertex constraint allows arbitrary sets of unresolved edges."""
    known = [j for j, r in enumerate(rs) if r["delta"] is not None]
    r = np.array([rs[j]["delta"] for j in known]) - h[known]
    unknown = sorted((v * v for v, k in zip(d, rs) if k["delta"] is None), reverse=True)
    a0 = fsum(2 * r * d[known] - d[known] ** 2)
    b0 = fsum(r * r)
    # Both relevant extrema favour larger squared changes at a fixed number added.
    v = np.cumsum([0.0, *unknown])
    count = np.arange(len(v)) + len(r)
    return np.array(
        [
            (a0 - v) / np.maximum(count, 1),
            b0 / np.maximum(count, 1),
            v / np.maximum(count, 1),
            count,
        ]
    )


def extremum(store, upper, drop=None, verify=False):
    """Maximize or minimize the loss margin with a common q; iterate between candidate roots."""
    q = 0.05 if upper else -0.05
    take = np.argmax if upper else np.argmin
    for iteration in range(50):
        totals = np.zeros(4)
        witness = []
        for block, tab, parts in store:
            if block == drop:
                continue
            a, b, c, n = tab
            margin = a - q * b + c / q
            j = int(take(margin))
            totals += tab[:, j]
            witness.append((j, parts))
        a, b, c, n = totals
        if iteration == 0:
            initial = a - q * b + c / q
        answer = roots(a, b, c)[int(upper)]
        if abs(q - answer) < 1e-13:
            break
        q = answer
    else:
        raise AssertionError("failed to enclose the root")
    assert answer * q > 0
    assert abs(a - q * b + c / q) < 1e-6
    result = dict(pct=100 * answer, pairs=int(n), steps=iteration + 1, unscaled_margin=initial)
    if verify:
        checked = [recover(parts, j, q) for j, parts in witness]
        assert sum(t[2] for t in checked) == int(n)
        attained = fsum(t[0] for t in checked) / fsum(t[1] for t in checked)
        assert abs(attained - answer) < 1e-9
        result["files"] = sum(t[2] > 0 for t in checked)
        result["witness_pct"] = 100 * attained
    return result


def scenario(train, issued, keys):
    def fit(keys):
        return np.einsum("ij,j->i", matrix(issued, keys), fit_pairs(train, keys, 1))

    h = fit(keys)
    d = fit(keys + ("external",)) - h
    groups = defaultdict(lambda: defaultdict(list))
    for j, r in enumerate(issued):
        groups[r["file"]][r["m"]].append(j)
    store = []
    alt = []
    combinations_checked = 0
    for minute_lists in groups.values():
        parts = []
        indices = []
        for idx in minute_lists.values():
            parts.append(options([issued[k] for k in idx], h[idx], d[idx]))
            indices.extend(idx)
        block = issued[indices[0]]["block"]
        tab = combinations(parts)
        combinations_checked += len(tab[0])
        store.append((block, tab, parts))
        alt.append((block, relax([issued[i] for i in indices], h[indices], d[indices]), None))
    out = dict(subsets=combinations_checked, files=len(store), full_edges=len(issued))
    for key, upper in (("max", True), ("min", False)):
        out[key] = extremum(store, upper, verify=True)
        relaxed = extremum(alt, upper)
        assert (relaxed["pct"] - out[key]["pct"]) * (1 if upper else -1) >= -1e-8
        out[key + "_edge_relaxation"] = relaxed
    by_block = [
        extremum(store, True, drop=k)["pct"] for k in sorted(set(r["block"] for r in issued))
    ]
    out["omit_max_pct"] = [min(by_block), max(by_block)]
    return out


def selective(files, issues):
    spans = blocks(r["day"] for r in issues if r["day"] >= "2019")
    dev = pairs([dict(r, block=r["day"]) for r in issues if r["day"] < "2019"], files, "y")
    test = pairs(
        [dict(r, block=spans[r["day"]]) for r in issues if r["day"] >= "2019"], files, "y", True
    )
    result = {}
    for label, cols in (("measured", E + ("prev", "now")), ("elevation", E), ("history", H)):
        keys = tuple("count" if k == "peers" else k for k in cols)
        a, b = (
            [r for r in sample if all(r[j] is not None for j in keys)] for sample in (dev, test)
        )
        result[label] = scenario(a, b, keys)
    return result
