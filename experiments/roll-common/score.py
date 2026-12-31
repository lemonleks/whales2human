"""Audit the #2997 contrast on synthetic traces at pinned S19A times."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

# S06 bounds from #3973. All dates sampled at 10 Hz.
DATES = {
    "sw106a": (9925, 30598, 3, 3),
    "sw061b": (0, 26738, 53, 17),
    "sw078a": (0, 35538, 15, 8),
    "sw085a": (0, 34153, 6, 4),
    "sw090b": (0, 32423, 6, 1),
    "sw100b": (0, 33917, 1, 1),
}
FORK = {"sw078a", "sw085a", "sw090b"}
CAP = .024
LAGS = range(50)


def number(s):
    try:
        return float(s)
    except ValueError:
        return math.nan


def positive(x):
    return math.isfinite(x) and x > 0


def read(path):
    digest = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Wrong S19A version")
    marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["Tag"]
            if tag not in DATES:
                continue
            s = number(row["TsTo"])
            if not math.isfinite(s) or s < 0:
                continue
            n = number(row["nClicks"])
            gaps = []
            if n.is_integer() and 2 <= n <= 41:
                gaps = [number(row[f"ICI{i}"]) for i in range(1, int(n))]
            valid = bool(gaps) and all(map(positive, gaps))
            duration = sum(gaps) if valid else number(row["Duration"])
            e = s + (duration if positive(duration) else 0)
            kind = row["guy_coda_type"].strip()
            w, u = number(row["Whale"]), number(row["Bout"])
            named = kind.casefold() not in {"", "unknown", "na", "nan", "unclassified"}
            role = number(row["Focal"]) == 0 and w.is_integer() and w >= 2
            group = (u, w) if role and u.is_integer() and u >= 0 else None
            reason = "type" if not (valid and named and n == 5) else (
                "role" if group is None else "")
            marks[tag].append((s, e, group, kind == "1+1+3", reason))
    assert sum(map(len, marks.values())) == 2452
    return marks


def panel(tag, marks):
    on, off, nt, nc = DATES[tag]
    bins = defaultdict(lambda: [[], []])
    triggers, excluded = [], Counter()
    for i, (s, e, group, target, reason) in enumerate(marks):
        if reason:
            excluded[reason] += 1
            continue
        r = math.ceil(10 * (e + .2))
        b = math.ceil(10 * (s - .2)) - 50
        a = 2*b - r
        if on <= r/10 < off:
            triggers.append((r, target))
        if any(j != i and t <= e+.01 and end >= s-.01
               for j, (t, end, *_) in enumerate(marks)):
            excluded["overlap"] += 1
        elif a < 10*on or r+49 >= 10*off:
            excluded["bounds"] += 1
        else:
            bins[group][target].append((a, b, r))
    anchors = []
    total = sum(min(len(c), len(t)) for c, t in bins.values())
    cells = 0
    for controls, targets in bins.values():
        weight = min(len(controls), len(targets))
        if not weight:
            excluded["unsupported"] += len(controls) + len(targets)
            continue
        cells += 1
        for sign, arm in [(-1, controls), (1, targets)]:
            anchors.extend((windows, sign*weight/total/len(arm)) for windows in arm)
    assert len(anchors) == nt+nc and sum(w > 0 for _, w in anchors) == nt
    assert len(anchors) + excluded.total() == len(marks)
    peak = max(Counter(r+k for r, _ in triggers for k in LAGS).values())
    assert peak * CAP <= 1
    print(tag, len(marks), dict(excluded), "cells", cells, "arms", nt, nc,
          "triggers", len(triggers), sum(t for _, t in triggers), "peak", peak)
    return triggers, anchors, cells


def coefficients(data, specific, prior, isolated=False):
    triggers, anchors, _ = data
    result = [0.] * 50
    for (a, b, r), weight in anchors:
        sources = [(r, weight > 0)] if isolated else triggers
        for start, target in sources:
            if specific and not target:
                continue
            for left, factor in [(a, prior), (b, -1-prior), (r, 1)]:
                for k in range(max(0, left-start), min(50, left+50-start)):
                    result[k] += factor * weight / 50
    return result


def direct(data, specific, prior, shape):
    if specific is None:
        return direct(data, True, prior, shape) - direct(data, False, prior, shape)
    # Separate forward calculation, summing samples before differencing.
    triggers, anchors, _ = data
    trace = defaultdict(float)
    for start, target in triggers:
        if target or not specific:
            for k, value in enumerate(shape):
                trace[start+k] += value
    score = 0.
    for windows, weight in anchors:
        x, y, z = [fmean(trace[t+k] for k in LAGS) for t in windows]
        score += weight * ((z-y) - prior*(y-x))
    return score


def bounds(panel_data, coefs, tags, specific, prior):
    c = [fmean(coefs[t][k] for t in tags) for k in LAGS]
    order = sorted(LAGS, key=c.__getitem__)
    scores = []
    for active in (order[:25], LAGS, order[25:]):
        shape = [CAP*25/len(active) if k in active else 0 for k in LAGS]
        score = sum(x*y for x, y in zip(shape, c))
        check = fmean(direct(panel_data[t], specific, prior, shape) for t in tags)
        assert abs(check-score) < 1e-10
        scores.append(score)
    return scores


def synthetic():
    # Two arms of a single cell, plus a possible unsupported neighbour.
    from contextlib import redirect_stdout
    from io import StringIO
    key = "synthetic"
    DATES[key] = (0, 200, 1, 1)
    marks = [(20., 21., (1, 2), True, ""), (80., 81., (1, 2), False, "")]
    shape = [CAP]*25 + [0.]*25
    for generic in (0., .012):
        with redirect_stdout(StringIO()):
            d = panel(key, marks)
        for specific, expected in [(False, generic), (True, .012)]:
            assert abs(direct(d, specific, 1, shape) - expected) < 1e-10
        marks.append((22., 23., (1, 3), False, ""))
    del DATES[key]


def main(path):
    synthetic()
    marks = read(path)
    data = {t: panel(t, marks[t]) for t in DATES}
    assert sum(v[2] for v in data.values()) == 20
    groups = {t: [t] for t in data}
    groups["all"] = list(data)
    for t in data:
        groups["-"+t] = [u for u in data if u != t]
    groups["-FORK"] = [t for t in data if t not in FORK]
    for prior in (1, 0):
        print("adjusted" if prior else "post", "generic min flat max | specific min flat max | gap")
        results = defaultdict(list)
        curves = []
        for specific in (False, True):
            coefs = {}
            for t, d in data.items():
                coefs[t] = coefficients(d, specific, prior)
                own = coefficients(d, specific, prior, isolated=True)
                assert all(abs(v - specific/50) < 1e-10 for v in own)
            curves.append(coefs)
            for name, tags in groups.items():
                results[name].extend(bounds(data, coefs, tags, specific, prior))
        results["vary"] = [fmean(results[t][j] for t in data) for j in range(6)]
        for name, row in results.items():
            print(name, *(f"{x:+.7f}" for x in row+[row[3]-row[2]]))

        paired = {t: [x-y for x, y in zip(curves[1][t], curves[0][t])] for t in data}
        if prior:
            order = sorted(LAGS, key=lambda k: sum(paired[t][k] for t in data))
            low = [CAP if k in order[:25] else 0 for k in LAGS]
            flat = [.012]*50

            def pooled(shape, model):
                return fmean(direct(d, model, prior, shape) for d in data.values())

            # Interpolate the negative endpoint toward the flat response.
            fraction = pooled(flat, None)/(pooled(flat, None)-pooled(low, None))
            tie = [fraction*x + (1-fraction)*y for x, y in zip(low, flat)]
            assert 0 <= fraction <= 1 and abs(pooled(tie, None)) < 1e-10
            print("equal score", pooled(tie, True), "high lags", sorted(order[:25]),
                  "levels", min(tie), max(tie))
        print("same shape: specific minus generic, min flat max")
        for name, tags in groups.items():
            row = bounds(data, paired, tags, None, prior)
            print(name, *(f"{x:+.7f}" for x in row))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
