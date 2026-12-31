"""Reconstruct the key results from pinned inputs, never calling the primary implementation."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import sys

import duckdb
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.optimize import isotonic_regression

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rebuild import source, independent_pairs, exact_predictions
from exact import verify_inputs


def same(x, y):
    if not math.isclose(float(x), float(y), rel_tol=1e-9, abs_tol=1e-7):
        raise AssertionError((x, y))


def wts(keys):
    n = Counter(k[0] for k in keys)
    return np.asarray([1 / len(n) / n[k[0]] for k in keys])


def rebuild_values(issues):
    x, y = {}, {}
    training = []
    rows = []
    for k in sorted(issues):
        r = issues[k]
        (rec, f), m, _ = k
        gate = datetime.strptime(f, "%Y%m%dT%H%M%SZ") + timedelta(minutes=m + 1)
        fraction = (gate.hour * 3600 + gate.minute * 60 + gate.second) / 86400
        a = r["peers"]
        # Static table flags and local IDs, not an online re-tracking.
        x[k] = list(r["h"]) + [
            len(a),
            math.sin(fraction * math.tau),
            math.cos(fraction * math.tau),
            *r["e"],
            sum(a.values()) / len(a),
        ]
        y[k] = r["y"]
        if f < "2019" and y[k] is not None:
            training.append(k)
        if f >= "2019":
            rows.append(k)
    assert len(training) == 1115 and len(rows) == 3583
    fit = wts(training)
    v = np.array([x[k] for k in training], dtype=float)
    t = np.array([y[k] for k in training], float)
    u = np.array([x[k] for k in rows], dtype=float)
    means = np.average(v, 0, weights=fit)
    ty = np.average(t, weights=fit)
    v -= means
    u -= means
    gram = np.einsum("ij,ik,i->jk", v, v, fit)
    gram += np.diag(np.diag(gram))
    rhs = np.einsum("ij,i,i->j", v, t - ty, fit)
    beta = {}
    fx = {}
    for lab, cols in [
        ("H", list(range(9))),
        ("P", list(range(9)) + [11]),
        ("E", list(range(11))),
        ("Q", list(range(12))),
    ]:
        b = np.linalg.solve(gram[np.ix_(cols, cols)], rhs[cols])
        beta[lab] = b[-1]
        fx[lab] = ty + np.einsum("ij,j->i", u[:, cols], b)
    return {k: {j: float(v[i]) for j, v in fx.items()} for i, k in enumerate(rows)}, beta


def parquet(folder, site, stop):
    file = folder / (site + ".parquet")
    pins = (Path(__file__).parent / "inputs.sha256").read_text()
    with file.open("rb") as raw:
        assert hashlib.file_digest(raw, "sha256").hexdigest() + "  parquet/" + file.name in pins
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "autoinstall_known_extensions": False,
            "autoload_known_extensions": False,
        },
    ) as c:
        rows = c.execute(
            """SELECT recording, whale, list(second ORDER BY second)
            FROM read_parquet(?) WHERE second>=0 AND second<? AND NOT echo AND whale != -1
            AND left(recording,8) BETWEEN '20191028' AND '20191116' GROUP BY 1,2""",
            [str(file), stop],
        ).fetchall()
    answer = defaultdict(dict)
    for name, w, raw in rows:
        t = np.rint(np.array(raw, dtype=np.float64) * 10**6).astype(np.int64)
        pos = []
        i = 0
        while i < len(t) and t[i] < stop * 10**6:
            pos.append(t[i])
            i = int(t.searchsorted(t[i] + 20000))
        answer[name][w] = np.array(pos, np.int64)
    return answer


def independently_link(folder, fx, lengths):
    """Count all admissible pairs in a difference matrix, then test row/column maxima."""
    r1, r2 = "BLE2018-384", "BLE2019-705"
    xs, ys = parquet(folder, r1, 85), parquet(folder, r2, 420)
    moments = defaultdict(dict)
    for k in fx:
        (site, f), m, i = k
        if site == r2 and m == 6 and "20191028" <= f[:8] < "20191117":
            moments[f][i] = k
    links = {}
    counts = Counter()
    for f, who in moments.items():
        later = datetime.strptime(f, "%Y%m%dT%H%M%SZ")
        schedules = []
        for g in (380, 381, 382):
            t = (later + timedelta(seconds=g)).strftime("%Y%m%dT%H%M%SZ")
            if lengths.get((r1, t), 0) >= 180 and t[:8] < "20191117":
                schedules.append((t, g))
        if not schedules:
            continue
        ((t, offset),) = schedules
        counts["candidate_issues"] += len(who)
        for clock in (31, 51, 71):
            ranks = Counter()
            winners = {}
            for i, y in ys[f].items():
                for j, s in xs[t].items():
                    x = s[s < 60_000_000]
                    diff = x[:, None] - y[None, :] + offset * 1_000_000
                    a, b = np.where(abs(diff - clock * 1_000_000) <= 2_000_000)
                    if len(a) < 12:
                        continue
                    times = np.sort(diff[a, b])

                    def votes(v):
                        return np.searchsorted(v, v + 12000, side="right") - np.arange(len(v))

                    scores = votes(times)
                    at = np.argmax(scores)
                    n = int(scores[at])
                    if n < 12:
                        continue
                    ranks[i, j] = n
                    mid = int(times[at]) + 6000
                    if i not in who:
                        continue
                    tail = times[abs(times - mid) > 50000]
                    if len(tail) and max(votes(tail)) * 2 > n:
                        continue
                    ix = a[abs(diff[a, b] - mid) <= 6000]
                    if np.ptp(x[ix]) < 20_000_000:
                        continue
                    winners[i, j] = mid
            for (i, j), mid in winners.items():
                if any(
                    (k == i or h == j) and (k, h) != (i, j) and n >= ranks[i, j]
                    for (k, h), n in ranks.items()
                ):
                    continue
                counts["at_" + str(clock)] += 1
                if clock == 51:
                    # Ascending greedy interval matching, here scanning 705 marks first.
                    left = xs[t][j][xs[t][j] >= 60_000_000] + offset * 1_000_000 - mid
                    used = 0
                    n = 0
                    for point in ys[f][i]:
                        j0 = max(used, int(left.searchsorted(point - 20000)))
                        if j0 < len(left) and left[j0] <= point + 20000:
                            used = j0 + 1
                            n += 1
                    counts["held_out_ge3"] += int(n >= 3)
                    counts["at_least20"] += int(ranks[i, j] >= 20)
                    links[who[i]] = ((r1, t), j)
    return links, counts


def audit_scores(keys, y, fx, report, part):
    weights = wts(keys)
    cells = defaultdict(list)
    for i, k in enumerate(keys):
        cells[k[:2]].append(i)
    z = np.array([y[k] for k in keys], float)
    assert len(keys) == report["n"]
    assert len(cells) == report["HP"]["n_rounds"]
    for h, p in [("H", "P"), ("E", "Q")]:
        u, v = (np.array([fx[k][field] for k in keys]) for field in (h, p))
        raw = math.fsum(weights * (z - u) ** 2)
        summ = report[h + p]
        bound = summ["bounds"]
        same(100 * (1 - math.fsum(weights * (z - v) ** 2) / raw), summ["total"])
        # The within component can be obtained without any fitted group means.
        previous = after = 0.0
        cases = []
        for g in cells.values():
            old = z[g] - u[g]
            new = z[g] - v[g]
            previous += weights[g[0]] * np.sum((old[:, None] - old) ** 2) / (2 * len(g))
            after += weights[g[0]] * np.sum((new[:, None] - new) ** 2) / (2 * len(g))
            cases.append(
                (weights[g[0]] * (u[g, None] - z[g]) ** 2, weights[g[0]] * (v[g, None] - z[g]) ** 2)
            )
        same(math.sqrt(previous), summ["base_within_rmse"])
        same(math.sqrt(after), summ["new_within_rmse"])
        same(100 * (previous - after) / raw, summ["within"])
        same(100 * (previous - after) / previous, summ["relative_within"]["pct"])
        # Hungarian assignment directly on squared loss matrices. Check both sides.
        for low in [True, False]:
            q = bound[("min" if low else "max") + "_pct"] / 100
            for side in (-1, 1):
                values = []
                for base, new in cases:
                    costs = (1 - q - side * 1e-9) * base - new
                    values.append(costs[linear_sum_assignment(costs, maximize=not low)].sum())
                assert math.fsum(values) * side < 0
        rotation = z.copy()
        for idx in cells.values():
            rotation[idx] = np.roll(z[idx], -1)
        same(
            100
            * (
                1
                - math.fsum(weights * (rotation - v) ** 2)
                / math.fsum(weights * (rotation - u) ** 2)
            ),
            bound["rotate_pct"],
        )
        if part:
            basis = np.array([part[k] for k in keys])
            s = 0.0
            for g in cells.values():
                a = basis[g]
                perm = np.argsort(a)
                residual = (z[g] - u[g])[perm]
                values, index, mult = np.unique(a[perm], return_inverse=True, return_counts=True)
                fit = isotonic_regression(
                    np.bincount(index, weights=residual) / mult, weights=mult
                ).x
                s += math.fsum((residual - fit[index]) ** 2) * weights[g[0]]
            yield h, 100 * (1 - s / previous)


def block_map(day_names):
    d = sorted(set(day_names))
    mapping = {}
    for k, day in enumerate(d):
        if (
            k == 0
            or (datetime.strptime(day, "%Y%m%d") - datetime.strptime(d[k - 1], "%Y%m%d")).days > 1
        ):
            start = day
        mapping[day] = start
    return mapping


def resample(values, grouping):
    """Independently tally bootstrap multiplicities instead of gathering sampled rows."""
    sums = defaultdict(list)
    for file, obs in values.items():
        sums[grouping[file[1][:8]]].append(np.mean(obs, axis=0))
    totals = np.array([np.sum(sums[d], axis=0) for d in sorted(sums)])
    m = len(sums)
    samples = np.random.Generator(np.random.PCG64(47843512)).integers(m, size=(20000, m))
    multiplicity = np.array([np.bincount(s, minlength=m) for s in samples])
    a = np.einsum("ij,jk->ik", multiplicity, totals)
    draws = 100 * a[:, 0] / a[:, 1]
    cleared = np.sum(totals, axis=0) - totals
    omit = 100 * cleared[:, 0] / cleared[:, 1]
    return np.percentile(draws, [2.5, 97.5]), [min(omit), max(omit)]


def audit_intervals(report, fx, original, issues):
    block = block_map(k[0][1][:8] for k in fx)
    at = defaultdict(list)
    for k in original:
        at[k[:2]].append(k)
    for h, p in [("H", "P"), ("E", "Q")]:
        files = defaultdict(list)
        for (file, m), ids in at.items():
            if len(ids) < 2:
                continue
            a, b = [np.array([original[k] - fx[k][lab] for k in ids]) for lab in (h, p)]
            gain = (a - np.mean(a)) ** 2 - (b - np.mean(b)) ** 2
            files[file].extend(zip(gain, a * a))
        want = report["identity"]["original"]["scores"]["at_least_2"][h + p]["within_check"]
        band, drop = resample(files, block)
        np.testing.assert_allclose(band, want["interval"], rtol=0, atol=1e-7)
        np.testing.assert_allclose(drop, want["omit"], rtol=0, atol=1e-7)
    pairs = independent_pairs(issues)
    for mode in ("measured", "history", "elevation"):
        values = defaultdict(list)
        for row in exact_predictions(pairs, mode):
            if None in row["y"]:
                continue
            u = row["y"][0] - row["y"][1]
            base, ext, cross = [
                float((u - row[key + "_hat"]) ** 2) for key in ("own", "outside", "cross")
            ]
            values[row["file"]].append((base - ext, base, base - cross, ext - cross))
        for idx, key in [(0, "disjoint"), (2, "cross_used"), (3, "cross_minus_disjoint")]:
            tab = {f: [(v[idx], v[1]) for v in points] for f, points in values.items()}
            interval, extremes = resample(tab, block)
            wanted = report["completion"][mode][key]
            np.testing.assert_allclose(interval, wanted["interval"], rtol=0, atol=1e-7)
            np.testing.assert_allclose(extremes, wanted["omit"], rtol=0, atol=1e-7)


def verify(repo, parquet_dir, r):
    verify_inputs(repo)
    issues, depths, lengths, angle = source(repo)
    fx, beta = rebuild_values(issues)
    for k in ("P", "Q"):
        same(beta[k], r["replay"]["other_slope"][k])
    original = {k: issues[k]["y"] for k in fx if issues[k]["y"] is not None}
    assert len(original) == 2085
    for lab in "HPEQ":
        loss = [(fx[k][lab] - v) ** 2 for k, v in original.items()]
        same(math.sqrt(math.fsum(wts(original) * loss)), r["replay"]["rmse"][lab])
    print("14 CSV hashes, independent angular roster, 2,085 outcomes, four original scores OK")
    links, counts = independently_link(parquet_dir, fx, lengths)
    for k in ["candidate_issues", "at_51", "at_31", "at_71", "held_out_ge3", "at_least20"]:
        assert counts[k] == r["linkage"][k]
    linked = {k: depths[f, 2, i] for k, (f, i) in links.items() if (f, 2, i) in depths}
    mirror = {
        k: depths[f, 0, i] for k, (f, i) in links.items() if (f, 0, i) in depths and k in linked
    }
    rec = [k for k in linked if k not in original]
    assert (len(links), len(linked), len(mirror), len(rec)) == (115, 82, 69, 16)
    for h, p in [("H", "P"), ("E", "Q")]:
        for keys, name in ((rec, "recovered"), (list(linked), "later")):
            w = wts(keys)
            for lab in (h, p):
                mse = math.fsum(wj * (linked[k] - fx[k][lab]) ** 2 for wj, k in zip(w, keys))
                same(math.sqrt(mse), r["primary"][name]["rmse"][lab])
        delta = math.fsum(
            2 * w * (linked[k] - mirror[k]) * (fx[k][p] - fx[k][h])
            for w, k in zip(wts(mirror), mirror)
        )
        same(delta, r["primary"][h + p]["delta"])
    print(
        "Both Parquet hashes, independent lag votes, 115 links, 82 later, 16 additional, 69 paired OK"
    )
    for lab, panel in [("original", original), ("linked", linked)]:
        cnt = Counter(k[:2] for k in panel)
        cue = {k: sum(issues[k]["peers"].values()) / len(issues[k]["peers"]) for k in panel}
        for n in (1, 2, 3):
            selected = sorted(k for k in panel if cnt[k[:2]] >= n)
            official = r["identity"][lab]["scores"]["all" if n == 1 else "at_least_" + str(n)]
            for model, pct in audit_scores(selected, panel, fx, official, cue if n >= 2 else None):
                same(pct, r["challenge"][lab]["envelopes"][str(n)][model]["inc"]["pct"])
    print("12 loss decompositions, both fractional assignment endpoints and rotation checks OK")
    print("8 increasing H/E envelopes verified by a separate isotonic fit")
    audit_intervals(r, fx, original, issues)
    print("11 block intervals and deletion ranges checked from multiplicities")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("parquet", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    verify(args.repo, args.parquet, json.loads(args.report.read_text()))
