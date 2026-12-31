"""Score the frozen Dominica photo trio audit using sliding windows."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
import random
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30)
FIELDS = ("DateTime", "Organization", "Encounter", "Cluster", "IDN", "Class", "Adults", "Part")
LABELS = ("direct", "timing", "cross_covered", "cross_uncovered")


def sheet(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected workbook SHA-256")
    with ZipFile(path) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        props = book.find(NS + "workbookPr")
        if props is not None and props.get("date1904") in ("1", "true"):
            raise ValueError("Expected Excel 1900 date system")
        if book.find(NS + "sheets")[0].get("name") != "Pix":
            raise ValueError("Expected Pix as first sheet")
        strings = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in strings]
        with archive.open("xl/worksheets/sheet1.xml") as stream:
            columns = None
            for _, element in ET.iterparse(stream):
                if element.tag != NS + "row":
                    continue
                values = {}
                for cell in element.findall(NS + "c"):
                    column = re.match(r"[A-Z]+", cell.get("r")).group()
                    if columns is not None and column not in columns:
                        continue
                    value = cell.findtext(NS + "v", "")
                    if cell.get("t") == "s":
                        value = shared[int(value)]
                    elif cell.get("t") == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(NS + "t"))
                    values[column] = value.strip()
                if columns is None:
                    columns = {k: v for k, v in values.items() if v in FIELDS}
                    if set(columns.values()) != set(FIELDS):
                        raise ValueError("Missing workbook columns")
                else:
                    yield {field: values.get(col, "") for col, field in columns.items()}
                element.clear()


def decimal_integer(text):
    if re.fullmatch(r"[0-9]+(?:\.0+)?", text):
        return int(text.split(".")[0])
    return 0


def bad_clock(day):
    return (
        day in (date(2009, 3, 18), date(2016, 4, 10))
        or date(2010, 2, 3) <= day <= date(2010, 2, 11)
        or day.year == 2015 and day.month in (2, 3)
    )


def build_episodes(raw):
    counts = Counter()
    years = defaultdict(Counter)
    clusters = defaultdict(list)
    excluded = set()
    for row in raw:
        counts["input_rows"] += 1
        try:
            serial = float(row["DateTime"])
        except ValueError:
            continue
        if not isfinite(serial):
            continue
        days, second = divmod(round(serial * 86400), 86400)
        day = EPOCH + timedelta(days=days)
        org = row["Organization"].upper()
        if not 2005 <= day.year <= 2016 or org not in ("DAL", "AU"):
            continue
        if bad_clock(day):
            excluded.add(day)
            continue
        name = decimal_integer(row["IDN"])
        if name == 9999 or row["Part"].upper() in ("", "NOPIC", "BLANK"):
            name = 0
        if name:
            years[day.year, name][row["Class"].upper()[:1]] += 1
            counts["usable_id_rows"] += 1
        encounter = decimal_integer(row["Encounter"])
        cluster = row["Cluster"]
        if encounter and cluster:
            affected = day == date(2010, 3, 5) and 201026028 <= decimal_integer(cluster) <= 201026036
            recycled = affected and second >= 10 * 3600 + 22 * 60
            adults = re.match(r"[0-9]+", row["Adults"])
            has_three = adults is not None and int(adults.group()) >= 3
            clusters[(day, org, encounter), cluster, recycled].append((second, name, has_three))
    counts["excluded_clock_dates"] = len(excluded)
    adult_ids = {
        key for key, parts in years.items() if 2 * max(parts["C"], parts["M"]) <= parts.total()
    }
    counts["eligible_adult_rows"] = sum(years[key].total() for key in adult_ids)
    encounters = defaultdict(list)
    for (key, cluster, recycled), records in sorted(clusters.items()):
        prev = -901
        for second, name, has_three in sorted(records):
            if second - prev > 900:
                episode = set()
                encounters[key].append(((cluster, recycled, second), episode))
            if name and (key[0].year, name) in adult_ids:
                episode.add((second, name))
            if has_three:
                episode.add((second, 0))
            prev = second
    counts["encounters"] = len(encounters)
    counts["episodes"] = sum(map(len, encounters.values()))
    return encounters, counts


def collect(encounters, span):
    cases = []
    totals = Counter()
    for key, episodes in sorted(encounters.items()):
        pairs = defaultdict(set)
        covered = set()
        directly = set()
        full_rosters = []
        for episode_id, rows in episodes:
            full_rosters.append({name for _, name in rows if name})
            ordered = sorted(rows)
            left = 0
            present = Counter()
            for right, (second, name) in enumerate(ordered):
                present[name] += 1
                while second - ordered[left][0] > span:
                    older = ordered[left][1]
                    present[older] -= 1
                    if not present[older]:
                        del present[older]
                    left += 1
                names = sorted(present.keys() - {0})
                for pair in combinations(names, 2):
                    pairs[pair].add(episode_id)
                    if 0 in present:
                        covered.add(pair)
                directly.update(combinations(names, 3))
        totals["encounters_with_pair"] += bool(pairs)
        neighbors = defaultdict(set)
        for a, b in pairs:
            neighbors[a].add(b)
        scored = 0
        for a, later in sorted(neighbors.items()):
            for b in sorted(later):
                for c in sorted(later & neighbors.get(b, set())):
                    trio = (a, b, c)
                    edges = tuple(combinations(trio, 2))
                    n_covered = sum(edge in covered for edge in edges)
                    if trio in directly:
                        label = LABELS[0]
                    elif any(roster.issuperset(trio) for roster in full_rosters):
                        label = LABELS[1]
                    else:
                        label = LABELS[2] if n_covered else LABELS[3]
                    evidence = tuple(sorted(pairs[edge]) for edge in edges)
                    cases.append((key, trio, label, n_covered, evidence))
                    scored += 1
        totals["encounters_with_clique"] += bool(scored)
    return cases, totals


def by_day(cases):
    days = defaultdict(Counter)
    for (day, _, _), _, label, _, _ in cases:
        days[day][label] += 1
    return days


def share(counts, label):
    return Fraction(counts[label], counts.total())


def weighted(days, label):
    return sum((share(counts, label) for counts in days.values()), Fraction()) / len(days) if days else Fraction()


def interval(days, consecutive):
    blocks = []
    previous = None
    for day in sorted(days):
        if not consecutive or previous is None or (day - previous).days > 1:
            blocks.append([])
        blocks[-1].append(float(share(days[day], LABELS[2])))
        previous = day
    if not blocks:
        return 0.0, 0.0
    weights = [(sum(block), len(block)) for block in blocks]
    rng = random.Random(3095)
    replicas = []
    for _ in range(4000):
        sampled = [weights[rng.randrange(len(weights))] for _ in weights]
        replicas.append(sum(s for s, _ in sampled) / sum(n for _, n in sampled))
    replicas.sort()
    return replicas[99], replicas[3899]


def write_cases(path, cases):
    dates = by_day(cases)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("date", "organization", "encounter", "sorted_ids", "label", "count_covered_edges",
                         "episode_keys_for_AB_AC_BC", "equal_date_weight"))
        for key, trio, label, covered, evidence in cases:
            weight = Fraction(1, len(dates) * dates[key[0]].total())
            writer.writerow((*key, trio, label, covered, evidence, weight))


def report(cases, coverage):
    days = by_day(cases)
    years = sorted({day.year for day in days})
    count = Counter((label, min(covered, 2) if covered < 3 else 3)
                    for _, _, label, covered, _ in cases)
    print("coverage:", " ".join(f"{key}={value}" for key, value in sorted(coverage.items())))
    print(f"primary: cliques={len(cases)} dates={len(days)} years={len(years)}")
    for label in LABELS:
        strata = [count[label, 0], count[label, 1] + count[label, 2], count[label, 3]]
        print(f"{label}: n={sum(strata)} weight={float(weighted(days, label)):.6f} strata={strata}")
    active = by_day([case for case in cases if case[3]])
    print(f"covered-only: cliques={sum(v.total() for v in active.values())} dates={len(active)} "
          f"cross={float(weighted(active, LABELS[2])):.6f}")
    iid = interval(days, False)
    runs = interval(days, True)
    print(f"date interval={iid[0]:.6f}..{iid[1]:.6f} consecutive interval={runs[0]:.6f}..{runs[1]:.6f}")
    reduced = [weighted({d: c for d, c in days.items() if d.year != y}, LABELS[2]) for y in years]
    if cases:
        encounters = Counter(case[0] for case in cases)
        worst = min(encounters, key=lambda key: (-encounters[key], key))
        dropped = weighted(by_day([case for case in cases if case[0] != worst]), LABELS[2])
        print(f"deletions: leave-year={float(min(reduced)):.6f}..{float(max(reduced)):.6f} "
              f"drop-largest={float(dropped):.6f} removed={encounters[worst]}")
        reduced.append(dropped)
    decision = "UNRESOLVED"
    if len(days) >= 12 and len(years) >= 4:
        if min(iid[0], runs[0], *reduced) >= 0.10:
            decision = "SUPPORTED"
        elif max(iid[1], runs[1]) < 0.10:
            decision = "BELOW_PLANNED_DISCREPANCY"
    print(f"verdict={decision}")


def fixture():
    key = date(2011, 1, 1), "DAL", 1
    parts = [{(0, 1), (5, 2), (3, 0)}, {(10, 1), (15, 3)}, {(20, 2), (25, 3)}]
    direct = [{(0, 1), (5, 2), (15, 3)}]
    timing = [{(0, 1), (600, 2), (1600, 3), (2200, 1)}]
    no_count = [parts[0] - {(3, 0)}, *parts[1:]]
    for expected, episodes in zip((LABELS[2], LABELS[0], LABELS[1], LABELS[3]),
                                  (parts, direct, timing, no_count)):
        actual, _ = collect({key: list(enumerate(episodes))}, 1200)
        assert [case[2] for case in actual] == [expected]
    print("fixtures: 4/4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    fixture()
    encounters, counts = build_episodes(sheet(args.workbook))
    cases, totals = collect(encounters, 1200)
    report(cases, counts | totals)
    tight, _ = collect(encounters, 1040)
    dates = by_day(tight)
    totals = Counter(case[2] for case in tight)
    print(f"1040 s: cliques={len(tight)} dates={len(dates)} "
          f"labels={[totals[name] for name in LABELS]} cross_covered={float(weighted(dates, LABELS[2])):.6f}")
    if args.private_cases:
        write_cases(args.private_cases, cases)


if __name__ == "__main__":
    main()
