"""Reconstruct simultaneous playbacks and calculate the frozen contrast."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import mean

INPUT = Path("../private/data.Camerlenghi et al.2023.csv")
DIGEST = "a62a502d4ddca304bd3c311e8c46bc0af849ce6d29ff810580d3eb21439824eb"
CORE, COMMUNITY, UNFAMILIAR = "CORE-UNIT", "COMMUNITY", "UNFAMILIAR"
FIELDS = (
    "GROUP", "DATE.EXPERIMENT", "TIME", "ORDER", "CALLER.ID",
    "FAMILIARITY", "FOCAL.ID", "ORDERED.RESPONSE",
)


@dataclass(frozen=True)
class Playback:
    group: str
    day: int
    time: int
    order: int
    caller: str
    tier: str
    y: Fraction


def present(value):
    return value not in ("", "NA")


def integer(value):
    return int(value) if re.fullmatch(r"[+-]?[0-9]+", value) else -1


def endpoint(value):
    try:
        score = Decimal(value)
    except InvalidOperation:
        return None
    return int(score) if score.is_finite() and score in range(4) else None


def read_playbacks(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("input SHA-256 mismatch")
    schedule = defaultdict(list)
    exclusions = []
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        header = next(reader)
        if any(header.count(field) != 1 for field in FIELDS):
            raise ValueError("missing or ambiguous source column")
        columns = [header.index(field) for field in FIELDS]
        for row in reader:
            line = reader.line_num
            if len(row) != len(header):
                raise ValueError(f"bad CSV field count on line {line}")
            counts["raw_rows"] += 1
            group, day, time, order, caller, tier, focal, response = (
                row[index].strip() for index in columns
            )
            day, time, order = map(integer, (day, time, order))
            if present(group) and day >= 0 and 0 <= time < 1440 and 1 <= order <= 3:
                schedule[group, day, time, order].append((caller, tier, focal, response, line))
            else:
                exclusions.append({"reason": "invalid key", "lines": [line]})
    counts["playback_keys"] = len(schedule)
    orders = Counter((g, o) for g, _, _, o in schedule)
    times = Counter((g, d, t) for g, d, t, _ in schedule)
    by_group = defaultdict(list)
    for g, d, t, o in schedule:
        by_group[g].append((d, t, o))
    close_groups = set()
    for group, stamps in by_group.items():
        chronological = sorted(stamps)
        if [order for _, _, order in chronological] != sorted(order for _, _, order in stamps):
            counts["chronology_reversal_groups"] += 1
        for (earlier, _, _), (later, _, _) in zip(chronological, chronological[1:]):
            if later - earlier < 5:
                close_groups.add(group)
    counts["short_spacing_groups"] = len(close_groups)

    plays = []
    cases = []
    for key, rows in sorted(schedule.items()):
        group, day, time, order = key
        sources = {(caller, tier) for caller, tier, *_ in rows}
        if len(sources) != 1 or any(
            not present(caller) or tier not in (CORE, COMMUNITY, UNFAMILIAR)
            for caller, tier in sources
        ):
            reason = "mixed or missing caller/tier"
        elif orders[group, order] > 1 or times[group, day, time] > 1:
            reason = "conflicting playback key"
        else:
            reason = None
        if reason:
            exclusions.append({"key": key, "reason": reason, "lines": [row[-1] for row in rows]})
            continue

        caller, tier = next(iter(sources))
        roster = defaultdict(list)
        for _, _, focal, response, line in rows:
            if not present(focal) or focal == caller:
                reason = "missing focal" if not present(focal) else "own call"
                exclusions.append({"key": key, "reason": reason, "lines": [line]})
                continue
            roster[focal].append((response, line))
        eligible = []
        for focal, entries in sorted(roster.items()):
            values = {endpoint(value) for value, _ in entries}
            lines = [line for _, line in entries]
            counts["excess_repeated_focal_rows"] += len(entries) - 1
            if len(values) != 1 or None in values:
                exclusions.append({"key": key, "focal": focal, "reason": "invalid or conflicting score", "lines": lines})
                continue
            eligible.append({"focal": focal, "score": next(iter(values)), "lines": lines})
        if not eligible:
            exclusions.append({"key": key, "reason": "empty eligible roster", "lines": []})
            continue
        high = sum(entry["score"] >= 2 for entry in eligible)
        y = Fraction(high, len(eligible))
        plays.append(Playback(group, day, time, order, caller, tier, y))
        cases.append({"key": key, "caller": caller, "tier": tier, "high": high, "n": len(eligible), "y": str(y), "roster": eligible})
    return plays, counts, exclusions, cases, close_groups


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def subtract_projection(values, basis, norm):
    scale = dot(values, basis) / norm
    return [value - scale * basis_value for value, basis_value in zip(values, basis)]


def contrast(plays):
    columns = [
        [Fraction(getattr(play, field) == level) for play in plays]
        for field in ("group", "caller", "order")
        for level in sorted({getattr(play, field) for play in plays})
    ]
    columns.append([Fraction(play.tier == COMMUNITY) for play in plays])
    basis = []
    for column in columns:
        for vector, norm in basis:
            column = subtract_projection(column, vector, norm)
        if (norm := dot(column, column)):
            basis.append((column, norm))
    z = [Fraction(play.tier == CORE) for play in plays]
    residual = z[:]
    for vector, norm in basis:
        residual = subtract_projection(residual, vector, norm)
    if not (norm := dot(residual, residual)):
        return None, [], len(basis)
    weights = [value / norm for value in residual]
    return dot(weights, [play.y for play in plays]), weights, len(basis)


def components(plays):
    neighbours = defaultdict(set)
    for play in plays:
        g, c = ("group", play.group), ("caller", play.caller)
        neighbours[g].add(c)
        neighbours[c].add(g)
    remaining = set(neighbours)
    sizes = []
    while remaining:
        root = remaining.pop()
        frontier = [root]
        component = {root}
        while frontier:
            for node in neighbours[frontier.pop()] & remaining:
                component.add(node)
                frontier.append(node)
                remaining.remove(node)
        edges = sum(("group", play.group) in component for play in plays)
        groups = sum(kind == "group" for kind, _ in component)
        sizes.append((groups, len(component) - groups, edges))
    return sorted(sizes)


def raw(plays):
    levels = [[play.y for play in plays if play.tier == tier] for tier in (CORE, UNFAMILIAR)]
    core, unfamiliar = [mean(level) if level else None for level in levels]
    difference = core - unfamiliar if core is not None and unfamiliar is not None else None
    return core, unfamiliar, difference


def deletion_scales(refits):
    if len(refits) < 2 or any(value is None for value in refits):
        return None, None
    average = mean(refits)
    variance = Fraction(len(refits) - 1, len(refits)) * sum((value - average)**2 for value in refits)
    scale = math.sqrt(variance)
    return scale, 2.571 * scale


def audit(plays, close_groups):
    beta, weights, rank = contrast(plays)
    graph = components(plays)
    layout = Counter((p.order, p.tier) for p in plays)
    result = {
        "eligible_playbacks": len(plays),
        "groups": len({p.group for p in plays}),
        "callers": len({p.caller for p in plays}),
        "days": len({p.day for p in plays}),
        "order_tier": {str(o): {tier: layout[o, tier] for tier in (CORE, COMMUNITY, UNFAMILIAR)} for o in (1, 2, 3)},
        "graph_components_group_caller_edge": graph,
        "graph_cycle_rank": sum(edges - groups - callers + 1 for groups, callers, edges in graph),
        "baseline_rank": rank,
        "raw": raw(plays),
        "beta": beta,
        "nonzero_playbacks": sum(bool(weight) for weight in weights),
    }
    by_dimension = {}
    private_deletions = {}
    for dimension in ("group", "caller", "day"):
        ids = sorted({getattr(p, dimension) for p in plays})
        mass = {key: Fraction(0) for key in ids}
        for play, weight in zip(plays, weights):
            mass[getattr(play, dimension)] += abs(weight)
        total_mass = sum(mass.values())
        refits, raw_refits = [], []
        for key in ids:
            subset = [play for play in plays if getattr(play, dimension) != key]
            refit, _, _ = contrast(subset)
            refits.append(refit)
            raw_refits.append(raw(subset))
        private_deletions[dimension] = dict(zip(ids, refits))
        defined = [value for value in refits if value is not None]
        entry = {
            "nonzero_units": sum(bool(value) for value in mass.values()),
            "largest_absolute_weight_share": max(mass.values()) / total_mass if total_mass else None,
            "deletion_failures": len(ids) - len(defined),
            "deletion_range": (min(defined), max(defined)) if defined else None,
        }
        if dimension != "day":
            entry["beta_scale"], entry["beta_halfwidth"] = deletion_scales(refits)
            entry["raw_scales"] = [deletion_scales(values) for values in zip(*raw_refits)]
        by_dimension[dimension] = entry
    result["deletions"] = by_dimension

    spaced = [play for play in plays if play.group not in close_groups]
    spacing_beta, spacing_weights, spacing_rank = contrast(spaced)
    result["spacing"] = {
        "playbacks": len(spaced), "groups": len({p.group for p in spaced}),
        "callers": len({p.caller for p in spaced}), "baseline_rank": spacing_rank,
        "beta": spacing_beta, "nonzero_playbacks": sum(bool(w) for w in spacing_weights),
        "nonzero_groups": len({p.group for p, w in zip(spaced, spacing_weights) if w}),
        "nonzero_callers": len({p.caller for p, w in zip(spaced, spacing_weights) if w}),
    }
    units = [by_dimension[dimension] for dimension in ("group", "caller")]
    floor = beta is not None and all(
        row["nonzero_units"] >= 6 and row["largest_absolute_weight_share"] <= Fraction(1, 3)
        and row["deletion_failures"] == 0
        for row in units
    )
    result["support_floor"] = floor
    result["verdict"] = "aliased" if beta is None else "unresolved"
    if beta is not None:
        positive_mass = sum(w for w in weights if w > 0)
        result["positive_weight_mass"] = positive_mass
        result["weighted_endpoint_means"] = (
            sum(w * p.y for p, w in zip(plays, weights) if w > 0) / positive_mass,
            sum(-w * p.y for p, w in zip(plays, weights) if w < 0) / positive_mass,
        )
        halfwidths = [row["beta_halfwidth"] for row in units]
        if all(value is not None for value in halfwidths):
            width = max(halfwidths)
            result["uncertainty_envelope"] = (float(beta) - width, float(beta) + width)
            if floor and beta >= Fraction(1, 10) and float(beta) > width and all(row["deletion_range"][0] > 0 for row in units):
                result["verdict"] = "positive direction supported"
            if floor and beta <= Fraction(-1, 10) and float(beta) < -width and all(row["deletion_range"][1] < 0 for row in units):
                result["verdict"] = "reverse direction supported"
    return result, weights, private_deletions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    plays, counts, exclusions, cases, close_groups = read_playbacks(args.input)
    result, weights, deletions = audit(plays, close_groups)
    counts["eligible_focal_opportunities"] = sum(case["n"] for case in cases)
    counts["high_focal_responses"] = sum(case["high"] for case in cases)
    counts["exclusions"] = dict(Counter(item["reason"] for item in exclusions))
    print(json.dumps({"reconstruction": counts, "audit": result}, default=str, indent=2))
    if args.cases:
        for index, case in enumerate(cases):
            case["weight"] = str(weights[index]) if weights else None
        evidence = {"playbacks": cases, "exclusions": exclusions, "deletions": deletions,
                    "short_spacing_groups": sorted(close_groups)}
        args.cases.write_text(json.dumps(evidence, default=str, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
