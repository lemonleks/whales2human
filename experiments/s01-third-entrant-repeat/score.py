"""Frozen S01 third-entry comparison. Keep --details outside the checkout."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import mean, median

NS = 10**9
MS2 = 2_000_000
DATES = {"sw114a": "2014-04-24", "sw061b": "2015-03-02",
         "sw078a": "2015-03-19", "sw085a": "2015-03-26"}
COMPOSITE = {"sw061b002", "sw061b003", "sw061b004"}
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
AUDIT = {106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376, 1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657, 1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254, 2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838, 2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641}


@dataclass(frozen=True)
class Mark:
    line: int
    role: int
    gaps: tuple
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


def read(path, digest):
    path = Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Digest mismatch for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def ticks(value, exact=True):
    scaled = Decimal(value) * NS
    number = int(scaled)
    if exact and number != scaled:
        raise ValueError("S01 timestamp or interval is not an exact nanosecond")
    return number


def load(dialogues, boundaries):
    records = defaultdict(list)
    for line, row in read(dialogues, S01_SHA):
        rec = row["REC"]
        if rec[:6] not in DATES:
            continue
        count, role = int(row["nClicks"]), int(row["Whale"])
        gaps = tuple(ticks(row[f"ICI{i}"]) for i in range(1, count))
        if min(count, role, *gaps) <= 0:
            raise ValueError(f"Invalid S01 value at CSV line {line}")
        clicks = tuple(itertools.accumulate(gaps, initial=ticks(row["TsTo"])))
        records[rec].append(Mark(line, role, gaps, clicks))
    s19a = [(ticks(row["TsTo"], exact=False), line, row)
            for line, row in read(boundaries, S19A_SHA)
            if row["Tag"].casefold() == "sw061b"]
    return records, s19a


def bout(mark, s19a):
    candidates = [(line, row) for start, line, row in s19a
                  if abs(start - mark.start) <= MS2]
    if any(line in AUDIT for line, _ in candidates):
        return None
    usable = []
    for _, row in candidates:
        if row["Bout"]:
            value = Decimal(row["Bout"])
            if value.is_finite() and value == value.to_integral_value():
                usable.append((int(value), row))
    options = {value for value, _ in usable}
    if len(options) > 1:
        options = {value for value, row in usable
                   if Decimal(row["nClicks"]) == len(mark.clicks)
                   and all(row[f"ICI{i}"] and abs(ticks(row[f"ICI{i}"], exact=False) - gap) <= MS2
                           for i, gap in enumerate(mark.gaps[:2], 1))}
    return next(iter(options)) if len(options) == 1 else None


def scope_ids(rec, marks, s19a):
    previous, scope = None, -1
    scopes = []
    for mark in marks:
        key = None if mark.line in {52, 129} else (
            bout(mark, s19a) if rec in COMPOSITE else 0)
        if key != previous:
            scope += 1
        scopes.append(None if key is None else scope)
        previous = key
    return scopes


def make_clean(marks):
    starts = Counter(mark.start for mark in marks)
    timeline = sorted((time, mark.line) for mark in marks for time in mark.clicks)
    times = [time for time, _ in timeline]

    def clean(mark, cutoff):
        if starts[mark.start] != 1:
            return False
        pos = bisect_left(times, mark.start)
        while pos < len(times) and times[pos] <= cutoff:
            time, line = timeline[pos]
            if start_of[line] < mark.start:
                return False
            pos += 1
        for time in mark.clicks:
            if time > cutoff:
                break
            pos = bisect_left(times, time - MS2)
            while pos < len(times) and times[pos] <= min(time + MS2, cutoff):
                if timeline[pos][1] != mark.line:
                    return False
                pos += 1
        return True

    start_of = {mark.line: mark.start for mark in marks}
    return clean


def features(marks, scopes, i, clean):
    a, b, x = marks[i-2:i+1]
    history = [mark for j, mark in enumerate(marks[:i])
               if scopes[j] == scopes[i] and x.start - 30*NS <= mark.start
               and mark.end < x.start and clean(mark, x.end)]
    own = [mark.start for mark in history if mark.role == x.role]
    gaps = [right-left for left, right in itertools.pairwise(own) if right > left]
    lags = (b.start-a.start, x.start-b.start, x.end-x.start)
    clocks = (x.start-own[-1] if own else 30*NS, median(gaps[-3:]) if gaps else 30*NS)
    return [math.log1p(len(own)), math.log1p(len(history)),
            *(math.log1p(value / NS) for value in (*clocks, *lags)),
            math.log1p(len(x.clicks)), int(not own), int(not gaps)]


def opportunities(records, s19a):
    cases = []
    for rec, marks in sorted(records.items()):
        marks.sort(key=lambda mark: (mark.start, mark.line))
        scopes = scope_ids(rec, marks, s19a)
        clean = make_clean(marks)
        for i in range(2, len(marks)):
            a, b, x = marks[i-2:i+1]
            case = dict(date=DATES[rec[:6]], rec=rec, scope=scopes[i],
                        lines=[a.line, b.line, x.line], entry=int(x.role != a.role),
                        start=a.start, t=x.end)
            cases.append(case)
            if scopes[i] is None or scopes[i-2:i] != [scopes[i]]*2:
                case["status"] = "scope"
            elif a.role == b.role or x.role == b.role:
                case["status"] = "roles"
            elif any(len(m.clicks) < 2 for m in (a, b, x)):
                case["status"] = "single_click"
            elif not (0 < b.start-a.start <= 5*NS and 0 < x.start-b.start <= 5*NS):
                case["status"] = "anchor_lags"
            elif i+1 < len(marks) and marks[i+1].start <= x.end:
                case["status"] = "start_through_cutoff"
            elif not all(clean(mark, x.end) for mark in (a, b, x)):
                case["status"] = "anchor_conflict"
            elif any(len(left.gaps) >= 4 and len(right.gaps) >= 4
                     and all(abs(l-r) <= MS2 for l, r in zip(left.gaps[:4], right.gaps[:4]))
                     for left, right in itertools.combinations((a, b, x), 2)):
                case["status"] = "prefix_copy"
            else:
                case["features"] = features(marks, scopes, i, clean)
                if i+1 == len(marks) or scopes[i+1] != scopes[i]:
                    case["status"] = "followup_scope"
                else:
                    target = marks[i+1]
                    case["target"] = target.line
                    if target.start > x.end + 8*NS:
                        case["status"] = "followup_late"
                    elif not clean(target, target.end):
                        case["status"] = "followup_conflict"
                    else:
                        case["status"] = "scored"
                        case["repeat"] = int(target.role == x.role)
    return cases


def solve(matrix, rhs):
    aug = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for j in range(len(rhs)):
        pivot = max(range(j, len(rhs)), key=lambda i: abs(aug[i][j]))
        aug[j], aug[pivot] = aug[pivot], aug[j]
        scale = aug[j][j]
        aug[j] = [v/scale for v in aug[j]]
        for i, row in enumerate(aug):
            if i != j:
                factor = row[j]
                aug[i] = [v - factor*u for v, u in zip(row, aug[j])]
    return [row[-1] for row in aug]


def fit(train, test, added):
    counts = Counter(c["date"] for c in train)
    weights = [1 / (len(counts)*counts[c["date"]]) for c in train]
    cols = [c["features"] + ([c["entry"]] if added else []) for c in train]
    centers = [math.fsum(w*v for w, v in zip(weights, col)) for col in zip(*cols)]
    scales = [math.sqrt(math.fsum(w*(v-center)**2 for w, v in zip(weights, col)))
              if min(col) < max(col) else 0 for col, center in zip(zip(*cols), centers)]

    def transform(values):
        return [1.0] + [(v-center)/scale if scale else 0.0
                        for v, center, scale in zip(values, centers, scales)]

    z = [transform(row) for row in cols]
    transposed = list(zip(*z))
    matrix = [[math.fsum(w*x*y for w, x, y in zip(weights, ci, cj))
               + (0.05 if i == j and i else 0.0) for j, cj in enumerate(transposed)]
              for i, ci in enumerate(transposed)]
    rhs = [math.fsum(w*v*c["repeat"] for w, v, c in zip(weights, col, train))
           for col in transposed]
    beta = solve(matrix, rhs)
    probs = [min(1, max(0, math.fsum(b*z for b, z in zip(
        beta, transform(c["features"] + ([c["entry"]] if added else [])))))) for c in test]
    return probs, beta[-1] if added else None


def evaluate(cases):
    groups = defaultdict(list)
    for case in cases:
        if case["status"] == "scored":
            groups[case["date"]].append(case)
    folds = {}
    scores = []
    for date, test in sorted(groups.items()):
        train = [c for d, group in groups.items() if d != date for c in group]
        if (len(groups) < 3 or len({c["entry"] for c in test}) < 2
                or len({c["entry"] for c in train}) < 2 or len({c["repeat"] for c in train}) < 2):
            continue
        base, _ = fit(train, test, False)
        aug, slope = fit(train, test, True)
        folds[date] = dict(
            control=sum(c["entry"] == 0 for c in test), entry=sum(c["entry"] == 1 for c in test),
            base=mean((c["repeat"]-p)**2 for c, p in zip(test, base)),
            augmented=mean((c["repeat"]-p)**2 for c, p in zip(test, aug)), coefficient=slope)
        scores.extend(dict(lines=c["lines"], predicted=[p, q], repeat=c["repeat"])
                      for c, p, q in zip(test, base, aug))
    base = mean(f["base"] for f in folds.values()) if folds else None
    aug = mean(f["augmented"] for f in folds.values()) if folds else None
    return dict(folds=folds, base=base, augmented=aug,
                gain=None if base is None else base-aug, scores=scores)


def disjoint(cases):
    stop = {}
    for c in cases:
        if "features" not in c:
            continue
        key = c["rec"], c["scope"]
        if key not in stop or c["start"] > stop[key]:
            yield c
            stop[key] = c["t"] + 8*NS


def analyze(dialogues, boundaries):
    cases = opportunities(*load(dialogues, boundaries))
    primary = evaluate(cases)
    omit = evaluate([c for c in cases if c["date"] != "2015-03-02"])
    thin = evaluate(list(disjoint(cases)))
    f = primary["folds"]
    supported = len(f) >= 3 and all(sum(x[k] for x in f.values()) >= 10 for k in ("control", "entry"))
    verdict = "unresolved"
    if supported and primary["gain"] <= 0:
        verdict = "update failed"
    elif (supported and primary["gain"] > 0 and all(x["coefficient"] > 0 for x in f.values())
          and all(panel["gain"] is not None and panel["gain"] > 0 for panel in (omit, thin))):
        verdict = "exploratory candidate"
    return dict(cases=cases, primary=primary, omit_march2=omit, disjoint=thin, verdict=verdict)


def display(report):
    cases = report["cases"]
    for date in DATES.values():
        group = [case for case in cases if case["date"] == date]
        counts = dict(sorted(Counter(c["status"] for c in group).items()))
        rates = []
        for entry in (0, 1):
            issued = [c for c in group if c["entry"] == entry and "features" in c]
            outcomes = [c["repeat"] for c in issued if c["status"] == "scored"]
            rates.append(f"{sum(outcomes)}/{len(outcomes)} ({len(issued)} issued)")
        print(f"{date}: ABA {rates[0]}, ABC {rates[1]}; {counts}")
    for name in ("primary", "omit_march2", "disjoint"):
        panel = report[name]
        print(f"{name}: {len(panel['folds'])} folds; Brier {panel['base']} -> {panel['augmented']}; gain {panel['gain']}")
        for date, fold in panel["folds"].items():
            print(f"  {date}: {fold}")
    print("Verdict:", report["verdict"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues")
    parser.add_argument("boundaries")
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    analysis = analyze(args.dialogues, args.boundaries)
    display(analysis)
    if args.details:
        args.details.write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
