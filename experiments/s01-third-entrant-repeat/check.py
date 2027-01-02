"""Independent Decimal clock, direct-scan eligibility and Cholesky replay."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, pairwise
import math
from pathlib import Path
import runpy
from statistics import mean, median

MARGIN = D("0.002")
DATES = {"sw114a": "2014-04-24", "sw061b": "2015-03-02",
         "sw078a": "2015-03-19", "sw085a": "2015-03-26"}
SKIP = {106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376, 1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657, 1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254, 2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838, 2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641}


def read(path, digest):
    assert sha256(Path(path).read_bytes()).hexdigest() == digest
    with open(path, newline="", encoding="utf-8-sig") as stream:
        return list(enumerate(csv.DictReader(stream), 2))


def rounded(value):
    return D(int(D(value)*10**9)) / 10**9


def events(dialogues, retag):
    s01 = read(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    s19 = read(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    tag = [(line, row) for line, row in s19 if row["Tag"].lower() == "sw061b"]
    records = defaultdict(list)
    for line, row in s01:
        rec = row["REC"]
        if rec[:6] not in DATES:
            continue
        delays = [D(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
        t = D(row["TsTo"])
        assert int(row["Whale"]) > 0 and all(
            rounded(str(v)) == v for v in [t, *delays]) and all(v > 0 for v in delays)
        pulses = [t]
        for delay in delays:
            pulses.append(pulses[-1]+delay)
        if line in (52, 129):
            boundary = None
        elif rec not in ("sw061b002", "sw061b003", "sw061b004"):
            boundary = 0
        else:
            nearby = [(n, r) for n, r in tag if abs(rounded(r["TsTo"])-t) <= MARGIN]
            candidates = [(b, r) for _, r in nearby if r["Bout"]
                          and (b := D(r["Bout"])).is_finite() and b == int(b)]
            choices = {b for b, _ in candidates}
            if len(choices) > 1:
                choices = {b for b, r in candidates if D(r["nClicks"]) == len(pulses)
                           and all(r[f"ICI{j}"] and abs(rounded(r[f"ICI{j}"])-gap) <= MARGIN
                                   for j, gap in enumerate(delays[:2], 1))}
            boundary = (min(choices) if len(choices) == 1 and
                        all(n not in SKIP for n, _ in nearby) else None)
        records[rec].append((pulses, line, int(row["Whale"]), boundary))
    return records


def eligible(row, rec):
    times = row[0]
    others = [other[0] for other in rec if other[1] != row[1]]
    return not any(other[0] == times[0]
                   or (other[0] < times[0] <= other[-1])
                   or any(abs(t-u) <= MARGIN for u in other for t in times)
                   for other in others)


def visible(rec, cutoff):
    return [([v for v in marks if v <= cutoff], line, role, bout)
            for marks, line, role, bout in rec if marks[0] <= cutoff]


def vector(prefix, a, b, x, scope_start):
    t = x[0][0]
    history = [m for m in prefix[scope_start:-1] if t-30 <= m[0][0]
               and m[0][-1] < t and eligible(m, prefix)]
    own = [m[0][0] for m in history if m[2] == x[2]]
    gaps = [v-u for u, v in pairwise(own) if v > u]
    raw = [len(own), len(history), t-own[-1] if own else 30,
           median(gaps[-3:]) if gaps else 30, b[0][0]-a[0][0], t-b[0][0],
           x[0][-1]-t, len(x[0])]
    return [math.log1p(float(v)) for v in raw] + [not own, not gaps]


def scan(records):
    found = []
    for rec, all_rows in sorted(records.items()):
        rows = sorted(all_rows, key=lambda item: (item[0][0], item[1]))
        first_in_scope = 0
        for i, x in enumerate(rows):
            if i and rows[i-1][3] != x[3]:
                first_in_scope = i
            if i < 2:
                continue
            a, b = rows[i-2:i]
            line_ids = tuple(r[1] for r in (a, b, x))
            at = x[0][-1]
            now = visible(rows, at)
            entry = x[2] != a[2]
            case = dict(date=DATES[rec[:6]], rec=rec, start=a[0][0],
                        last=at, segment=first_in_scope, lines=line_ids, entry=entry)
            found.append(case)
            if x[3] is None or i-2 < first_in_scope:
                case["status"] = "scope"
            elif b[2] in (a[2], x[2]):
                case["status"] = "roles"
            elif min(len(r[0]) for r in (a,b,x)) < 2:
                case["status"] = "single_click"
            elif not (0 < b[0][0]-a[0][0] <= 5 and 0 < x[0][0]-b[0][0] <= 5):
                case["status"] = "anchor_lags"
            elif len(now) > i+1:
                case["status"] = "start_through_cutoff"
            elif not all(eligible(r, now) for r in now[-3:]):
                case["status"] = "anchor_conflict"
            elif any(len(u[0]) >= 5 and len(v[0]) >= 5 and all(
                    abs((q-p)-(s-r)) <= MARGIN
                    for (p,q),(r,s) in zip(pairwise(u[0][:5]), pairwise(v[0][:5])))
                    for u,v in combinations(now[-3:], 2)):
                case["status"] = "prefix_copy"
            else:
                case["features"] = vector(now, *now[-3:], first_in_scope)
                if i+1 == len(rows) or rows[i+1][3] != x[3]:
                    case["status"] = "followup_scope"
                    continue
                target = rows[i+1]
                case["target"] = target[1]
                if target[0][0]-at > 8:
                    case["status"] = "followup_late"
                elif not eligible(target, visible(rows, target[0][-1])):
                    case["status"] = "followup_conflict"
                else:
                    case.update(status="scored", repeat=target[2] == x[2])
    return found


def cholesky(matrix, y):
    n = len(y)
    lower = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            rest = matrix[i][j] - sum(lower[i][k]*lower[j][k] for k in range(j))
            lower[i][j] = math.sqrt(rest) if j == i else rest/lower[j][j]
    z, beta = [], [0.0]*n
    for i in range(n):
        z.append((y[i] - sum(lower[i][j]*z[j] for j in range(i)))/lower[i][i])
    for i in reversed(range(n)):
        beta[i] = (z[i] - sum(lower[j][i]*beta[j] for j in range(i+1,n)))/lower[i][i]
    return beta


def fit(train, test, add):
    names = {c["date"] for c in train}
    groups = [[c for c in train if c["date"] == d] for d in sorted(names)]
    vectors = lambda c: c["features"] + ([int(c["entry"])] if add else [])
    width = len(vectors(train[0]))
    centers, spreads = [], []
    for i in range(width):
        samples = [[vectors(c)[i] for c in group] for group in groups]
        center = mean(mean(s) for s in samples)
        spread = math.sqrt(mean(mean((x-center)**2 for x in s) for s in samples))
        centers.append(center)
        spreads.append(spread if len({x for s in samples for x in s}) > 1 else 0)

    def expand(case):
        return [1.0]+[(value-center)/spread if spread else 0.0 for value, center, spread
                      in zip(vectors(case), centers, spreads)]

    gram = [[0.0]*(width+1) for _ in range(width+1)]
    rhs = [0.0]*(width+1)
    for group in groups:
        weight = 1/(len(groups)*len(group))
        for c in group:
            z = expand(c)
            for i, v in enumerate(z):
                rhs[i] += weight*v*c["repeat"]
                for j, u in enumerate(z):
                    gram[i][j] += weight*v*u
    for i in range(1, width+1):
        gram[i][i] += 0.05
    beta = cholesky(gram, rhs)
    return [min(1, max(0, sum(u*v for u,v in zip(beta, expand(c))))) for c in test], beta[-1]


def check_panel(cases, panel):
    scored = [c for c in cases if c["status"] == "scored"]
    folds = {}
    predictions = {}
    for date in {c["date"] for c in scored}:
        test = [c for c in scored if c["date"] == date]
        train = [c for c in scored if c["date"] != date]
        if (len({c["date"] for c in train}) < 2 or len({c["entry"] for c in train}) < 2
                or len({c["repeat"] for c in train}) < 2 or len({c["entry"] for c in test}) < 2):
            continue
        p, _ = fit(train, test, False)
        q, slope = fit(train, test, True)
        folds[date] = dict(control=sum(not c["entry"] for c in test),
                           entry=sum(c["entry"] for c in test),
                           base=mean((c["repeat"]-v)**2 for c,v in zip(test,p)),
                           augmented=mean((c["repeat"]-v)**2 for c,v in zip(test,q)),
                           coefficient=slope)
        predictions.update({c["lines"]: (u,v) for c,u,v in zip(test,p,q)})
    assert folds.keys() == panel["folds"].keys()
    for date, fold in folds.items():
        for key, value in fold.items():
            assert math.isclose(value, panel["folds"][date][key], abs_tol=1e-11), (date,key)
    assert len(predictions) == len(panel["scores"])
    for s in panel["scores"]:
        assert all(math.isclose(u,v,abs_tol=1e-11)
                   for u,v in zip(s["predicted"], predictions[tuple(s["lines"])]))
    if folds:
        base = mean(f["base"] for f in folds.values())
        aug = mean(f["augmented"] for f in folds.values())
        for key, v in [("base", base), ("augmented", aug), ("gain", base-aug)]:
            assert math.isclose(v,panel[key],abs_tol=1e-11), key
    else:
        assert panel["gain"] is None
    return len(folds)


def main(dialogues, retag):
    replay = runpy.run_path(str(Path(__file__).with_name("score.py")))
    reference = replay["analyze"](dialogues, retag)
    independent = scan(events(dialogues, retag))
    assert len(reference["cases"]) == len(independent)
    for first, second in zip(reference["cases"], independent):
        assert first["lines"] == list(second["lines"])
        for key in ("date", "rec", "entry", "status", "target", "repeat"):
            assert first.get(key) == second.get(key), (first["lines"], key)
        assert ("features" in first) == ("features" in second)
        if "features" in first:
            assert all(math.isclose(a,b,abs_tol=1e-11)
                       for a,b in zip(first["features"],second["features"]))
    unshared = defaultdict(list)
    for case in independent:
        if "features" in case:
            key = (case["rec"],case["segment"])
            if not unshared[key] or case["start"] > unshared[key][-1]["last"]+8:
                unshared[key].append(case)
    thin = [case for cases in unshared.values() for case in cases]
    folds = check_panel(independent, reference["primary"])
    check_panel([c for c in independent if c["date"] != "2015-03-02"], reference["omit_march2"])
    check_panel(thin, reference["disjoint"])
    issued = sum("features" in c for c in independent)
    scored = sum("repeat" in c for c in independent)
    print(f"PASS: {issued} issued, {scored} resolved, {folds} primary folds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues")
    parser.add_argument("boundaries")
    args = parser.parse_args()
    main(args.dialogues,args.boundaries)
