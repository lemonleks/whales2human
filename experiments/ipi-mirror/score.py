#!/usr/bin/env python3
"""Score B1-A-B2 within-click IPI accommodation from frozen plan.md.

Standard library only. DATA contains S19A/dswp-2014-2016-retagged-maor-2025.csv.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
D = Decimal
ZERO = D(0)
SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SOURCE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
THRESHOLD = D("1.005").ln()
NUMERIC_ZERO = D("1e-40")  # transcendental rounding only; 10^37 times below the effect gate
SEED = 20261224
DEVELOPMENT = [
    ("2014-04-16", "sw106a"), ("2014-04-24", "sw114b"),
    ("2014-04-29", "sw119b"), ("2015-03-02", "sw061b"),
    ("2015-03-19", "sw078a"), ("2015-03-26", "sw085a"),
    ("2015-03-31", "sw090b"),
]
LATER = [
    ("2015-04-01", "sw091b"), ("2015-04-07", "sw097a"),
    ("2015-04-10", "sw100b"), ("2016-04-12", "sw103a"),
    ("2016-04-24", "sw115b"), ("2016-05-12", "sw133b"),
    ("2016-05-13", "sw134a"),
]
EXCLUDED_TAGS = {"sw106a", "sw103a", "sw119a"}


def iso_date(value):
    day, month, year = value.strip().replace("/", "-").split("-")
    month = {"מרץ": "3", "מאי": "5"}.get(month, month)
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def decimal(value):
    try:
        return D(value.strip())
    except Exception:
        return None


def median(values):
    values = sorted(values)
    n = len(values)
    if not n:
        return None
    if n % 2:
        return values[n // 2]
    return (values[n // 2 - 1] + values[n // 2]) / 2


def coda_ipi(row):
    values = []
    for j in range(1, 41):
        value = decimal(row.get(f"IPI{j}", ""))
        if value is not None and ZERO < value < 20:
            values.append(value)
    return median(values) if len(values) >= 3 else None, len(values)


def load(root):
    path = root / SOURCE
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError(f"Unexpected S19A SHA-256: {digest}")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, raw in enumerate(csv.DictReader(handle), 2):
            focal = {"1.0": 1, "0.0": 0}.get(raw["Focal"].strip())
            start = decimal(raw["TsTo"])
            duration = decimal(raw["Duration"])
            ipi, n_ipi = coda_ipi(raw)
            gaps = [decimal(raw.get(f"ICI{j}", "")) for j in range(1, 41)]
            rows.append(dict(
                line=line, tag=raw["Tag"].strip(), rec=raw["REC"].strip(),
                date=iso_date(raw["Date"]), focal=focal, start=start,
                duration=duration, end=start + duration if start is not None and duration is not None else None,
                n=int(raw["nClicks"]), gaps=gaps, ipi=ipi, n_ipi=n_ipi,
            ))
    return rows


def dual_credits(rows):
    """Flag equal-length focal rows on different tags with every positive ICI within 2 ms."""
    focal_by_date = defaultdict(list)
    for row in rows:
        if row["focal"] == 1 and row["n"] >= 2:
            focal_by_date[row["date"]].append(row)
    flagged = set()
    comparisons = 0
    for group in focal_by_date.values():
        for a, b in itertools.combinations(group, 2):
            if a["tag"] == b["tag"] or a["n"] != b["n"]:
                continue
            comparisons += 1
            pairs = [(a["gaps"][j], b["gaps"][j]) for j in range(a["n"] - 1)]
            positive = [(x, y) for x, y in pairs if x is not None and y is not None and x > 0 and y > 0]
            if positive and all(abs(x - y) <= D("0.002") for x, y in positive):
                flagged.update((a["line"], b["line"]))
    return flagged, comparisons


def separation(x, a):
    return abs((x / a).ln())


def mirror(b1, a, b2):
    value = separation(b1["ipi"], a["ipi"]) - separation(b2["ipi"], a["ipi"])
    return ZERO if abs(value) < NUMERIC_ZERO else value


def flip_distribution(values):
    n = len(values)
    if n > 20:
        rng = random.Random(SEED)
        signs = ([1] * n for _ in range(2000))
        signs = [[1 if rng.random() < 0.5 else -1 for _ in values] for _ in range(2000)]
    else:
        signs = itertools.product((-1, 1), repeat=n)
    return [sum((s * v for s, v in zip(ss, values)), ZERO) / n for ss in signs]


def power_analysis(date_values, sequences, replicates=2000):
    if len(date_values) < 5 or sequences < 50:
        return dict(replicates=replicates, unsupported=True, null_detections=0,
                    effect_detections=0, numerical_failures=0)
    rng = random.Random(SEED)
    null_hits = effect_hits = failures = 0
    for _ in range(replicates):
        try:
            base = [v if rng.random() < 0.5 else -v for v in date_values]
            for alternative in (False, True):
                values = [v + THRESHOLD for v in base] if alternative else base
                observed = sum(values, ZERO) / len(values)
                flips = flip_distribution(values)
                p = D(sum(x >= observed for x in flips)) / len(flips)
                deletions = [sum((v for j, v in enumerate(values) if j != k), ZERO) / (len(values) - 1)
                             for k in range(len(values))]
                hit = observed >= THRESHOLD and p <= D("0.05") and all(v > 0 for v in deletions)
                if alternative:
                    effect_hits += hit
                else:
                    null_hits += hit
        except Exception:
            failures += 1
    return dict(replicates=replicates, unsupported=False,
                null_detections=null_hits, effect_detections=effect_hits,
                null_rate=null_hits / replicates, effect_rate=effect_hits / replicates,
                numerical_failures=failures, seed=SEED)


def build_sequences(rows, split, minimum_readings=3):
    wanted = DEVELOPMENT if split == "development" else LATER
    primary = dict(wanted)
    flagged, comparisons = dual_credits(rows)
    groups = defaultdict(list)
    funnel = Counter()
    for row in rows:
        funnel["raw_rows"] += 1
        if primary.get(row["date"]) != row["tag"] or row["tag"] in EXCLUDED_TAGS:
            funnel["off_primary_or_excluded_tag"] += 1
            continue
        if row["focal"] is None or row["start"] is None or row["duration"] is None \
                or row["duration"] <= 0 or row["ipi"] is None or row["n_ipi"] < minimum_readings:
            funnel["unusable_focal_time_duration_or_ipi"] += 1
            continue
        groups[(row["tag"], row["rec"])].append(row)
        funnel["retained_annotations"] += 1

    candidates = []
    for (tag, rec), group in sorted(groups.items()):
        group.sort(key=lambda r: (r["start"], r["line"]))
        for b1, a, b2 in zip(group, group[1:], group[2:]):
            if (b1["focal"], a["focal"], b2["focal"]) != (1, 0, 1):
                continue
            funnel["focal_triples"] += 1
            reason = None
            if not (b1["end"] < a["start"] and a["end"] < b2["start"]):
                reason = "overlap_or_tied_boundary"
            elif b2["start"] - b1["end"] > 60:
                reason = "over_60_seconds"
            elif b1["line"] in flagged or b2["line"] in flagged:
                reason = "dual_credit"
            if reason:
                funnel[reason] += 1
                continue
            decoys = [r for r in group if r["focal"] == 0 and r["line"] != a["line"]
                      and abs(r["n"] - a["n"]) <= 1
                      and abs(r["start"] - a["start"]) >= 120]
            if len(decoys) < 3:
                funnel["insufficient_decoys"] += 1
                continue
            actual = mirror(b1, a, b2)
            decoy_values = [mirror(b1, d, b2) for d in decoys]
            candidates.append(dict(
                tag=tag, rec=rec, date=b2["date"], lines=[b1["line"], a["line"], b2["line"]],
                actual=actual, decoys=decoy_values, decoy_median=median(decoy_values),
                delta=(ZERO if abs(actual - median(decoy_values)) < NUMERIC_ZERO
                       else actual - median(decoy_values)), decoy_count=len(decoys),
                near_b1=separation(b1["ipi"], a["ipi"]) <= D("1.02").ln(),
                near_b2=separation(b2["ipi"], a["ipi"]) <= D("1.02").ln(),
            ))
            funnel["scored"] += 1
    return candidates, funnel, dict(flagged_rows=len(flagged), focal_cross_tag_comparisons=comparisons)


def aggregate(sequences):
    by_date = defaultdict(list)
    for seq in sequences:
        by_date[seq["date"]].append(seq)
    dates = sorted(by_date)
    actual_means = [sum((s["actual"] for s in by_date[d]), ZERO) / len(by_date[d]) for d in dates]
    delta_means = [sum((s["delta"] for s in by_date[d]), ZERO) / len(by_date[d]) for d in dates]
    overall = sum(delta_means, ZERO) / len(dates) if dates else None
    raw = sum(actual_means, ZERO) / len(dates) if dates else None
    flips = flip_distribution(delta_means) if dates else []
    p = D(sum(x >= overall for x in flips)) / len(flips) if dates else None
    upper = sorted(flips)[math.ceil(0.95 * len(flips)) - 1] if dates else None
    deletions = {}
    for omitted in dates:
        kept = [v for d, v in zip(dates, delta_means) if d != omitted]
        deletions[omitted] = sum(kept, ZERO) / len(kept) if kept else None
    return dict(dates=dates, date_counts={d: len(by_date[d]) for d in dates},
                date_raw=dict(zip(dates, actual_means)), date_delta=dict(zip(dates, delta_means)),
                raw=raw, delta=overall, p=p, upper95=upper, deletions=deletions)


def jsonable(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


def run(root, split, minimum_readings=3):
    sequences, funnel, screen = build_sequences(load(root), split, minimum_readings)
    result = aggregate(sequences)
    counts = Counter()
    for seq in sequences:
        counts["actual_positive"] += seq["actual"] > 0
        counts["actual_zero"] += seq["actual"] == 0
        counts["actual_negative"] += seq["actual"] < 0
        counts["delta_positive"] += seq["delta"] > 0
        counts["delta_zero"] += seq["delta"] == 0
        counts["delta_negative"] += seq["delta"] < 0
        counts["near_b1"] += seq["near_b1"]
        counts["near_b2"] += seq["near_b2"]
    result.update(split=split, minimum_readings=minimum_readings, sequences=len(sequences),
                  funnel=dict(funnel), dual_credit_screen=screen, outcomes=dict(counts),
                  threshold=THRESHOLD)
    if split == "development" and minimum_readings == 3:
        result["power"] = power_analysis([result["date_delta"][d] for d in result["dates"]], len(sequences))
        reversed_sequences = [dict(s, actual=-s["actual"],
                                   delta=(ZERO if abs(-s["actual"] + s["decoy_median"]) < NUMERIC_ZERO
                                          else -s["actual"] + s["decoy_median"]))
                              for s in sequences]
        result["reverse_control"] = aggregate(reversed_sequences)
    enough = len(sequences) >= 50 and len(result["dates"]) >= 5
    deletion_positive = bool(result["deletions"]) and all(v > 0 for v in result["deletions"].values())
    support = (enough and result["raw"] > 0 and result["delta"] >= THRESHOLD
               and result["p"] <= D("0.05") and deletion_positive)
    if split == "development" and minimum_readings == 3:
        support = support and result["power"].get("effect_rate", 0) >= 0.8
    if support:
        verdict = "SUPPORTED_EXPLORATORY"
    elif enough and result["raw"] <= 0 and result["delta"] <= 0:
        verdict = "FAILED_PREDICTION"
    elif not enough or (split == "development" and minimum_readings == 3
                        and result["power"].get("effect_rate", 1) < 0.8):
        verdict = "INCONCLUSIVE_UNDERPOWERED"
    else:
        verdict = "INCONCLUSIVE"
    result["verdict"] = verdict
    result["largest_positive"] = [dict(tag=s["tag"], rec=s["rec"], lines=s["lines"], delta=s["delta"])
                                  for s in sorted(sequences, key=lambda s: s["delta"], reverse=True)[:5]]
    result["largest_negative"] = [dict(tag=s["tag"], rec=s["rec"], lines=s["lines"], delta=s["delta"])
                                  for s in sorted(sequences, key=lambda s: s["delta"])[:5]]
    return result


def test():
    assert median([D(1), D(2), D(3), D(4)]) == D("2.5")
    assert separation(D(3), D(2)) == separation(D(2), D(3))
    a, b = dict(ipi=D(3)), dict(ipi=D(2))
    assert mirror(a, b, a) == 0
    assert mirror(dict(ipi=D("3.0000000000000000000000000000000000000000000000001")), b, a) == 0
    assert set(flip_distribution([D(1), D(-2)])) == {D("-1.5"), D("0.5"), D("-0.5"), D("1.5")}
    assert THRESHOLD > 0 and D("1.02").ln() > THRESHOLD
    print(json.dumps(dict(tests="passed", threshold=THRESHOLD), default=jsonable))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?")
    parser.add_argument("--split", choices=("development", "later"), default="development")
    parser.add_argument("--minimum-readings", type=int, default=3)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        test()
        return
    if not args.data:
        parser.error("supply DATA or --test")
    print(json.dumps(jsonable(run(args.data, args.split, args.minimum_readings)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
