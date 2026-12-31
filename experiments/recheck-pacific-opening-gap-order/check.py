"""Independent T-4161 recount using graph traversal, rational gaps and explicit pairs."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import pairwise
import json
from math import fsum, isclose, log
from pathlib import Path
from random import Random
import re
import subprocess

PIN = "f5ee284b2e15b8ffff9a164c50fe8c492341a2d9:experiments/pacific-clock/times.csv"
HASHES = ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
          "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
ABSENT = {"", "na", "#n/a", "nan", "unk"}
CLANS = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
ARMS = ("template", "catalogue_pooled", "catalogue_clan", "stamp_pooled", "stamp_clan")
ORDERS = ("catalogue", "stamp")


def records(blob, digest):
    assert sha256(blob).hexdigest() == digest
    return [dict(zip(keys, map(str.strip, row))) for keys, row in table(blob)]


def table(blob):
    reader = csv.reader(StringIO(blob.decode("utf-8-sig")))
    names = next(reader)
    return ((names, values) for values in reader)


def field(text):
    return text.lower() not in ABSENT


def rational(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def count(text):
    value = rational(text)
    return value.numerator if value is not None and value.denominator == 1 else 0


def dated(row):
    text = row["date"]
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return ""
    try:
        year = datetime.strptime(text, "%Y-%m-%d").year
    except ValueError:
        return ""
    return text if year == count(row["year"]) else ""


def connected(rows):
    edges = defaultdict(set)
    unresolved = set()
    for row in rows.values():
        day, place, group = row["day"], row["loc"], row["grpvar"]
        group_node = ("group", group)
        if not day:
            if field(group):
                unresolved.add(group_node)
            continue
        link = ("date", day)
        edges[link]
        peers = []
        if field(place):
            peers.append(("campaign", place, day[:4]))
        if field(group):
            peers.append(group_node)
        for peer in peers:
            edges[link].add(peer)
            edges[peer].add(link)
    lookup = {}
    while edges:
        first = next(iter(edges))
        frontier = [first]
        component = {first}
        while frontier:
            for node in edges.pop(frontier.pop()):
                if node not in component:
                    component.add(node)
                    frontier.append(node)
        dates = sorted(key[1] for key in component if key[0] == "date")
        if not component & unresolved:
            lookup.update(dict.fromkeys(dates, dates[0]))
    return lookup


def read_opportunities(data, linkage):
    rows = {}
    for i, raw in enumerate(data, 1):
        row = dict(raw)
        row.update(day=dated(row), size=count(row["nclicks"]))
        row["gaps"] = tuple(rational(row[f"ICI{pos}"]) for pos in range(1, 31))
        row["segment"] = row["day"], row["loc"], row["grpvar"]
        rows[i] = row
    block = connected(rows)
    marks = {}
    barred = set()
    link_ids = set()
    for link in linkage:
        i = int(link["row"])
        assert i in rows and i not in link_ids
        link_ids.add(i)
        stamp = datetime.fromisoformat(link["time"])
        assert stamp.isoformat(sep=" ") == link["time"] and stamp.tzinfo is None
        day = stamp.date().isoformat()
        row = rows[i]
        if link["gaps"] == "doubled":
            barred.update([day, row["day"]])
        left, right = row["coda_number"], link["coda_number"]
        lv, rv = rational(left), rational(right)
        matched = left == right or (lv is not None and lv.denominator == 1 and lv == rv)
        if matched and day == row["day"] and link["step_s"] == "1":
            marks[i] = (stamp.hour * 3600 + stamp.minute * 60 + stamp.second, link["gaps"], link["note"])

    for row in rows.values():
        if "1992-06-01" <= row["day"] <= "1993-04-30" and 3 <= row["size"] <= 31:
            v = row["gaps"][:row["size"] - 1]
            if all(gap is not None and gap > 0 and
                   abs(gap - Fraction(round(gap * 200), 200)) < Fraction(51, 1000000) for gap in v):
                barred.add(row["day"])

    segments = defaultdict(list)
    used_ids = Counter((r["day"], r["grpvar"], r["coda_number"]) for r in rows.values())
    removed = {}
    for i, r in rows.items():
        day = r["day"]
        if day not in block:
            removed[i] = "date_or_repertoire"
        elif day in barred or not 1985 <= int(day[:4]) <= 2000:
            removed[i] = "out_of_period_or_coarse_day"
        elif not all(map(field, (r["loc"], r["grpvar"]))):
            removed[i] = "missing_group"
        else:
            segments[r["segment"]].append(i)
    time_pairs = {}
    raw_pairs = {}
    untimed = {}
    for segment, indices in segments.items():
        clocks = defaultdict(list)
        for i in indices:
            if i in marks:
                clocks[marks[i][0]].append(i)
        raw_pairs.update({b: a for a, b in pairwise(indices)})
        for previous, current in pairwise(sorted(clocks)):
            if 2 <= current - previous <= 10 and len(clocks[previous]) == len(clocks[current]) == 1:
                time_pairs[clocks[current][0]] = clocks[previous][0]
        untimed[segment] = sum(i not in marks for i in indices)
        for i in indices:
            r = rows[i]
            key = r["day"], r["grpvar"], r["coda_number"]
            kind = None
            if not field(key[-1]) or used_ids[key] > 1:
                kind = "missing_or_duplicate_id"
            elif i not in marks or len(clocks[marks[i][0]]) > 1:
                kind = "missing_or_tied_stamp"
            elif marks[i][1:] != ("same", ""):
                kind = "link_flag"
            elif r["clan_name"] not in CLANS or not field(r["coda_type"]):
                kind = "clan_or_type"
            else:
                used = r["size"] - 1
                valid = 3 <= used <= 9 and all(
                    g is not None and g >= Fraction(3, 200) for g in r["gaps"][:used])
                remainder = all(not field(r[f"ICI{pos}"]) or r["gaps"][pos - 1] == 0
                                for pos in range(used + 1, 31)) if valid else False
                if not remainder:
                    kind = "intervals_or_count"
            if kind is not None:
                removed[i] = kind

    copies = set()
    slices = defaultdict(list)
    for i in rows.keys() - removed.keys():
        r = rows[i]
        slices[r["day"], r["size"], marks[i][0]].append(i)
    for (day, size, sec), ids in slices.items():
        neighbors = [i for offset in (0, 1, 2) for i in slices.get((day, size, sec + offset), ())]
        for a in ids:
            for b in neighbors:
                if a != b and all(
                        abs(x - y) <= Fraction(1, 1000)
                        for x, y in zip(rows[a]["gaps"][:size - 1], rows[b]["gaps"][:size - 1])):
                    copies.update((a, b))
    return rows, block, marks, raw_pairs, time_pairs, untimed, removed, copies


def median(seq):
    values = sorted(seq)
    middle = len(values) // 2
    return (values[middle - 1] + values[middle]) / 2 if len(values) % 2 == 0 else values[middle]


def slope(observations):
    points = defaultdict(list)
    for x, y, date_count in observations:
        if x:
            points[y / x].append(abs(x) / date_count)
    if not points:
        return 0.0
    full = fsum(fsum(weights) for weights in points.values())
    weights = []
    for knot in sorted(points):
        weights.append(fsum(points[knot]))
        if 2 * fsum(weights) >= full:
            return max(-1, min(1, knot))
    raise AssertionError("Weighted median was not reached")


def compare(left, right):
    assert isclose(left, right, rel_tol=0, abs_tol=1e-10), (left, right)


def verify_cases(inputs, film, retain):
    rows, block, marks, raw_pairs, clock_pairs, untimed, original_excluded, copies = inputs
    excluded = dict(original_excluded)
    if not retain:
        excluded.update(dict.fromkeys(copies, "near_copy"))
    eligible = sorted(rows.keys() - excluded.keys())
    measured = {}
    for i in eligible:
        r = rows[i]
        measured[i] = (r["coda_type"], r["size"]), log(float(r["gaps"][0])), r["clan_name"], r["day"]
    candidates = {}
    for i in eligible:
        a, b = raw_pairs.get(i), clock_pairs.get(i)
        if a in measured and b in measured and measured[i][2] == measured[a][2] == measured[b][2]:
            candidates[i] = (a, b)
        else:
            excluded[i] = "no_common_predecessors_or_clan"

    checked = set()
    for held in sorted({block[measured[i][3]] for i in candidates}):
        per_date = defaultdict(list)
        for form, value, clan, day in measured.values():
            if block[day] != held:
                per_date[form, day].append(value)
        medians = defaultdict(dict)
        for (form, day), sample in per_date.items():
            medians[form][day] = median(sample)
        template = {form: median(days.values()) for form, days in medians.items()
                    if len(days) >= 3 and len({block[d] for d in days}) >= 2}
        train = []
        ready = {}
        for i, pair in candidates.items():
            keys = [measured[j][0] for j in (i, *pair)]
            day = measured[i][3]
            if set(keys) <= template.keys():
                ready[i] = [template[key] for key in keys]
                if block[day] != held:
                    train.append(i)
            elif block[day] == held:
                excluded[i] = "training_form_support"
        denominators = Counter(measured[i][3] for i in train)
        groups = defaultdict(list)
        for i in train:
            groups[measured[i][2]].append(i)
        fit = {"pool": train}
        for clan, indices in groups.items():
            dates = {measured[i][3] for i in indices}
            if len(dates) >= 5 and len({block[d] for d in dates}) >= 2:
                fit[clan] = indices
        coefficients = {}
        fold = film["folds"][held]
        assert fold["training_cases"] == len(train)
        assert fold["training_dates"] == sorted(denominators)
        assert fold["test_dates"] == sorted({r["day"] for i, r in rows.items()
                                             if block.get(r["day"]) == held and
                                             original_excluded.get(i) not in SKIP})
        for order, n in zip(ORDERS, (0, 1)):
            coefficients[order] = {}
            for name, indices in fit.items():
                terms = []
                for i in indices:
                    partner = candidates[i][n]
                    terms.append((measured[partner][1] - ready[i][n + 1],
                                  measured[i][1] - ready[i][0], denominators[measured[i][3]]))
                coefficients[order][name] = slope(terms)
                compare(coefficients[order][name], fold["coefficients"][order][name])
        for i, pair in candidates.items():
            _, actual, clan, day = measured[i]
            if block[day] != held or i not in ready:
                continue
            if clan not in fit:
                excluded[i] = "training_clan_support"
                continue
            checked.add(i)
            record = film["cases"][str(i)]
            assert record["day"] == day and record["clan"] == clan and record["block"] == held
            assert record["predecessors"] == list(pair)
            assert Fraction(record["observed_gap_s"]) == rows[i]["gaps"][0]
            assert record["catalogue_displayed_wait_s"] == marks[i][0] - marks[pair[0]][0]
            assert record["stamp_displayed_wait_s"] == marks[i][0] - marks[pair[1]][0]
            assert record["untimed_rows_in_group"] == untimed[rows[i]["segment"]]
            for left, right in zip(record["templates"], ready[i]):
                compare(left, right)
            predictions = {"template": ready[i][0]}
            for n, order in enumerate(ORDERS):
                correction = measured[pair[n]][1] - ready[i][n + 1]
                predictions[order + "_pooled"] = ready[i][0] + correction * coefficients[order]["pool"]
                predictions[order + "_clan"] = ready[i][0] + correction * coefficients[order][clan]
            for arm, predicted in predictions.items():
                compare(record["predictions"][arm], predicted)
                compare(record["losses"][arm], abs(actual - predicted))
    assert {str(i) for i in checked} == set(film["cases"])
    assert {str(i): reason for i, reason in excluded.items()} == film["exclusions"]
    assert Counter(excluded.values()) == film["summary"]["exclusions"]


SKIP = {"date_or_repertoire", "out_of_period_or_coarse_day", "missing_group"}



def mean(values):
    values = list(values)
    return fsum(values) / len(values)


def verify_score(film):
    cases = list(film["cases"].values())
    summary = film["summary"]
    assert len(cases) == summary["targets"]
    days_in_block = defaultdict(set)
    rows_on_day = defaultdict(list)
    for row in cases:
        rows_on_day[row["day"]].append(row)
        days_in_block[row["block"]].add(row["day"])
    nb = len(days_in_block)
    assert len(rows_on_day) == summary["dates"] and nb == summary["blocks"]
    if not cases:
        return
    by_day = {day: {arm: mean(row["losses"][arm] for row in rows) for arm in ARMS}
              for day, rows in rows_on_day.items()}
    for day, values in by_day.items():
        for arm, value in values.items():
            compare(value, summary["by_date"][day][arm])
    for row in cases:
        compare(row["weight"], 1 / nb / len(days_in_block[row["block"]]) / len(rows_on_day[row["day"]]))
    for arm in ARMS:
        compare(fsum(row["weight"] * row["losses"][arm] for row in cases), summary["losses"][arm])
    keys = sorted(days_in_block, key=lambda key: min(days_in_block[key]))
    pairs = {}
    for order in ORDERS:
        pairs[order + "_pooled_gain"] = "template", order + "_pooled"
        pairs[order + "_clan_gain"] = order + "_pooled", order + "_clan"
        pairs[order + "_total_gain"] = "template", order + "_clan"
    block_values = [{name: mean(by_day[day][a] - by_day[day][b] for day in days_in_block[key])
                     for name, (a, b) in pairs.items()} for key in keys]
    rng = Random(20261231)
    sampled = [Counter(rng.randrange(nb) for _ in range(nb)) for _ in range(10000)]
    for name in pairs:
        compare(mean(x[name] for x in block_values), summary["gains"][name])
        series = sorted(fsum(block_values[i][name] * n for i, n in draw.items()) / nb for draw in sampled)
        for bound, p in zip(summary["intervals"][name], (0.0125, .9875)):
            position = 9999 * p
            left = int(position)
            fraction = position - left
            compare(series[left] * (1 - fraction) + series[left + 1] * fraction, bound)
        for i, key in enumerate(keys):
            if nb > 1:
                compare(mean(v[name] for j, v in enumerate(block_values) if i != j),
                        summary["omissions"][key][name])


def fixtures():
    shared = [(x, .25 * x, 2) for x in (-2, 1, 3)]
    different = [(x, -.5 * x, 2) for x in (-2, 1, 3)]
    compare(slope(shared), .25)
    compare(slope(shared + shared), .25)
    compare(slope(different), -.5)
    assert slope(shared + different) != slope(shared)
    data, links = [], []
    for i, sec in enumerate((6, 2, 8, 8, 11, None), 1):
        row = {"date": "1999-01-01", "year": "1999", "loc": "A", "grpvar": "D",
               "coda_number": str(i), "nclicks": "4", "coda_type": "8", "clan_name": "REG"}
        row.update({f"ICI{j}": str(Fraction(i + 10, 100)) if j <= 3 else "0" for j in range(1, 31)})
        data.append(row)
        if sec is not None:
            links.append({"row": str(i), "coda_number": str(i), "step_s": "1",
                          "gaps": "same", "note": "", "time": f"1999-01-01 00:00:{sec:02d}"})
    _, _, marks, filing, stamp, _, excluded, _ = read_opportunities(data, links)
    assert filing[2] == 1 and marks[filing[2]][0] > marks[2][0]
    assert stamp[1] == 2 and 5 not in stamp and 6 not in marks
    assert excluded[3] == excluded[4] == excluded[6] == "missing_or_tied_stamp"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify", required=True, type=Path)
    args = parser.parse_args()
    fixtures()
    clock = subprocess.check_output(["git", "show", PIN], cwd=Path(__file__).resolve().parents[2])
    inputs = read_opportunities(records(args.source.read_bytes(), HASHES[0]), records(clock, HASHES[1]))
    film = json.loads(args.verify.read_text(encoding="utf-8"))
    for name, retain in (("primary", False), ("retain_copies", True)):
        verify_cases(inputs, film[name], retain)
        verify_score(film[name])
        print(f"VERIFY {name}: PASS ({len(film[name]['cases'])} targets)")


if __name__ == "__main__":
    main()
