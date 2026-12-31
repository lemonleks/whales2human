"""Rebuild start-only clocks from the parent's training records and audit score envelopes."""
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import training, raw, write, DATES, history

GRID = 120
STEP = .25


def radii(pool):
    out = []
    for i in range(GRID):
        risk = sum(c.span >= STEP*i for c in pool)
        here = [c for c in pool if STEP*i <= c.span < STEP*(i+1)]
        deaths = sum(c.event for c in here)
        out.append((deaths, risk-(len(here)-deaths)/2))
    return out


def rates(calls, anchors, train):
    profiles, boundaries = {}, {}
    for cls in (0, 1):
        pool = [c for c in calls if c.date in train and c.clean and not c.disputed and c.focal == 1-cls]
        split = median(c.prev for c in pool if c.prev is not None and c.prev <= 15)
        boundaries[cls] = split
        base = [v / r if r else 0. for v, r in radii(pool)]
        for band in range(3):
            use = [c for c in pool if category(c.prev, split) == band]
            profiles[cls, band] = [-4 * math.log(max(.01, 1-(n+10*b)/(r+10)))
                                  for b, (n, r) in zip(base, radii(use))]
    plain = [k for k in anchors if k.date in train and k.cue == 0]
    new = sum(k.newcomer for k in plain) / math.fsum(k.wait for k in plain)
    return boundaries, profiles, new


def category(delta, split):
    return 2 if delta is None or delta > 15 else int(delta > split)


def baseline(source, opener, join, model):
    row = source[opener]
    now = D(row["TsTo"]) + 1
    times = defaultdict(list)
    for i, record in source.items():
        if (row["Tag"], row["REC"]) != (record["Tag"], record["REC"]):
            continue
        if not record["TsTo"] or not record["Focal"]:
            continue
        begin, focal = D(record["TsTo"]), D(record["Focal"])
        if begin.is_finite() and begin <= now and focal in (0, 1):
            times[int(not focal), record["Whale"].strip() if not focal else "W"].append((begin, i))
    split, profile, new = model
    changes = defaultdict(lambda: [0., 0.])
    changes[0.][1] = new
    changes[15.]
    for (cls, _), ts in times.items():
        ts.sort()
        age = float(now - ts[-1][0])
        if age > 30:
            continue
        prev = float(ts[-1][0] - ts[-2][0]) if len(ts) >= 2 else None
        for k, rate in enumerate(profile[cls, category(prev, split[cls])]):
            lo = max(k * STEP - age, 0)
            hi = min((k+1) * STEP - age, 15.)
            if lo < hi:
                changes[lo][cls] += rate
                changes[hi][cls] -= rate
    previous, alive, other = 0., 1., 0.
    speed = [0., 0.]
    for t, shift in sorted(changes.items()):
        total = sum(speed)
        if t > previous and total > 1e-14:
            left = alive * math.exp(-(t-previous)*total)
            other += (alive-left)*speed[1]/total
            alive = left
        speed[0] += shift[0]
        speed[1] += shift[1]
        previous = t
    recent = max((st, cls) for (cls, _), seq in times.items() for st in seq)[1]
    p = max(.01, min(.99, other/(1-alive))) if alive < 1 else .5
    return p, int(not D(source[join]["Focal"])), recent


def verify(inputs, dest):
    _, calls, anchors = training(inputs)
    source = dict(enumerate(raw(inputs / "retag.csv"), 2))
    cases = {int(r["opener"]): r for r in raw(dest / "endpoints.csv")}
    groups = {}
    folds = raw(dest / "fits.csv")
    assert len(folds) == 6 and len(cases) == 52
    sequence = "106 114 119 061 078 085 090 091 097 100 103 115 134".split()
    for r in folds:
        train, test = r["training"].split(), r["test"].split()
        assert set(train).isdisjoint(test) and (("090" in train) == ("091" in train))
        if r["fit"] == "earlier":
            assert train == sequence[:sequence.index(test[0])]
        else:
            assert r["fit"] == "other" and train == [d for d in sequence if d not in test]
        n = sum(row["day"] in {DATES[d] for d in test} for row in cases.values())
        assert n == int(r["panel"]) == int(r["issued"]) and int(r["abstained"]) == 0
        models = rates(calls, anchors, train)
        for day in test:
            groups[r["fit"], day] = models
    forecasts = defaultdict(dict)
    for row in raw(dest / "issued.csv"):
        i = int(row["opener"])
        case = cases[i]
        assert case["day"] == DATES[row["day"]] and i not in forecasts[row["fit"]]
        p, j, c = baseline(source, i, int(case["ref_join"]), groups[row["fit"], row["day"]])
        assert row["joiner"] == "WC"[j] == case["arm"] and row["recent"] == "WC"[c]
        def shifted(cls):
            odds = p / (1 - p) * (.5 if cls else 2.)
            return odds / (1 + odds)
        values = (p, shifted(j), shifted(c))
        assert all(abs(val-float(row[key])) < 3e-13 for val, key in zip(values, ("clock", "order", "last")))
        forecasts[row["fit"]][i] = (*values, j)
    failed = {int(r["opener"]) for r in raw(dest / "identity.csv") if r["no_decoy"] == "0"}
    assert set(forecasts) == {"earlier", "other"} and all(set(v) == set(cases) for v in forecasts.values())
    table = raw(dest / "forecast.csv")
    assert len(table) == len({(r["fit"], r["scope"], r["endpoint"]) for r in table}) == 120
    changed = []
    for row in table:
        scope, endpoint = row["scope"], row["endpoint"]
        pred = forecasts[row["fit"]]
        codes = [k for k in DATES if not scope.startswith("omit_") or k not in scope.split("_")]
        selected = [i for i in pred if cases[i]["day"] in {DATES[k] for k in codes}
                    and (not scope.startswith("only") or cases[i]["day"] == DATES[scope[-3:]])
                    and (scope != "mutual" or cases[i]["mutual"] == "1")]
        count = Counter(cases[i]["day"] for i in selected)
        assert len(selected) == int(row["n"]) and len(count) == int(row["dates"])
        limits = [0.] * 5
        numbers = []
        losses = [0., 0., 0.]
        unknown = different = 0
        for i in selected:
            x = cases[i]
            p, q, r, j = pred[i]
            field = "ref_class" if endpoint == "reference" else endpoint
            if field == "no_decoy":
                field = "local" if i in failed else "joiner"
            ys = [int(a == "C") for a in x[field]]
            weight = 1 / (len(pred) if scope == "pooled" else len(count)*count[x["day"]])
            unknown += len(ys) == 2
            different += q != r
            for k, prob in enumerate((p, q, r)):
                losses[k] -= weight * math.log2(prob if ys[0] else 1-prob)
            def gain(a, y):
                return math.log2(q/a if y else (1-q)/(1-a))
            s, u = [gain(p, y) for y in ys], [gain(r, y) for y in ys]
            a = p if j else 1 - p
            numbers.append((weight, a, int(j in ys)))
            limits = [v + weight*z for v, z in zip(limits, [min(s), max(s), min(u), max(u), a - int(j in ys)])]
        for name, result in zip(("saved_low", "saved_high", "over_recent_low", "over_recent_high", "derivative"), limits):
            assert abs(float(row[name]) - result) < 6e-10
        assert unknown == int(row["unknown"]) and different == int(row["different"])
        for name, result in zip(("clock", "order", "last"), losses):
            assert row[name] == "" if unknown else abs(float(row[name]) - result) < 6e-10
        b = row["zero_b"]
        if b == "none":
            assert limits[4] <= 1e-12
        else:
            assert limits[4] > 1e-12
            def objective(b):
                return sum(w*(math.log((a*math.exp(-b) if y else 1-a)/(1-a+a*math.exp(-b)))
                              - math.log(a if y else 1-a)) for w, a, y in numbers)
            if b == ">60":
                assert objective(60) > 0
            else:
                assert abs(objective(float(b))) < 1e-9 and objective(float(b)/2) > 0

    # Post-score example. Hold all but one ambiguous credit at the reference class.
    for model, preds in sorted(forecasts.items()):
        counts = Counter(cases[i]["day"] for i in preds)
        ids = [i for i in preds if cases[i]["joiner"] == "WC"]
        differences = [i for i in preds if preds[i][1] != preds[i][2]]
        assert set(differences) == {1352, 1368} and set(differences) <= set(ids)
        def score(reversed_ids):
            u, v = 0., 0.
            for op, (p, q, r, _) in preds.items():
                w = 1 / (len(counts) * counts[cases[op]["day"]])
                y = (cases[op]["ref_class"] == "C") != (op in reversed_ids)
                u += w * math.log2(q/p if y else (1-q)/(1-p))
                v += w * math.log2(q/r if y else (1-q)/(1-r))
            return u, v
        all_values = [score({i for i, flip in zip(ids, bits) if flip})
                      for bits in product((False, True), repeat=len(ids))]
        [test] = [r for r in table if (r["fit"], r["scope"], r["endpoint"]) == (model, "dates", "joiner")]
        for j, field in enumerate(("saved", "over_recent")):
            vals = [v[j] for v in all_values]
            assert abs(min(vals)-float(test[field+"_low"])) < 1e-10
            assert abs(max(vals)-float(test[field+"_high"])) < 1e-10
        for i in [None, *sorted(ids)]:
            x, y = score({i})
            changed.append(dict(fit=model, changed_opener=i or "none", vs_clock=f"{x:.10f}", vs_last=f"{y:.10f}"))
        print(model, len(preds), "forecasts,", len(all_values), "completions. Changed vs most recent:", sorted(differences))
    write(dest / "single-credit.csv", changed)
    sample = [(D("0"), 1, 0, "W"), (D("1"), 2, 1, "C")]
    prefix = history(sample, D(1), 1, 2)
    assert prefix is not None and history(sample, D(".99"), 1, 2) is None
    assert prefix == history(sample + [(D("1.00001"), 3, 0, "W")], D(1), 1, 2)
    print("All 104 forecasts and 120 bound rows verified.")


if __name__ == "__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
