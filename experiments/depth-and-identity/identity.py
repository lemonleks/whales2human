"""Same-occasion audit of gains, with a common outcome assignment for both scores."""

from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, sqrt, isclose

import numpy as np

from minute import predict
from score import average, vector, mean, blocks, summary, dates_interval


def occasions(rows):
    d = defaultdict(list)
    for j, r in enumerate(rows):
        d[r["file"], r["m"]].append(j)
    return [sorted(k, key=lambda i: rows[i]["track"]) for k in d.values()]


def centered(v, parts):
    out = np.zeros(len(v))
    for g in parts:
        out[g] = v[g] - average(v[g])
    return out


def assigned(y, coeff, parts, minimize=True):
    """An assignment witnessing the corresponding linear objective."""
    alt = y.copy()
    for g in parts:
        if len(g) > 1:
            i = sorted(g, key=coeff.__getitem__)
            alt[i] = sorted(y[g], reverse=minimize)
    return alt


def ratio_bounds(y, h, p, weights, parts):
    """Solve for the extrema of saving with a varying denominator on a finite set."""

    def loss(a, b):
        return fsum(weights * (a - b) ** 2)

    def gain(target):
        return 1 - loss(p, target) / loss(h, target)

    # Both the coefficient sum and rearrangement below require equal row weights within each cell.
    assert all(all(weights[j] == weights[g[0]] for j in g) for g in parts)
    raw = loss(h, y)
    smallest = loss(h, assigned(y, h, parts, False))
    if smallest <= 0:
        raise ValueError("baseline loss can vanish")
    out = {"actual_pct": 100 * gain(y), "min_baseline": smallest}
    for key, low in (("min", True), ("max", False)):
        q = 0.0
        for step in range(1, 51):
            z = assigned(y, p - (1 - q) * h, parts, low)
            next_q = gain(z)
            if abs(q - next_q) < 1e-13:
                q = next_q
                break
            q = next_q
        else:
            raise RuntimeError("unresolved ratio")
        w = assigned(y, p - (1 - q) * h, parts, low)
        assert abs(gain(w) - q) < 1e-11
        out[key + "_pct"] = 100 * q
        out[key + "_steps"] = step
    swap = y.copy()
    for g in parts:
        swap[g] = y[g[1:] + g[:1]]
    out["rotate_pct"] = 100 * gain(swap)
    adverse = assigned(y, p - 0.95 * h, parts)
    out["min_5_margin_m2"] = 0.95 * loss(h, adverse) - loss(p, adverse)
    out["min_gain_fixed_scale"] = (
        100 * (loss(h, assigned(y, p - h, parts)) - loss(p, assigned(y, p - h, parts))) / raw
    )
    assert out["min_pct"] <= min(out["actual_pct"], out["rotate_pct"]) + 1e-8
    assert out["max_pct"] >= max(out["actual_pct"], out["rotate_pct"]) - 1e-8
    return out


def interval(rows, num, den):
    estimate, checks = dates_interval(rows, [100 * num, den])
    s = checks["block"]
    return dict(
        pct=estimate,
        interval=s["interval"],
        omit=s.get("leave"),
        undefined_draws=s["undefined_draws"],
        undefined_deletions=s.get("undefined_deletions", 0),
        signs=[
            sum(q["estimate"] is not None and q["estimate"] > 0 for q in s["groups"].values()),
            sum(q["estimate"] is not None for q in s["groups"].values()),
        ],
    )


def decompose(records, base, new, target, models, full):
    from minute import weights

    y, h, p, a = (vector(records, k) for k in (target, base, new, "A"))
    w = weights(records)
    parts = occasions(records)
    yc, hc, pc, ac = [centered(v, parts) for v in (y, h, p, a)]
    raw = (h - y) ** 2
    total = raw - (p - y) ** 2
    within = (hc - yc) ** 2 - (pc - yc) ** 2
    level = (h - hc - y + yc) ** 2 - (p - pc - y + yc) ** 2
    a_term = (pc - models[new][1]["A"] * ac - yc) ** 2 - (pc - yc) ** 2
    norm = fsum(w * raw)
    for g in parts:
        assert isclose(fsum(total[g]), fsum(level[g] + within[g]), rel_tol=1e-10, abs_tol=1e-6)

    def pct(data):
        return 100 * fsum(w * data) / norm

    out = dict(
        level=pct(level),
        within=pct(within),
        total=pct(total),
        a_centered=pct(a_term),
        refit=pct(within - a_term),
        n_rounds=len(parts),
        singleton_pct=100 * fsum(w[g[0]] for g in parts if len(g) == 1),
        base_within_rmse=sqrt(fsum(w * (yc - hc) ** 2)),
        new_within_rmse=sqrt(fsum(w * (yc - pc) ** 2)),
    )
    if full:
        out.update(
            overall_check=interval(records, total, raw),
            within_check=interval(records, within, raw),
            level_check=interval(records, level, raw),
            a_check=interval(records, a_term, raw),
        )
        if out["base_within_rmse"] > 1e-9:
            out["relative_within"] = interval(records, within, (yc - hc) ** 2)
    out["bounds"] = ratio_bounds(y, h, p, w, parts)
    return out


def two_targets(issues, files, models, target):
    """Use the existing coefficients. Never expose either focal depth to the third-party means."""
    pairs = []
    counts = Counter()
    direct = []
    for g in occasions(issues):
        for i, j in combinations(g, 2):
            b, c = issues[i], issues[j]
            counts["issued_pairs"] += 1
            scored = b[target] is not None and c[target] is not None
            counts["observed_pairs"] += int(scored)
            peer_b = set(b["ids"]) - {c["track"]}
            peer_c = set(c["ids"]) - {b["track"]}
            if b["track"] in c["ids"] and c["track"] in b["ids"] and peer_b == peer_c:
                assert b["peers"] == c["peers"] and b["now"] is not None and c["now"] is not None
                gap = b["now"] - c["now"]
                assert abs((b["A"] - c["A"]) * b["peers"] + gap) < 1e-8
                counts["reciprocal"] += 1
                if scored:
                    delta = b[target] - c[target]
                    counts["reciprocal_observed"] += 1
                    sign = gap * delta
                    counts["same_order" if sign > 0 else "tie" if sign == 0 else "reversed"] += 1
                    direct.append(dict(file=b["file"], same=int(sign > 0), tie=int(sign == 0)))
            if not peer_b or not peer_c:
                continue
            counts["two_external_means"] += 1

            def drop_both(r, peers):
                assert not ({b["track"], c["track"]} & peers)
                v = average([files[r["file"]].depth(k, r["m"]) for k in sorted(peers)])
                x = dict(r, A=v, ids=sorted(peers), peers=len(peers))
                for key, model in models.items():
                    x[key] = predict(model, x)
                return x

            left = drop_both(b, peer_b)
            right = drop_both(c, peer_c)
            counts["different_means_issued"] += int(left["A"] != right["A"])
            if not scored:
                continue
            z = dict(
                file=b["file"],
                day=b["day"],
                block=b["block"],
                m=b["m"],
                outcome=b[target] - c[target],
                same_set=peer_b == peer_c,
                same_mean=left["A"] == right["A"],
            )
            for key in ("H", "P", "E", "Q", "now"):
                z[key] = (
                    left[key] - right[key]
                    if left[key] is not None and right[key] is not None
                    else None
                )
            pairs.append(z)
    if direct:
        nonzero = [t for t in direct if not t["tie"]]
        if nonzero:
            counts["same_order_file_weighted_pct"] = 100 * mean(nonzero, vector(nonzero, "same"))

    def check(arr):
        out = summary(arr)
        if not arr:
            return out
        yt = vector(arr, "outcome")
        loss = {k: (vector(arr, k) - yt) ** 2 for k in ("H", "P", "E", "Q")}
        if all(r["now"] is not None for r in arr):
            loss["now"] = (vector(arr, "now") - yt) ** 2
        out["errors"] = {k: sqrt(mean(arr, v)) for k, v in loss.items()}
        for b, p in (("H", "P"), ("E", "Q")):
            out[b + p] = interval(arr, loss[b] - loss[p], loss[b])
        return out

    return dict(
        counts=dict(counts),
        all=check(pairs),
        external_change=check([r for r in pairs if not r["same_mean"]]),
        both_now=check([r for r in pairs if r["now"] is not None]),
        common=check([r for r in pairs if r["same_set"]]),
    )


def tables(files, issues, links, models):
    later = [r for r in issues if r["day"] >= "2019"]
    periods = blocks(r["day"] for r in later)
    full = [dict(r, block=periods[r["day"]]) for r in later]
    output = {}
    for label, rows, target in (("original", full, "y"), ("linked", links, "post")):
        measured = [r for r in rows if r[target] is not None]
        sets = {"all": measured}
        for minimum in (2, 3):
            keep = {i for g in occasions(measured) if len(g) >= minimum for i in g}
            sets["at_least_" + str(minimum)] = [a for j, a in enumerate(measured) if j in keep]
        if label == "original":
            for rec in sorted({r["file"][0] for r in measured}):
                sets[rec] = [r for r in measured if r["file"][0] == rec]
            sets["no_overlap"] = [r for r in measured if not "20191028" <= r["day"] < "20191117"]
        scores = {}
        for key, part in sets.items():
            if not part:
                continue
            scores[key] = summary(part)
            for b, p in [("H", "P"), ("E", "Q")]:
                scores[key][b + p] = decompose(part, b, p, target, models, True)
        output[label] = dict(scores=scores, paired=two_targets(rows, files, models, target))
    return output
