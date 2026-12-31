"""Score the frozen T-680 unordered pair comparison."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import csv
import json
from pathlib import Path
import random

DIGEST = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}


def components(nodes, edges):
    neighbor = {node: set() for node in nodes}
    for edge in edges:
        if edge:
            first = min(edge)
            neighbor[first].update(edge)
            for node in edge:
                neighbor[node].add(first)
    membership = {}
    for node in sorted(nodes):
        if node in membership:
            continue
        pending = [node]
        component = set()
        while pending:
            member = pending.pop()
            if member not in component:
                component.add(member)
                pending.extend(neighbor[member] - component)
        membership.update(dict.fromkeys(component, node))
    return membership


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S02 v2 digest mismatch")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = [
            {k: v.strip() if v.strip() != "#N/A" else "" for k, v in r.items()}
            for r in csv.DictReader(handle)
        ]
    by_repertoire = defaultdict(set)
    bad_repertoires, days = set(), set()
    dated = []
    rejected = Counter()
    for row in rows:
        group = row["grpvar"]
        try:
            day = date.fromisoformat(row["date"])
            if day.isoformat() != row["date"] or day.year != int(row["year"]):
                raise ValueError("inconsistent date")
        except ValueError:
            if group:
                bad_repertoires.add(group)
            rejected["date"] += 1
            continue
        days.add(day)
        if group:
            by_repertoire[group].add(day)
        dated.append((day, row))

    day_link = components(days, by_repertoire.values())
    barred = {day_link[d] for r in bad_repertoires for d in by_repertoire[r]}
    component_years = defaultdict(set)
    for day, representative in day_link.items():
        component_years[representative].add(day.year)
    year_link = components({d.year for d in days}, component_years.values())

    panels = defaultdict(Counter)
    seen = set()
    for day, row in dated:
        root = day_link[day]
        if root in barred:
            rejected["linked_to_bad_date"] += 1
            continue
        area, clan, form, grp, number = (
            row[k] for k in ("loc", "clan_name", "coda_type", "grpvar", "coda_number")
        )
        try:
            count = int(row["nclicks"])
        except ValueError:
            count = 0
        if not all((area, form, grp, number)) or clan not in CLANS or not 3 <= count <= 10:
            rejected["fields"] += 1
            continue
        key = day, grp, number
        if key in seen:
            rejected["duplicate_key"] += 1
            continue
        seen.add(key)
        panels[day, area, clan, count][form] += 1

    cutoff = {d: (min(component_years[root]), max(component_years[root]))
              for d, root in day_link.items()}
    return panels, cutoff, year_link, rejected


def match_fraction(counts):
    n = counts.total()
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def dot(left, right):
    return sum(value * right.get(form, 0) for form, value in left.items())


def donor_stats(by_date, days):
    centroid = Counter()
    within, squares = 0.0, 0.0
    for day in days:
        vectors = by_date[day]
        p = Counter()
        for counts in vectors:
            weight = 1 / (counts.total() * len(vectors))
            p.update({form: n * weight for form, n in counts.items()})
        centroid.update(p)
        within += sum(map(match_fraction, vectors)) / len(vectors)
        squares += dot(p, p)
    m = len(days)
    total_sq = dot(centroid, centroid)
    between = (total_sq - squares) / (m * (m - 1))
    return total_sq / (m * m), within / m - between


def cases(panels, cutoff, floor=8, coarse=False):
    filtered = {}
    exclusions = Counter()
    for key, counts in sorted(panels.items()):
        day = key[0]
        if coarse and date(1992, 6, 1) <= day <= date(1993, 4, 30):
            exclusions["coarse_cells"] += 1
        elif counts.total() < floor:
            exclusions["small_cells"] += 1
        else:
            filtered[key] = counts

    scores = []
    for (day, area, clan, count), target in filtered.items():
        local, away = defaultdict(list), defaultdict(list)
        for (d, a, c, k), source in filtered.items():
            if k != count or cutoff[d][1] >= cutoff[day][0]:
                continue
            if a != area and c == clan:
                away[d].append(source)
            elif a == area and c != clan:
                local[d].append(source)
        m = min(30, len(local), len(away))
        pairs = [sorted(pool, reverse=True)[:m] for pool in (away, local)]
        if m < 4 or any(len({d.year for d in pool}) < 2 for pool in pairs):
            exclusions["donor_support"] += 1
            continue
        baseline, clan_excess = donor_stats(away, pairs[0])
        _, area_excess = donor_stats(local, pairs[1])
        clan_forecast, area_forecast = (max(0, min(1, baseline + extra))
                                        for extra in (clan_excess, area_excess))
        observed = match_fraction(target)
        losses = tuple(p * p + observed * (1 - 2 * p)
                       for p in (baseline, clan_forecast, area_forecast))
        scores.append((day, area, clan, count, target.total(), losses))
    return scores, exclusions


def date_losses(scores):
    groups = defaultdict(list)
    for day, *_, losses in scores:
        groups[day].append(losses)
    return {d: tuple(sum(values) / len(group) for values in zip(*group))
            for d, group in groups.items()}


def gains(losses):
    return losses[0] - losses[1], losses[2] - losses[1]


def mean_loss(values):
    return tuple(sum(col) / len(col) for col in zip(*values))


def quantile(xs, fraction):
    at = fraction * (len(xs) - 1)
    index = int(at)
    return xs[index] + (at - index) * (xs[index + 1] - xs[index])


def verdict(results, enough):
    if not enough:
        return "INSUFFICIENT_COVERAGE"
    intervals = results["intervals"]
    if (min(results["gains"]) >= 0.001 and min(i[0] for i in intervals) > 0
            and all(g is not None and min(g) > 0 for g in results["omission_gains"])):
        return "SUPPORTED_ON_SPENT_CATALOGUE"
    if min(i[1] for i in intervals) < 0.001:
        return "USEFUL_TRANSFER_NOT_SUPPORTED"
    return "INCONCLUSIVE"


def analyze(scores, year_link):
    dates = date_losses(scores)
    if not scores:
        return {"verdict": "INSUFFICIENT_COVERAGE", "cells": 0, "dates": 0}

    areas = Counter(s[1] for s in scores)
    codas = Counter()
    for s in scores:
        codas[s[0]] += s[4]
    groups = defaultdict(list)
    for d in sorted(dates):
        groups[year_link[d.year]].append(gains(dates[d]))
    blocks = [groups[y] for y in sorted(groups)]
    rng = random.Random(68067)
    samples = [[], []]
    sums = [(len(g), sum(a for a, b in g), sum(b for a, b in g)) for g in blocks]
    for _ in range(10_000):
        n, x, y = map(sum, zip(*rng.choices(sums, k=len(sums))))
        samples[0].append(x / n)
        samples[1].append(y / n)
    intervals = [[quantile(sorted(s), p) for p in (0.025, 0.975)] for s in samples]
    worst_area = min(areas, key=lambda k: (-areas[k], k))
    biggest_date = min(codas, key=lambda k: (-codas[k], k))
    omissions = [date_losses([s for s in scores if s[i] != item])
                 for i, item in ((1, worst_area), (0, biggest_date))]
    omission_gains = [gains(mean_loss(list(d.values()))) if d else None for d in omissions]
    losses = mean_loss(list(dates.values()))
    result = {
        "cells": len(scores), "dates": len(dates), "areas": len(areas), "blocks": len(blocks),
        "codas": sum(codas.values()), "pairs": sum(s[4] * (s[4] - 1) // 2 for s in scores),
        "losses": losses, "gains": gains(losses), "intervals": intervals,
        "omissions": [worst_area, biggest_date.isoformat()], "omission_gains": omission_gains,
        "day_gain_ranges": [[min(a), max(a), sum(x > 0 for x in a)]
                            for a in zip(*(gains(dates[d]) for d in dates))],
    }
    result["verdict"] = verdict(result, len(dates) >= 20 and len(areas) >= 3 and len(blocks) >= 5)
    return result


def run(path, details=None):
    panels, cutoff, links, excluded = read(path)
    results = {"row_exclusions": excluded, "retained_rows": sum(c.total() for c in panels.values())}
    analyses = [("primary", 8, False), ("coarse_window_omitted", 8, True)]
    private = {}
    for label, floor, coarse in analyses:
        scores, skips = cases(panels, cutoff, floor, coarse)
        results[label] = analyze(scores, links) | {"cell_exclusions": skips}
        dates = date_losses(scores)
        private[label] = {
            "date_gains": {d.isoformat(): gains(loss) for d, loss in dates.items()},
            "cells": [(d.isoformat(), a, c, k, n, gains(loss)) for d, a, c, k, n, loss in scores],
        }
        if label == "primary" and results[label]["verdict"] == "INSUFFICIENT_COVERAGE":
            analyses.append(("five_call_fallback", 5, False))
    if details is not None:
        details.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", type=Path, help="private date and cell scores")
    args = parser.parse_args()
    print(json.dumps(run(args.csv, args.details), indent=2))
