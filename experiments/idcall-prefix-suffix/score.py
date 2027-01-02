"""Replay the registered S19 prefix-span and closing-gap comparison."""
import argparse
import csv
import json
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean

PIN = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
HALF = Fraction(1, 2)
D = Decimal


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S19 IDcall v2")
    rows, dates, labels = defaultdict(list), defaultdict(set), defaultdict(set)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            counts["input"] += 1
            if row["recloc"].strip() != "CAR":
                counts["outside_car"] += 1
                continue
            group = row["grpvar"].strip()
            try:
                date = datetime.strptime(row["date"].strip(), "%m/%d/%Y").date()
                if date.year > 1995 or date.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                counts["date_excluded"] += 1
                continue
            if not group.isdecimal() or not int(group):
                counts["invalid_group"] += 1
                continue
            dates[date].add(group)
            labels[group].add(date)
            if row["nclicks"].strip() != "5":
                counts["other_length"] += 1
                continue
            try:
                gaps = tuple(D(row[f"ICI{i}"].strip()) for i in range(1, 5))
            except InvalidOperation:
                counts["invalid_gaps"] += 1
                continue
            if any(not gap.is_finite() or gap <= D(".015") for gap in gaps):
                counts["invalid_gaps"] += 1
                continue
            rows[date].append((line, group, gaps))
    components = {}
    for first in sorted(dates):
        if first in components:
            continue
        frontier = [first]
        while frontier:
            day = frontier.pop()
            if day not in components:
                components[day] = first
                frontier.extend(other for group in dates[day] for other in labels[group])
    return rows, components, counts


def select(days, dedup=True, guard=False):
    cells, losses = defaultdict(list), Counter()
    for date, rows in days.items():
        seen = []
        for line, group, gaps in rows:
            if dedup and any(all(abs(x-y) < D(".002") for x, y in zip(gaps, old))
                             for old in seen):
                losses["near_copies"] += 1
                continue
            seen.append(gaps)
            margin = gaps[3] - D("1.4") * gaps[2]
            if guard and abs(margin) <= D(".0024"):
                losses["boundary"] += 1
                continue
            cells[date, group].append((line, gaps[0] + gaps[1], margin > 0))
    eligible = {}
    for cell, rows in sorted(cells.items()):
        positive = sum(row[2] for row in rows)
        if len(rows) < 20 or min(positive, len(rows) - positive) < 3:
            losses["unsupported_strata"] += 1
            losses["unsupported_calls"] += len(rows)
        else:
            eligible[cell] = rows
    return eligible, losses


def auc(rows):
    negatives = sorted(span for _, span, flag in rows if not flag)
    points = sum(bisect_left(negatives, span) + bisect_right(negatives, span)
                 for _, span, flag in rows if flag)
    return Fraction(points, 2 * len(negatives) * (len(rows) - len(negatives)))


def direction(auc_value):
    return (auc_value > HALF) - (auc_value < HALF)


def held(blocks):
    if len(blocks) < 2:
        return {}, {}
    total = sum(blocks.values())
    signs = {key: direction((total - value) / (len(blocks) - 1))
             for key, value in blocks.items()}
    scores = {key: HALF + signs[key] * (value - HALF) for key, value in blocks.items()}
    return scores, signs


def by_component(cells, components):
    groups = defaultdict(list)
    for (date, group), rows in cells.items():
        groups[components[date]].append(auc(rows))
    return {key: mean(scores) for key, scores in sorted(groups.items())}


def measure(cells, components, permutations=False):
    blocks = by_component(cells, components)
    scores, signs = held(blocks)
    dates = len({date for date, _ in cells})
    calls = [row for rows in cells.values() for row in rows]
    observed = mean(scores.values()) if scores else None
    pooled = auc(calls) if calls else None
    omissions = {str(key): float(mean(held({k: v for k, v in blocks.items()
                                             if k != key})[0].values()))
                 for key in blocks} if len(blocks) >= 3 else {}
    result = {
        "calls": len(calls), "stretched": sum(row[2] for row in calls),
        "strata": len(cells), "dates": dates, "components": len(blocks),
        "coverage": dates >= 6 and len(blocks) >= 5,
        "pairs": sum(sum(flag for _, _, flag in rows) * sum(not flag for _, _, flag in rows)
                     for rows in cells.values()),
        "score": float(observed) if observed is not None else None,
        "pooled_auc_increasing": float(pooled) if pooled is not None else None,
        "pooled_best_direction": float(max(pooled, 1 - pooled)) if pooled is not None else None,
        "omissions": omissions,
        "components_detail": {
            str(key): {"increasing": float(value), "score": float(scores[key]),
                       "direction": signs[key]} for key, value in blocks.items() if key in scores
        },
        "strata_detail": [
            [str(date), len(rows), sum(row[2] for row in rows), float(auc(rows))]
            for (date, group), rows in cells.items()
        ],
    }
    if permutations and result["coverage"]:
        rng = Random(176297)
        extreme = 0
        for _ in range(999):
            shuffle = {}
            for cell, rows in cells.items():
                labels = [flag for _, _, flag in rows]
                rng.shuffle(labels)
                shuffle[cell] = [(line, span, flag) for (line, span, _), flag in zip(rows, labels)]
            shuffled, _ = held(by_component(shuffle, components))
            extreme += mean(shuffled.values()) >= observed
        result["tail"] = (1 + extreme) / 1000
    return result, signs


def save_misses(path, cells, components, signs):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("date", "stretched_row", "other_row", "pair_score"))
        for (date, _), rows in cells.items():
            if components[date] not in signs:
                continue
            sign = signs[components[date]]
            negatives = [(line, span) for line, span, flag in rows if not flag]
            for line, span, flag in rows:
                if flag:
                    for other, other_span in negatives:
                        difference = sign * (span - other_span)
                        if difference <= 0:
                            writer.writerow((date, line, other, 0 if difference < 0 else .5))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--misses", type=Path)
    args = parser.parse_args()
    rows, components, counts = read(args.source)
    native, losses = select(rows)
    main_result, signs = measure(native, components, permutations=True)
    results = {"intake": counts, "native": main_result | {"losses": losses}}
    for name, options in [("with_copies", {"dedup": False}), ("rounding_guard", {"guard": True})]:
        cells, losses = select(rows, **options)
        result, _ = measure(cells, components)
        results[name] = result | {"losses": losses}
    if not main_result["coverage"]:
        verdict = "coverage gap"
    elif main_result["score"] < .55 or main_result["tail"] > .05:
        verdict = "no support"
    elif (min(main_result["omissions"].values()) <= .50
          or any(not results[name]["coverage"] or results[name]["score"] <= .50
                 for name in ("with_copies", "rounding_guard"))):
        verdict = "unresolved stability"
    else:
        verdict = "supported on reused dates"
    print(json.dumps(results | {"verdict": verdict}, indent=2))
    if args.misses:
        save_misses(args.misses, native, components, signs)


if __name__ == "__main__":
    main()
