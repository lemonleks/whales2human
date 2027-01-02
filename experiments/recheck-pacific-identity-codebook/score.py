"""Frozen catalogue label recovery benchmark for T-1334 / #5346."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
from random import Random
import re
from statistics import mean, median

SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
LENGTHS = tuple(range(3, 11))
MISSING = {"", "na", "#n/a", "nan"}
POOL = ("marker", "")
UNSEEN = ("unseen", "")


@dataclass(frozen=True)
class Mark:
    row: int
    length: int
    name: str
    gaps: tuple[str, ...] = ()


@dataclass(frozen=True)
class Panel:
    day: str
    group: str
    area: str
    clan: str
    raw_count: int
    season: float
    position: tuple[int, int] | None
    prefix: str
    marks: tuple[Mark, ...]

    @property
    def year(self):
        return int(self.day[:4])

    @property
    def campaign(self):
        return self.area, self.year

    @property
    def key(self):
        return self.day, self.group


def present(value):
    return value.casefold() not in MISSING


def valid_day(row):
    try:
        day = date.fromisoformat(row["date"])
        if day.isoformat() == row["date"] and day.year == int(row["year"]):
            return day
    except ValueError:
        pass
    return None


def position(rows):
    points = {}
    for _, row in rows:
        try:
            lat, lon = float(row["latitude"]), float(row["longitude"])
        except ValueError:
            continue
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            points[lat, lon] = None
    if not points:
        return None
    base = next(iter(points))[1]
    lat = median(x for x, _ in points)
    lon = median(base + (y - base + 180) % 360 - 180 for _, y in points)
    return round(lat), round((lon + 180) % 360 - 180)


def read_source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected S02 archive SHA-256")
    raw = defaultdict(list)
    group_years = defaultdict(set)
    area_groups = defaultdict(set)
    exclusions = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for index, fields in enumerate(csv.DictReader(stream), 1):
            row = {key: value.strip() for key, value in fields.items()}
            day = valid_day(row)
            if day is None or not present(row["grpvar"]):
                exclusions.append({"row": index, "reason": "date or group"})
                continue
            key = day.isoformat(), row["grpvar"]
            group_years[key[1]].add(day.year)
            area_groups[row["loc"]].add(key[1])
            raw[key].append((index, row))
    components = {}
    adjacency = defaultdict(set)
    for group in group_years.values():
        for y in group:
            adjacency[y].update(group)
    for y in sorted(adjacency):
        if y in components:
            continue
        pending = [y]
        component = set()
        while pending:
            member = pending.pop()
            if member not in component:
                component.add(member)
                pending.extend(adjacency[member] - component)
        for member in component:
            components[member] = frozenset(component)

    panels = []
    for key, rows in sorted(raw.items()):
        labels = {(row["loc"], row["clan_name"]) for _, row in rows}
        numbers = [row["coda_number"] for _, row in rows]
        panel_reasons = []
        if len(labels) != 1:
            panel_reasons.append("mixed labels")
        else:
            area, clan = next(iter(labels))
            if not present(area) or clan not in CLANS:
                panel_reasons.append("unknown labels")
        if not all(map(present, numbers)) or len(set(numbers)) != len(numbers):
            panel_reasons.append("missing or duplicate coda key")
        marks = []
        for index, row in rows:
            try:
                length = int(row["nclicks"])
            except ValueError:
                length = 0
            if length not in LENGTHS or not present(row["coda_type"]):
                exclusions.append({"row": index, "key": key, "reason": "untyped or length"})
                continue
            gaps = tuple(row[f"ICI{j}"] for j in range(1, length))
            marks.append(Mark(index, length, row["coda_type"], gaps))
        if len(marks) < 10:
            panel_reasons.append("fewer than ten typed marks")
        if panel_reasons:
            exclusions.append({"key": key, "rows": [i for i, _ in rows], "reason": panel_reasons})
            continue
        day = date.fromisoformat(key[0])
        frac = (day - date(day.year, 1, 1)).days / date(day.year, 12, 31).timetuple().tm_yday
        prefix_counts = Counter(re.match(r"[A-Za-z]*", n)[0].upper() for n in numbers)
        prefix = min(prefix_counts, key=lambda s: (-prefix_counts[s], s))
        panels.append(Panel(*key, area, clan, len(rows), frac, position(rows), prefix, tuple(marks)))

    # A raw panel on a donor date can have a different group from the scored panel.
    raw_days = defaultdict(set)
    for day, group in raw:
        raw_days[group].add(day)
    protected_dates = {
        area: set().union(*(raw_days[g] for g in groups))
        for area, groups in area_groups.items()
    }
    return panels, components, protected_dates, exclusions


def weight_panels(panels):
    bins = defaultdict(lambda: defaultdict(list))
    for panel in panels:
        bins[panel.clan, panel.campaign][panel.day].append(panel)
    entries = []
    for days in bins.values():
        for panels_on_day in days.values():
            weight = 1 / (len(days) * len(panels_on_day))
            entries.extend((panel, weight) for panel in panels_on_day)
    return entries


def codebook(weighted):
    masses = defaultdict(Counter)
    days = defaultdict(set)
    campaigns = defaultdict(set)
    for panel, weight in weighted:
        for mark in panel.marks:
            key = mark.length, mark.name
            masses[key][panel.clan] += Fraction(1, round(1 / weight) * len(panel.marks))
            days[key, panel.clan].add(panel.day)
            campaigns[key, panel.clan].add(panel.campaign)
    markers = {}
    for key, values in masses.items():
        owner, mass = values.most_common(1)[0]
        if (5 * mass >= 4 * sum(values.values())
                and len(days[key, owner]) >= 5 and len(campaigns[key, owner]) >= 2):
            markers[key] = owner
    vocab = {length: set() for length in LENGTHS}
    for length, name in masses:
        vocab[length].add(name)
    return markers, vocab


def categories(length, name, markers, vocab):
    if (length, name) in markers:
        return POOL, name
    if name in vocab[length]:
        return ("type", name), None
    return UNSEEN, None


def train(weighted, markers, vocab, candidates):
    marker_names = {length: set() for length in LENGTHS}
    for length, name in markers:
        marker_names[length].add(name)
    sizes = {
        length: len(vocab[length] - marker_names[length]) + 1 + bool(marker_names[length])
        for length in LENGTHS
    }
    distributions = {}
    for clan in candidates:
        entries = [(p, w) for p, w in weighted if p.clan == clan]
        length_mass = Counter()
        masked_mass = Counter()
        marker_mass = Counter()
        for panel, weight in entries:
            vote = weight / len(panel.marks)
            for mark in panel.marks:
                length, name = mark.length, mark.name
                masked, identity = categories(length, name, markers, vocab)
                length_mass[length] += vote
                masked_mass[length, masked] += vote
                if identity is not None:
                    marker_mass[length, identity] += vote
        distributions[clan] = (
            entries, length_mass, masked_mass, marker_mass, math.fsum(length_mass.values())
        )
    return marker_names, sizes, distributions


def context(target, donor):
    if target.position is None or donor.position is None:
        separation = 1
    else:
        a, b = map(math.radians, target.position)
        c, d = map(math.radians, donor.position)
        chord = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
        separation = (2 * 6371 * math.asin(math.sqrt(min(1, max(0, chord))))) / 3500
    season = abs(target.season - donor.season)
    power = (
        abs(target.year - donor.year) / 8
        + min(season, 1 - season) / .25
        + abs(math.log(target.raw_count) - math.log(donor.raw_count)) / 1.5
        + separation
    )
    return math.exp(-power) * (1 if target.prefix == donor.prefix else .5)


def probabilities(logs):
    highest = max(logs.values())
    numerators = {key: math.exp(value - highest) for key, value in logs.items()}
    total = math.fsum(numerators.values())
    return {key: v / total for key, v in numerators.items()}


def predict(panel, markers, vocab, fitted):
    marker_names, sizes, distributions = fitted
    logs = {}
    revealed = {}
    per_identity = defaultdict(list)
    used_markers = []
    marks = [(m, *categories(m.length, m.name, markers, vocab)) for m in panel.marks]
    for mark, _, identity in marks:
        if identity is not None:
            used_markers.append([mark.row, mark.length, identity, markers[mark.length, identity]])
    for clan, (entries, length_mass, masked_mass, marker_mass, total) in distributions.items():
        value = .05 + math.fsum(w * context(panel, p) for p, w in entries) / math.fsum(w for _, w in entries)
        types = []
        identities = []
        for mark, masked, identity in marks:
            length = mark.length
            length_prob = (length_mass[length] + 1 / len(LENGTHS)) / (total + 1)
            masked_prob = (masked_mass[length, masked] + 1 / sizes[length]) / (length_mass[length] + 1)
            types.append(math.log(length_prob) + math.log(masked_prob))
            if identity is not None:
                marker_prob = (marker_mass[length, identity] + 1 / len(marker_names[length])) / (
                    masked_mass[length, POOL] + 1
                )
                identities.append(math.log(marker_prob))
                per_identity[length, identity].append(marker_prob)
        logs[clan] = math.log(value) + mean(types)
        revealed[clan] = logs[clan] + math.fsum(identities) / len(marks)
    return (probabilities(logs), probabilities(revealed), used_markers,
            any(min(v) != max(v) for v in per_identity.values()))


def fold_scores(panels, components, protected_dates):
    targets = defaultdict(list)
    for panel in panels:
        targets[panel.campaign].append(panel)
    cases = []
    unavailable = []
    folds = []
    for campaign, test in sorted(targets.items()):
        area, year = campaign
        donors = [
            p for p in panels
            if p.area != area and p.year not in components[year] and p.day not in protected_dates[area]
        ]
        donor_support = defaultdict(set)
        target_support = defaultdict(set)
        for panel in donors:
            donor_support[panel.clan].add(panel.campaign)
        for panel in test:
            target_support[panel.clan].add(panel.day)
        candidates = sorted(c for c, days in target_support.items() if len(days) >= 2 and len(donor_support[c]) >= 2)
        for panel in test:
            if len(candidates) < 2 or panel.clan not in candidates:
                unavailable.append({"key": panel.key, "clan": panel.clan, "campaign": campaign, "candidates": candidates})
        if len(candidates) < 2:
            continue
        weighted = weight_panels(donors)
        markers, vocab = codebook(weighted)
        fitted = train(weighted, markers, vocab, candidates)
        folds.append({
            "campaign": campaign, "candidates": candidates,
            "donors": [[p.key, p.campaign, p.clan, w] for p, w in weighted],
            "markers": [[length, name, owner] for (length, name), owner in sorted(markers.items())],
        })
        for panel in test:
            if panel.clan not in candidates:
                continue
            baseline, reveal, marks, differentiating = predict(panel, markers, vocab, fitted)
            cases.append({
                "key": panel.key, "campaign": campaign, "clan": panel.clan,
                "baseline": baseline, "revealed": reveal, "los_b": -math.log(baseline[panel.clan]),
                "los_r": -math.log(reveal[panel.clan]), "typed_rows": [m.row for m in panel.marks],
                "marker_rows": marks, "differentiating": differentiating,
            })
    return cases, folds, unavailable


def campaign_means(cases):
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in cases:
        groups[row["campaign"]][row["clan"]][row["key"][0]].append(row)
    result = {}
    for campaign, clan_groups in groups.items():
        result[campaign] = tuple(
            mean(mean(mean(r[item] for r in group) for group in dated.values()) for dated in clan_groups.values())
            for item in ("los_b", "los_r")
        )
        for dated in clan_groups.values():
            for group in dated.values():
                for row in group:
                    row["weight"] = 1 / (len(groups) * len(clan_groups) * len(dated) * len(group))
    return result


def averages(values):
    values = list(values)
    if not values:
        return None
    b, r = map(mean, zip(*values))
    return b, r, b - r


def bootstrap(campaigns, components):
    grouped = defaultdict(list)
    for (_, year), pair in sorted(campaigns.items()):
        grouped[min(components[year])].append(pair)
    groups = [grouped[k] for k in sorted(grouped)]
    if not groups:
        return None
    rng = Random(1334)
    draws = [averages(p for _ in groups for p in rng.choice(groups)) for _ in range(10_000)]
    return [(sorted(series)[249], sorted(series)[9749]) for series in zip(*draws)]


def summarize(cases, components):
    campaigns = campaign_means(cases)
    overall = averages(campaigns.values())
    intervals = bootstrap(campaigns, components)
    dates = Counter(r["key"][0] for r in cases)
    areas = sorted({area for area, _ in campaigns})
    years = sorted({min(components[y]) for _, y in campaigns})
    informative = defaultdict(set)
    for r in cases:
        if r["differentiating"]:
            informative[r["campaign"]].add(r["key"][0])
    informative_campaigns = [k for k, day_keys in informative.items() if len(day_keys) >= 2]
    omit_area = {
        area: averages(v for (a, _), v in campaigns.items() if a != area) for area in areas
    }
    omit_year = {
        year: averages(v for (_, y), v in campaigns.items() if min(components[y]) != year) for year in years
    }
    dominant = min(dates, key=lambda d: (-dates[d], d)) if dates else None
    omit_date = averages(campaign_means([dict(r) for r in cases if r["key"][0] != dominant]).values())
    sufficient = (len(campaigns) >= 6 and len(areas) >= 4 and len(dates) >= 40
                  and len(informative_campaigns) >= 4 and len({a for a, _ in informative_campaigns}) >= 3)
    if not sufficient:
        verdict = "UNDER_SUPPORTED"
    elif overall[2] <= 0:
        verdict = "FORECAST_MISSED"
    elif overall[2] >= .02 and intervals[2][0] > 0 and all(
        v is not None and v[2] > 0 for v in [*omit_area.values(), *omit_year.values()]
    ):
        verdict = "HELD_ARCHIVE_ADVANTAGE"
    else:
        verdict = "UNRESOLVED"
    return {
        "panels": len(cases), "dates": len(dates), "campaigns": len(campaigns), "areas": len(areas),
        "informative_dates": len({r["key"][0] for r in cases if r["differentiating"]}),
        "informative_campaigns": len(informative_campaigns), "informative_areas": len({a for a, _ in informative_campaigns}),
        "scores": overall, "intervals": intervals, "omit_area": omit_area, "omit_year": omit_year,
        "dominant_date": dominant, "omit_date": omit_date, "verdict": verdict,
        "per_campaign": [[a, y, *v] for (a, y), v in sorted(campaigns.items())],
        **{
            model: {
                "misses": sum(r[model][r["clan"]] < max(r[model].values()) for r in cases),
                "top_ties": sum(len([p for p in r[model].values() if p == max(r[model].values())]) > 1 for r in cases),
            }
            for model in ("baseline", "revealed")
        },
    }


def deduplicate(panels):
    kept = []
    excluded = []
    malformed = []
    for panel in panels:
        marks = []
        seen = set()
        for mark in panel.marks:
            try:
                gaps = tuple(Decimal(g) for g in mark.gaps)
                valid = all(g.is_finite() and g > 0 for g in gaps)
            except InvalidOperation:
                valid = False
            if valid:
                key = mark.length, gaps
                if key in seen:
                    excluded.append(mark.row)
                    continue
                seen.add(key)
            else:
                malformed.append(mark.row)
            marks.append(mark)
        if len(marks) >= 10:
            kept.append(replace(panel, marks=tuple(marks)))
    return kept, excluded, malformed


def synthetic():
    def panel(i, clan, names, area, year):
        return Panel(f"{year}-02-{i:02d}", f"{clan}{i}", area, clan, 10, .09, (0, 0), "",
                     tuple(Mark(j, 5, name) for j, name in enumerate(names)))

    donors = [panel(i, c, [name] * 10, a, 2000) for c, name in [("FP", "X"), ("SH", "Y")]
              for i in range(1, 7) for a in [("A" if i <= 3 else "B")]]
    weighted = weight_panels(donors)
    markers, vocab = codebook(weighted)
    models = train(weighted, markers, vocab, ["FP", "SH"])
    b, r, marks, different = predict(panel(10, "FP", ["X"] * 10, "C", 2001), markers, vocab, models)
    assert b["FP"] == .5 and r["FP"] > .5 and marks and different
    b, r, marks, different = predict(panel(10, "FP", ["unknown"] * 10, "C", 2001), markers, vocab, models)
    assert b == r and not marks and not different
    print("PLANTED controls passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    if args.synthetic:
        synthetic()
        return
    if args.source is None:
        parser.error("source is required without --synthetic")
    panels, components, protected, exclusions = read_source(args.source)
    audit = {"screen_exclusions": exclusions, "variants": {}}
    duplicate_panels, duplicates, malformed = deduplicate(panels)
    audit["duplicate_exclusions"] = duplicates
    audit["duplicates_malformed_retained"] = malformed
    audit["duplicate_lost_panels"] = sorted({p.key for p in panels} - {p.key for p in duplicate_panels})
    variants = [
        ("PRIMARY", panels),
        ("COARSE_OMITTED", [p for p in panels if not "1992-06-01" <= p.day <= "1993-04-30"]),
        ("EXACT_VECTOR_THINNED", duplicate_panels),
    ]
    for name, sample in variants:
        cases, folds, unavailable = fold_scores(sample, components, protected)
        summary = summarize(cases, components)
        audit["variants"][name] = {"summary": summary, "cases": cases, "folds": folds, "unavailable": unavailable}
        print(f"{name} panels={summary['panels']} dates={summary['dates']} campaigns={summary['campaigns']}"
              f" areas={summary['areas']} informative_campaigns={summary['informative_campaigns']}")
        if summary["scores"] is not None:
            b, r, gain = summary["scores"]
            lo, hi = summary["intervals"][2]
            print(f"{name} baseline={b:.6f} revealed={r:.6f} gain={gain:+.6f}"
                  f" interval=[{lo:+.6f},{hi:+.6f}] verdict={summary['verdict']}")
    if args.audit:
        args.audit.write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
