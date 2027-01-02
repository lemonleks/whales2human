"""Independently reconstruct S02 contrast pairs and verify numerical output."""
import argparse
from collections import defaultdict
import csv
from datetime import date
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
import random


def average(values):
    values = tuple(values)
    return math.fsum(values) / len(values)


def vector_average(vectors):
    return tuple(map(average, zip(*vectors, strict=True)))


def load(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise SystemExit("Unexpected data release")
    with path.open(encoding="utf-8-sig", newline="") as file:
        fields = csv.DictReader(file)
        read = []
        for row in fields:
            d, year = row["date"].strip(), row["year"].strip()
            try:
                when = date.fromisoformat(d)
            except ValueError:
                continue
            if d != str(when) or year != d[:4]:
                continue
            area, clan = row["loc"].strip(), row["clan_name"].strip()
            if area in {"", "#N/A"} or clan not in {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}:
                continue
            g, number = row["grpvar"].strip(), row["coda_number"].strip()
            row = {key: value.strip() for key, value in row.items()}
            read.append((when, area, clan, g, number, row))
    days, rep = defaultdict(set), defaultdict(set)
    for d, area, clan, g, _, _ in read:
        days[d].add((area, clan))
        rep[g].add((d.year, area, clan))
    keys = defaultdict(set)
    groups = defaultdict(set)
    for d, area, clan, g, number, row in read:
        if g in {"", "#N/A"} or number in {"", "#N/A"} or len(days[d]) != 1 or len(rep[g]) != 1:
            continue
        n_text = row["nclicks"]
        try:
            n = int(n_text)
        except ValueError:
            n = 0
        gaps = tuple(row["ICI" + str(i)] for i in range(1, n)) if 4 <= n <= 10 else ()
        keys[d, g, number].add((n_text, row["coda_type"], gaps))
    values = defaultdict(list)
    for (d, g, number), observations in sorted(keys.items()):
        if len(observations) != 1:
            continue
        n, kind, gaps = next(iter(observations))
        groups[d].add(g)
        if not gaps or kind in {"", "#N/A"}:
            continue
        try:
            intervals = tuple(map(float, gaps))
        except ValueError:
            continue
        if all(interval > 0 and math.isfinite(interval) for interval in intervals):
            values[d].append((int(n), kind, intervals))
    locations = {d: next(iter(days[d])) for d in values}
    return values, groups, locations


def profiles(calls, collapse):
    daily = defaultdict(dict)
    for day, rows in calls.items():
        by_kind = defaultdict(list)
        seen = set()
        for n, kind, intervals in rows:
            if collapse and intervals in seen:
                continue
            seen.add(intervals)
            total = math.fsum(intervals)
            by_kind[n, kind].append(tuple(x / total for x in intervals))
        for (na, a), (nb, b) in itertools.combinations(sorted(by_kind), 2):
            first, second = by_kind[na, a], by_kind[nb, b]
            if na == nb and min(len(first), len(second)) >= 2:
                daily[day][((na, a), (nb, b))] = tuple(
                    average(v) - average(w) for v, w in zip(zip(*first), zip(*second), strict=True)
                )
    return daily


def eligible(daily, groups, locations):
    candidates = []
    indexed = defaultdict(list)
    for d, type_pairs in daily.items():
        area, clan = locations[d]
        for kinds, profile in type_pairs.items():
            indexed[area, clan, kinds].append((d, profile))
    for a, b in itertools.combinations(sorted(daily), 2):
        area, first = locations[a]
        other_area, second = locations[b]
        if area != other_area or a.year != b.year or first == second or groups[a] & groups[b]:
            continue
        cases = {}
        for kinds in daily[a].keys() & daily[b].keys():
            donor = tuple(sorted((day, profile) for day, profile in indexed[area, c, kinds]
                                 if day.year != a.year and groups[day].isdisjoint(groups[a] | groups[b]))
                          for c in (first, second))
            if min(map(len, donor)) >= 2:
                cases[kinds] = donor
        if cases:
            candidates.append(((b - a).days, a, b, area, first, second, cases))
    return sorted(candidates, key=lambda row: row[:6])


def squared_distance(actual, forecast):
    return average(pow(x - y, 2) for x, y in zip(actual, forecast, strict=True))


def measure(layer, daily):
    rows, detail, blocks = [], [], defaultdict(list)
    for _, a, b, area, _, _, cases in layer:
        selected = []
        for kinds, donors in sorted(cases.items()):
            left, right = (vector_average(profile for _, profile in population) for population in donors)
            middle = tuple((x + y) / 2 for x, y in zip(left, right, strict=True))
            losses_a = tuple(squared_distance(daily[a][kinds], est) for est in (left, middle, right))
            losses_b = tuple(squared_distance(daily[b][kinds], est) for est in (right, middle, left))
            selected.append(vector_average((losses_a, losses_b)))
            detail.append(((str(a), str(b)), kinds, tuple(tuple(str(d) for d, _ in pop) for pop in donors),
                           (losses_a, losses_b)))
        loss_vector = vector_average(selected)
        rows.append(loss_vector)
        blocks[a.year, area].append(loss_vector)
    if not rows:
        return None, None, None, None, detail
    annual = defaultdict(list)
    for (year, area), vectors in sorted(blocks.items()):
        annual[year].append(vector_average(vectors))
    annual = [vector_average(vectors) for vectors in annual.values()]
    losses = vector_average(annual)
    rng = random.Random(48261226)
    draws = sorted(average(val[1] - val[0] for val in rng.choices(annual, k=len(annual))) for _ in range(10000))
    lower = draws[249] * 0.025 + draws[250] * 0.975
    upper = draws[9749] * 0.975 + draws[9750] * 0.025
    return losses, losses[1] - losses[0], (lower, upper), len(annual), detail


def assert_close(reference, result, label):
    if not math.isclose(reference, result, abs_tol=2e-15, rel_tol=1e-12):
        raise AssertionError(f"{label}: {reference!r} != {result!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    check = json.loads(args.summary.read_text(encoding="utf-8-sig")) if args.summary else None
    cases_check = json.loads(args.cases.read_text(encoding="utf-8-sig")) if args.cases else None
    calls, groups, locations = load(args.csv)
    print(f"Retained {sum(map(len, calls.values()))} calls on {len(calls)} dates.")
    if check is not None:
        assert check["retained"] == {"calls": sum(map(len, calls.values())), "dates": len(calls)}
    for name, collapse in (("main", False), ("deduplicated", True)):
        daily = profiles(calls, collapse)
        candidates = eligible(daily, groups, locations)
        taken = set()
        for label in ("near", "farther"):
            layer = []
            candidate_count = 0
            for row in candidates:
                gap, a, b = row[:3]
                if (gap <= 7) != (label == "near"):
                    continue
                candidate_count += 1
                if not {a, b} & taken:
                    layer.append(row)
                    taken.update((a, b))
            losses, gain, interval, years, detail = measure(layer, daily)
            print(f"{name} {label}: {len(layer)}/{candidate_count} pairs, {len(detail)} type cases, "
                  f"{years or 0} years, losses={losses}, gain={gain}, interval={interval}")
            if check is not None:
                cell = check[name][label]
                assert (len(layer), candidate_count, len(detail), years or 0) == (
                    cell["pairs"], cell["candidates"], cell["type_cases"], cell["years"])
                if losses is not None:
                    for expected, actual in zip([*cell["losses"], cell["gain"], *cell["interval"]],
                                                [*losses, gain, *interval], strict=True):
                        assert_close(expected, actual, f"{name} {label} summary")
            if cases_check is not None:
                data = cases_check["layers"][name][label]
                expected = [
                    (tuple(row["key"][1:3]), tuple(map(tuple, case["type_pair"])),
                     tuple(map(tuple, case["donors"])), case["sides"])
                    for row in data for case in row["types"]
                ]
                for got, want in zip(detail, expected, strict=True):
                    assert got[:3] == want[:3], (got[:3], want[:3])
                    for got_side, want_side in zip(got[3], want[3], strict=True):
                        for actual, reference in zip(got_side, want_side, strict=True):
                            assert_close(reference, actual, f"{name} {label} case")
    if check is not None or cases_check is not None:
        print("Independent reconstruction agrees.")


if __name__ == "__main__":
    main()
