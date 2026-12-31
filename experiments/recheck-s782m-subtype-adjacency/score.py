"""Frozen catalogue-rank test. Use --details for an off-tree audit stream."""

import argparse
import csv
import datetime
import hashlib
import io
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
SECOND = set(range(135, 149)) | set(range(1032, 1039)) | {
    278, 279, 1029, 1030, 2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101,
}
FACTORS = (1, 1.25, 1.5, 2, 3, 4)
UNK = 0
LINKED = {"Pylos", "Veneti", "Zak", "Zante", "Zakpylos", "PylosVeneti", "PylosUNK"}


@dataclass(frozen=True)
class Mark:
    rank: int
    clicks: int
    unit: str
    label: int | None


@dataclass(frozen=True)
class Case:
    key: tuple
    target: int
    context: tuple
    block: str
    uid: str

    @property
    def day(self):
        return self.key[1]

    @property
    def fold(self):
        return self.key[0], self.day[:4], self.block if self.key[0] == "HEL" else ""


def alias(unit):
    if unit in LINKED:
        return "Pylos"
    if unit == "KeriUNK":
        return "Keri"
    return "" if unit.upper() in {"", "NA", "UNK", "UNKNOWN"} else unit


def join_overlaps(keys_to_members):
    components = []
    for members in keys_to_members.values():
        touching = [group for group in components if group & members]
        merged = set().union(members, *touching)
        components = [group for group in components if group not in touching] + [merged]
    return {member: min(group) for group in components for member in group}


def open_table(path, threshold):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("S782M digest mismatch")
    flows = Counter()
    files = defaultdict(list)
    units_by_date = defaultdict(set)
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        loc = row["loc"]
        if loc not in {"BAL", "HEL"}:
            flows["outside_regions"] += 1
            continue
        rank = int(row["codanum"])
        if rank in SECOND:
            flows["second_rows"] += 1
            continue
        day = datetime.date(*(int(row[field]) for field in ("year", "month", "day"))).isoformat()
        clicks = int(row["nclicks"])
        unit = alias(row["socunit"].strip())
        if unit and loc == "HEL":
            units_by_date[day].add(unit)
        label = None
        if clicks == 4 and row["codacontam"].strip() == "clean":
            try:
                value = float(row["codatype"])
                if value.is_integer() and value > 0 and (
                    threshold is None or float(row["codamax"]) >= threshold
                ):
                    label = int(value)
            except ValueError:
                pass
        files[loc, day, row["file"]].append(Mark(rank, clicks, unit, label))
    return files, join_overlaps(units_by_date), flows


def sorted_by_length(marks):
    counts = Counter(mark.clicks for mark in marks)
    if len(marks) < 10 or len(counts) < 2:
        return False
    decreasing_pairs = sum(counts[a] * counts[b] for a in counts for b in counts if a > b)
    observed = sum(a.clicks > b.clicks for a, b in zip(marks, marks[1:]))
    return 2 * len(marks) * observed < decreasing_pairs


def opportunities(files, components, flows):
    cases = []
    training_marks = []
    for key, marks in sorted(files.items()):
        loc, day, _ = key
        marks.sort(key=lambda mark: mark.rank)
        if len({mark.rank for mark in marks}) != len(marks):
            raise ValueError("duplicate rank within file")
        if sorted_by_length(marks):
            flows["sorted_files"] += 1
            continue
        named = {components[m.unit] for m in marks if m.unit} if loc == "HEL" else set()
        if loc == "HEL" and not named:
            flows["unknown_unit_files"] += 1
            continue
        block = f"{loc}:{min(named) if named else day[:4]}"
        training_marks.extend(
            (loc, day[:4], block, mark.label) for mark in marks if mark.label is not None
        )
        for i in range(2, len(marks)):
            triple = marks[i-2:i+1]
            if any(mark.clicks != 4 for mark in triple):
                flows["nonfour_triples"] += 1
                continue
            flows["four_triples"] += 1
            if any(mark.label is None for mark in triple):
                flows["unusable_type_triples"] += 1
                continue
            if marks[i-1].label == marks[i-2].label:
                flows["equal_cue_labels"] += 1
                continue
            context = tuple(
                mark.label for mark in reversed(marks[max(i-8, 0):i])
            )
            identifier = hashlib.sha256(
                json.dumps((*key, marks[i].rank), ensure_ascii=False).encode("utf-8")
            ).hexdigest()[:16]
            cases.append(Case(key, marks[i].label, context, block, identifier))
    return cases, training_marks


def prior_for(counts):
    denominator = sum(counts.values()) + 0.5 * (len(counts) + 1)
    return {label: (counts.get(label, 0) + 0.5) / denominator for label in (*counts, UNK)}


def features(case, prior):
    context = Counter(value if value in prior else UNK for value in case.context if value is not None)
    denom = sum(context.values()) + 4
    probabilities = {value: (context[value] + 4 * mass) / denom for value, mass in prior.items()}
    target = case.target if case.target in prior else UNK
    cues = case.context[:2] if all(value in prior for value in case.context[:2]) else (None, None)
    return probabilities, target, cues


def weighted_probability(masses, label, cue, factor):
    cue_mass = masses.get(cue, 0)
    return masses[label] * (factor if label == cue else 1) / (1 + (factor - 1) * cue_mass)


def fit_one(training, prior, rank):
    daily = defaultdict(list)
    for case in training:
        daily[case.day].append(features(case, prior))
    best_loss, best_factor = math.inf, None
    for factor in FACTORS:
        loss = sum(
            sum(-math.log(weighted_probability(mass, y, cues[rank], factor)) for mass, y, cues in records)
            / len(records) for records in daily.values()
        ) / len(daily)
        if loss < best_loss - 1e-12:
            best_loss, best_factor = loss, factor
    return best_factor


def predict(cases, marks, flows):
    folds = defaultdict(list)
    for case in cases:
        folds[case.fold].append(case)
    decisions = []
    settings = []
    for (region, year, held_unit), evaluation in sorted(folds.items()):
        counts = Counter(
            label for loc, yr, block, label in marks
            if loc == region and yr != year and block != held_unit
        )
        training = [
            c for c in cases if c.key[0] == region and c.day[:4] != year and c.block != held_unit
        ]
        if not counts or not training:
            flows["unscorable_folds"] += 1
            flows["unscored_cases"] += len(evaluation)
            continue
        prior = prior_for(counts)
        factors = tuple(fit_one(training, prior, rank) for rank in (0, 1))
        settings.append([region, year, held_unit, *factors])
        for case in evaluation:
            mass, target, cues = features(case, prior)
            positive = [
                {value: weighted_probability(mass, value, cue, factor) for value in mass}
                for cue, factor in ((None, 1), *zip(cues, factors))
            ]
            decisions.append({
                "id": case.uid, "day": case.day, "block": case.block, "region": region,
                "cue_seen": cues[0] is not None, "target_seen": target != UNK,
                "target": target, "probability": [p[target] for p in positive],
                "guess": [min(p, key=lambda value: (-p[value], value)) for p in positive],
            })
    return decisions, settings


def date_scores(decisions):
    totals = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for row in decisions:
        day = totals[row["day"]]
        day[0] += 1
        for i, prob in enumerate(row["probability"], 1):
            day[i] -= math.log(prob)
    return {key: [loss / count for loss in losses] for key, (count, *losses) in totals.items()}


def mean_losses(daily):
    return [sum(losses[i] for losses in daily.values()) / len(daily) for i in range(3)]


def gains(loss):
    return [loss[0] - loss[1], loss[2] - loss[1]]


def block_totals(details):
    date_blocks = defaultdict(set)
    date_regions = defaultdict(set)
    for row in details:
        date_blocks[row["day"]].add(row["block"])
        date_regions[row["day"]].add(row["region"])
    merged = join_overlaps(date_blocks)
    has_joint_date = any(len(regions) > 1 for regions in date_regions.values())
    pools = defaultdict(lambda: defaultdict(list))
    for date, values in date_scores(details).items():
        block = merged[min(date_blocks[date])]
        pools["pooled" if has_joint_date else block.split(":")[0]][block].append(values)
    return [
        [[len(rows), *(sum(row[i] for row in rows) for i in range(3))]
         for _, rows in sorted(groups.items())]
        for _, groups in sorted(pools.items())
    ], has_joint_date


def bootstrap(details):
    pools, joint = block_totals(details)
    rng = random.Random(2929)
    draws = [[], []]
    for _ in range(10_000):
        picked = [blocks[rng.randrange(len(blocks))] for blocks in pools for _ in blocks]
        n = sum(row[0] for row in picked)
        estimates = gains([sum(row[i] for row in picked) / n for i in range(1, 4)])
        for accumulator, estimate in zip(draws, estimates):
            accumulator.append(estimate)
    intervals = [[sorted(draw)[i] for i in (249, 9749)] for draw in draws]
    return intervals, joint


def score(path, confidence):
    files, units, flows = open_table(path, confidence)
    cases, marks = opportunities(files, units, flows)
    decisions, factors = predict(cases, marks, flows)
    dates = date_scores(decisions)
    informative = [r for r in decisions if r["cue_seen"]]
    regions = ("BAL", "HEL")
    local = {loc: [r for r in decisions if r["region"] == loc] for loc in regions}
    blocks = sorted({r["block"] for r in decisions})
    info_blocks = {loc: len({r["block"] for r in informative if r["region"] == loc}) for loc in regions}
    info_dates = len({r["day"] for r in informative})
    covered = len(informative) >= 100 and info_dates >= 12 and min(info_blocks.values()) >= 5
    loss = mean_losses(dates) if dates else None
    effects = gains(loss) if loss else None
    intervals, joint = bootstrap(decisions) if decisions else (None, False)
    leave_block = {
        block: gains(mean_losses(date_scores([r for r in decisions if r["block"] != block])))
        for block in blocks if len(blocks) > 1
    }
    failures = sum(r["target"] != r["guess"][1] for r in decisions)
    verdict = "unresolved"
    if covered:
        if min(effects) >= 0.01 and min(lo for lo, _ in intervals) > 0 and all(
            min(value) > 0 for value in leave_block.values()
        ):
            verdict = "positive_catalogue_gain"
        elif min(hi for _, hi in intervals) < 0.01:
            verdict = "planned_gain_failed"
    report = {
        "n": len(decisions), "dates": len(dates), "informative": len(informative),
        "informative_dates": info_dates, "informative_blocks": info_blocks,
        "unknown_cues": len(decisions) - len(informative),
        "unknown_targets": sum(not r["target_seen"] for r in decisions),
        "rank_one_misses": failures, "loss": loss, "gains": effects, "intervals": intervals,
        "joined_regions_for_bootstrap": joint, "coverage_pass": covered, "verdict": verdict,
        "regions": {k: {"decisions": len(v), "dates": len(date_scores(v)), "gains": (
            gains(mean_losses(date_scores(v))) if v else None
        )} for k, v in local.items()},
        "leave_block": leave_block, "flow": dict(flows),
    }
    return report, {"rows": decisions, "factors": factors}


def synthetic():
    cases = [
        Case(("BAL", f"2000-01-{index + 1:02}", "test"), target, cues, "BAL:2000", str(index))
        for index, (target, cues) in enumerate(
            [(41, (41, 42)), (42, (42, 41))] * 4 + [(41, (42, 41)), (42, (41, 42))] * 4
        )
    ]
    prior = prior_for({41: 10, 42: 10})
    assert fit_one(cases[:8], prior, 0) == 4 and fit_one(cases[:8], prior, 1) == 1
    assert fit_one(cases, prior, 0) == fit_one(cases, prior, 1) == 1
    print("Synthetic rank-one gain and balanced tie verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--details", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        synthetic()
        return
    if args.csv is None:
        parser.error("the pinned catalogue path is required")
    primary, detail = score(args.csv, 0.80)
    sensitivity, sensitivity_detail = score(args.csv, None)
    result = {"primary": primary, "clean_only": sensitivity}
    if args.details:
        result["audit"] = {"primary": detail, "clean_only": sensitivity_detail}
    print(json.dumps(result, sort_keys=True, indent=None if args.details else 2))


if __name__ == "__main__":
    main()
