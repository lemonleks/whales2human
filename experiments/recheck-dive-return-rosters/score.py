"""Audit membership evidence inside the published Dominica return visits."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30).toordinal()
TAIL = {
    "F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE",
    "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC",
}
MIXED = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")
CENSUS = re.compile(r"[0-9]+(?:\.0+)?")
LABELS = ("documented", "excluded", "one_way", "neither")


@dataclass(frozen=True)
class Photo:
    row: int
    day: date
    minute: float
    name: str
    cluster: str
    kind: str
    explicit: str
    fluke: bool
    census: int | None


@dataclass(frozen=True)
class Visit:
    photos: tuple
    tail: tuple | None
    groups: frozenset


@dataclass(frozen=True)
class Case:
    day: date
    names: tuple
    flukes: tuple
    returns: tuple
    mate: bool
    documented: bool

    @property
    def anchors(self):
        return tuple((f.row, ret.photos[0][0].row) for f, ret in zip(self.flukes, self.returns))


def count_adults(raw):
    raw = raw.strip()
    if not CENSUS.fullmatch(raw):
        return None
    return int(raw.split(".")[0]) or None


def read_book(path):
    with ZipFile(path) as archive:
        strings = [
            "".join(t.text or "" for t in entry.iter(NS + "t"))
            for entry in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ]
        with archive.open("xl/worksheets/sheet1.xml") as sheet:
            header = None
            for _, row in ET.iterparse(sheet, events=("end",)):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row:
                    column = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext(NS + "v")
                    if cell.get("t") == "s" and value is not None:
                        value = strings[int(value)]
                    elif value is None:
                        value = "".join(n.text or "" for n in cell.iter(NS + "t"))
                    if value:
                        values[column] = value
                if header is None:
                    header = values
                else:
                    fields = {header[col]: val for col, val in values.items() if col in header}
                    name = fields.get("IDN", "").strip()
                    kind = fields.get("Class", "")
                    part = fields.get("Part", "")
                    yield Photo(
                        int(row.attrib["r"]), date.fromordinal(EPOCH + int(fields["Date"])),
                        float(fields["TrueTime"]) * 1440,
                        name if name.isdigit() and name != "0" else "",
                        fields.get("Cluster", ""), (kind or "-")[0].upper(),
                        kind.strip().upper()[:1], part in TAIL or MIXED.search(part) is not None,
                        count_adults(fields.get("Adults", "")),
                    )
                row.clear()


def blocks(items, clock):
    result = []
    for item in items:
        if not result or clock(item) - clock(result[-1][-1]) > 15:
            result.append([])
        result[-1].append(item)
    return result


def cohort(photos):
    ages = defaultdict(Counter)
    raw_groups = defaultdict(list)
    for photo in photos:
        if photo.name:
            ages[photo.day.year, photo.name][photo.kind] += 1
        if photo.cluster:
            raw_groups[photo.day, photo.cluster].append(photo)

    groups, histories, sightings = {}, defaultdict(list), defaultdict(list)
    adults = {
        person for person, counts in ages.items()
        if 2 * max(counts["C"], counts["M"]) <= counts.total()
    }
    for (day, cluster), rows in raw_groups.items():
        ordered = sorted(rows, key=lambda p: p.minute)
        for number, group_rows in enumerate(blocks(ordered, lambda p: p.minute)):
            group = (cluster, number)
            groups[day, group] = group_rows
            for photo in group_rows:
                if photo.name:
                    sightings[day, photo.name].append((photo, group))
                if (day.year, photo.name) in adults:
                    histories[day, photo.name].append((photo, group))

    departures = defaultdict(list)
    for (day, name), history in histories.items():
        ordered = sorted(history, key=lambda p: (p[0].minute, p[1], p[0].fluke))
        visits = []
        for local in blocks(ordered, lambda p: p[0].minute):
            tail = next((p for p in reversed(local) if p[0].fluke), None)
            visits.append(Visit(tuple(local), tail, frozenset(group for _, group in local)))
        for first, next_visit in zip(visits, visits[1:]):
            if first.tail and 25 <= next_visit.photos[0][0].minute - first.tail[0].minute < 90:
                departures[day].append((name, first, next_visit))

    cases = []
    for day, events in departures.items():
        for (a, first_a, next_a), (b, first_b, next_b) in combinations(sorted(events, key=lambda p: p[0]), 2):
            if a == b or abs(first_a.tail[0].minute - first_b.tail[0].minute) > 5:
                continue
            mate = first_a.tail[1] == first_b.tail[1]
            if not mate and first_a.groups & first_b.groups:
                continue
            if abs(next_a.photos[0][0].minute - next_b.photos[0][0].minute) > 20:
                continue
            cases.append(Case(day, (a, b), (first_a.tail[0], first_b.tail[0]), (next_a, next_b),
                              mate, bool(next_a.groups & next_b.groups)))
    return cases, groups, sightings


def clean(day):
    return (
        day not in {date(2009, 3, 18), date(2010, 3, 5), date(2016, 4, 10)}
        and not date(2010, 2, 3) <= day <= date(2010, 2, 11)
        and not date(2015, 2, 1) <= day <= date(2015, 3, 31)
    )


def audit_direction(focal, candidate, groups, sightings, half_window):
    target = candidate.photos[0][0].name
    issues = {"candidate_class"} if any(p.explicit != "A" for p, _ in candidate.photos) else set()
    evidence = []
    for anchor, group in focal.photos:
        window = [p for p in groups[anchor.day, group]
                  if abs(p.minute - anchor.minute) <= half_window]
        counts = {p.census for p in window}
        adults = {p.name for p in window if p.explicit == "A" and p.name}
        calves = {p.name for p in window if p.explicit == "C"}
        failures = set()
        if anchor.explicit != "A":
            failures.add("anchor_class")
        if None in counts or len(counts) != 1:
            failures.add("census")
        elif len(adults) != next(iter(counts)):
            failures.add("census_size")
        if any(p.explicit != "C" and (p.explicit != "A" or not p.name) for p in window):
            failures.add("unresolved_row")
        if adults & calves or anchor.name not in adults:
            failures.add("class_conflict")
        if any(p.name == target for p in window):
            failures.add("candidate_here")
        if any(
            seen_group != group and abs(p.minute - anchor.minute) <= 160 / 60
            for name in adults for p, seen_group in sightings[anchor.day, name]
        ):
            failures.add("clock_conflict")
        issues.update(failures)
        evidence.append({
            "anchor": anchor.row, "window": [p.row for p in window],
            "roster": sorted(adults), "failures": sorted(failures),
        })
    if not evidence:
        issues.add("no_anchor")
    return sorted(issues), evidence


def outcome(case, groups, sightings, half_window):
    if case.documented:
        return "documented", []
    if half_window is None or not clean(case.day):
        reason = "census_disabled" if half_window is None else "fault_date"
        return "neither", [{"failures": [reason]}, {"failures": [reason]}]
    directions = [
        audit_direction(case.returns[i], case.returns[1 - i], groups, sightings, half_window)
        for i in (0, 1)
    ]
    label = {0: "neither", 1: "one_way", 2: "excluded"}[sum(not problems for problems, _ in directions)]
    return label, [{"failures": problems, "anchors": evidence} for problems, evidence in directions]


def daily(panel):
    counts = defaultdict(Counter)
    for case, label in panel:
        counts[case.mate, case.day][label] += 1
    return {key: {label: counts[key][label] / counts[key].total() for label in LABELS} for key in counts}


def endpoint(data, multiplicity=None):
    def arm(mate):
        rates = [(values, 1 if multiplicity is None else multiplicity[day])
                 for (is_mate, day), values in data.items() if is_mate == mate]
        seen = sum(weight for _, weight in rates)
        if seen == 0:
            return None
        positive = sum(vals["documented"] * n for vals, n in rates) / seen
        unknown = sum((vals["one_way"] + vals["neither"]) * n for vals, n in rates) / seen
        return positive, positive + unknown

    m, n = arm(True), arm(False)
    if m is None or n is None:
        return None, m, n
    return (m[0] - n[1], m[1] - n[0]), m, n


def pc(value):
    return round(100 * value, 6)


def summary(panel):
    data = daily(panel)
    contrast, mates, nonmates = endpoint(data)
    result = {}
    for arm, interval in ((True, mates), (False, nonmates)):
        cases = [(case, label) for case, label in panel if case.mate == arm]
        dates = [rates for (is_mate, _), rates in data.items() if is_mate == arm]
        result["mates" if arm else "nonmates"] = {
            "interval": list(map(pc, interval)) if interval else None,
            "categories": {
                label: {
                    "counts": len(slice_cases),
                    "dates": len({c.day for c in slice_cases}),
                    "dyads": len({c.names for c in slice_cases}),
                    "whales": len({name for c in slice_cases for name in c.names}),
                    "weight_percent": pc(mean(rates[label] for rates in dates)) if dates else None,
                }
                for label in LABELS
                for slice_cases in [[c for c, kind in cases if kind == label]]
            },
        }
    result["original_pp"] = pc(mates[0] - nonmates[0]) if contrast is not None else None
    result["bound_pp"] = list(map(pc, contrast)) if contrast is not None else None
    result["width_pp"] = pc(contrast[1] - contrast[0]) if contrast is not None else None
    return result


def bootstrap(panel):
    data = daily(panel)
    dates = sorted({day for _, day in data})
    draws = [[], []]
    missing = 0
    rng = random.Random(60)
    for _ in range(10_000):
        interval, _, _ = endpoint(data, Counter(rng.choices(dates, k=len(dates))))
        if interval is None:
            missing += 1
        else:
            for values, point in zip(draws, interval):
                values.append(point)

    def percentile(values, fraction):
        values.sort()
        index = (len(values) - 1) * fraction
        left = int(index)
        return values[left] + (index - left) * (values[min(left + 1, len(values) - 1)] - values[left])

    return {
        "endpoint_intervals_pp": [
            [pc(percentile(values, f)) for f in (0.025, 0.975)] for values in draws
        ],
        "empty_arm_draws": missing,
    }


def gate(cases):
    panel = [(c, "documented" if c.documented else "neither") for c in cases]
    stats = summary(panel)
    for is_mate, label, target in (
        (True, "mates", (152, 96, 83, 52.6)), (False, "nonmates", (59, 37, 23, 46.4)),
    ):
        arm = [c for c in cases if c.mate == is_mate]
        actual = (len(arm), len({c.day for c in arm}), sum(c.documented for c in arm),
                  round(stats[label]["interval"][0], 1))
        if actual != target:
            raise ValueError(f"Cannot reproduce parent {label}: {actual} != {target}")
    if len({c.day for c in cases}) != 111:
        raise ValueError("Cannot reproduce the 111 parent dates")


def relation(bound, benchmark):
    if bound is None:
        return "undefined"
    if bound[1] < benchmark:
        return "below"
    if bound[0] > benchmark:
        return "above"
    return "compatible"


def self_test():
    d = date(2012, 1, 1)
    a = Photo(1, d, 30, "1", "a", "A", "A", True, 1)
    b = Photo(2, d, 35, "2", "b", "A", "A", True, 1)
    x, y = ("a", 0), ("b", 0)
    va, vb = (Visit(((p, key),), None, frozenset({key})) for p, key in ((a, x), (b, y)))
    c = Case(d, ("1", "2"), (a, b), (va, vb), False, False)
    groups = {(d, x): [a, a], (d, y): [b]}
    sightings = {(d, "1"): [(a, x)], (d, "2"): [(b, y)]}
    assert count_adults("1.00") == 1 and count_adults("0") is None and count_adults("1+") is None
    assert outcome(c, groups, sightings, .5)[0] == "excluded"
    mate = Case(d, c.names, c.flukes, c.returns, True, True)
    agreement = summary([(mate, "documented"), (c, "excluded")])
    assert agreement["bound_pp"] == [100.0, 100.0]
    q = Photo(3, d, 30.2, "", "a", "A", "A", False, 1)
    groups[d, x].append(q)
    label, _ = outcome(c, groups, sightings, .5)
    assert label == "one_way"
    divergence = summary([(mate, "documented"), (c, label)])
    assert divergence["original_pp"] == 100.0 and divergence["bound_pp"] == [0.0, 100.0]
    assert outcome(c, groups, sightings, 0)[0] == "excluded"
    sightings[d, "1"].append((a, y))
    assert outcome(c, groups, sightings, 0)[0] == "one_way"
    groups[d, y].append(Photo(4, d, 35, "2", "b", "A", "A", True, 2))
    assert outcome(c, groups, sightings, .5)[0] == "neither"
    assert relation((-10, 25), 25) == "compatible"


def run(path, private):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Workbook SHA-256 mismatch")
    cases, groups, sightings = cohort(read_book(path))
    gate(cases)
    full = [(c, *outcome(c, groups, sightings, 0.5)) for c in cases]
    panel = [(c, label) for c, label, _ in full]
    dates = sorted({c.day for c in cases})
    dyads = Counter(c.names for c in cases)
    biggest = min(dyads, key=lambda names: (-dyads[names], names))
    arm_dates = Counter(arm for arm, day in {(c.mate, c.day) for c in cases})
    per_day = Counter((c.mate, c.day) for c in cases)

    if private:
        private.write_text(json.dumps([
            {
                "names": list(c.names), "date": c.day.isoformat(), "rows": c.anchors, "mate": c.mate,
                "documented": c.documented, "category": label, "directions": evidence,
                "weight": 1 / (arm_dates[c.mate] * per_day[c.mate, c.day]),
            }
            for c, label, evidence in full
        ], indent=2) + "\n", encoding="utf-8")

    exact = [(c, outcome(c, groups, sightings, 0)[0]) for c in cases]
    unsupported = [(c, outcome(c, groups, sightings, None)[0]) for c in cases]
    panels = {
        "full": panel, "screened": [(c, r) for c, r in panel if clean(c.day)],
        "exact": exact, "no_exclusion": unsupported,
        "delete_top_dyad": [(c, r) for c, r in panel if c.names != biggest],
        "DAL": [(c, r) for c, r in panel if 2005 <= c.day.year <= 2012],
        "AU": [(c, r) for c, r in panel if 2014 <= c.day.year <= 2016],
    }
    summaries = {name: summary(rows) for name, rows in panels.items()}
    for values in summaries.values():
        bound = values["bound_pp"]
        values["zero"] = relation(bound, 0)
        values["plus_25"] = relation(bound, 25)

    left_out = [
        endpoint(daily((c, label) for c, label in panel if c.day != held_out))[0]
        for held_out in dates
    ]
    valid = [bound for bound in left_out if bound is not None]
    print(f"Parent cohort: {len(cases)} cases on {len(dates)} dates; {len(dyads)} dyads")
    p = summaries["full"]
    print(f"Original recorded contrast: {p['original_pp']:+.6f} pp")
    print(f"Roster bound: {p['bound_pp'][0]:+.6f} to {p['bound_pp'][1]:+.6f} pp")
    print(json.dumps({
        "panels": summaries,
        "bootstrap": bootstrap(panel),
        "delete_date_pp": [[pc(min(vals)), pc(max(vals))] for vals in zip(*valid)],
        "delete_date_undefined": len(left_out) - len(valid),
        "top_dyad_cases": dyads[biggest],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path)
    parser.add_argument("--private", type=Path, help="write only to authorized private storage")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("Synthetic roster and benchmark checks passed.")
    if args.workbook:
        run(args.workbook, args.private)
    if not args.workbook and not args.self_test:
        parser.error("provide a workbook or --self-test")
