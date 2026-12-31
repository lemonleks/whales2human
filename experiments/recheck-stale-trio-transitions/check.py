"""Recount the primary forecast from raw workbook rows using exact fractions."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile


def table(filename, pin):
    if sha256(filename.read_bytes()).hexdigest() != pin:
        raise ValueError("Workbook digest does not match plan")
    with ZipFile(filename) as package:
        shared = []
        if "xl/sharedStrings.xml" in package.namelist():
            strings = ElementTree.fromstring(package.read("xl/sharedStrings.xml"))
            for item in strings.findall("{*}si"):
                shared.append("".join(node.text or "" for node in item.iterfind(".//{*}t")))
        xml = ElementTree.fromstring(package.read("xl/worksheets/sheet1.xml"))
    header = None
    for row in xml.findall(".//{*}row"):
        cells = {}
        for cell in row.findall("{*}c"):
            col = cell.attrib["r"].rstrip("0123456789")
            value = cell.findtext("{*}v", "")
            match cell.get("t"):
                case "s":
                    value = shared[int(value)]
                case "inlineStr":
                    value = "".join(t.text or "" for t in cell.iterfind(".//{*}t"))
            cells[col] = value.strip()
        if header is None:
            header = cells
        else:
            yield {name: cells.get(col, "") for col, name in header.items()}


def published_units(families):
    votes = defaultdict(set)
    pin = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"
    for row in table(families, pin):
        label = row["Social Unit"]
        if not label:
            continue
        ids = [row["ID#"]]
        if "_" in ids[0]:
            ids = re.findall("[0-9]+", ids[0])
            if len(ids) != 2 or any(len(token) not in (4, 5) for token in ids):
                continue
        for token in ids:
            if re.fullmatch("[0-9]+", token) and int(token) > 0:
                votes[int(token)].add(label)
    return {whale: label for whale, labels in votes.items() if len(labels) == 1 for label in labels}


def reconstruct(photos, units):
    pin = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
    all_days = defaultdict(list)
    for row in table(photos, pin):
        try:
            value = Fraction(row["Date"])
            if value.denominator != 1:
                continue
            day = date.fromordinal(date(1899, 12, 30).toordinal() + int(value))
        except (ValueError, OverflowError):
            continue
        if day != date(2016, 4, 10):
            all_days[day].append(row)
    ranks = defaultdict(list)
    seen = defaultdict(set)
    mature_on = set()
    memberships = {}
    for day, readings in sorted(all_days.items()):
        team = "DAL" if 2005 <= day.year <= 2012 else "AU" if 2014 <= day.year <= 2016 else ""
        if not team or {row["Organization"] for row in readings if row["Organization"]} != {team}:
            continue
        clusters = defaultdict(list)
        for row in readings:
            token = row["IDN"]
            whale = int(token) if re.fullmatch("[0-9]+", token) and int(token) > 0 else None
            if whale in units:
                ranks[day.year, whale].append(row["Class"].upper()[:1])
            try:
                clock = Fraction(row["TrueTime"])
            except ValueError:
                continue
            sec = int(clock * 86400 + Fraction(1, 2))
            if not row["Cluster"] or not 0 <= clock < 1 or sec >= 86400:
                continue
            label = row["Cluster"]
            repeat = (day == date(2010, 3, 5) and label.isascii() and label.isdecimal()
                      and len(label) == 9 and 201026028 <= int(label) <= 201026036)
            clusters[label, repeat and sec >= 37320].append((sec, whale))
        memberships[day] = []
        for group in clusters.values():
            group.sort(key=lambda item: item[0])
            endpoints = [0]
            for i in range(1, len(group)):
                if group[i][0] - group[i - 1][0] > 7200:
                    endpoints.append(i)
            endpoints.append(len(group))
            for first, last in zip(endpoints, endpoints[1:]):
                party = {whale for _, whale in group[first:last] if whale in units}
                memberships[day].append(party)
                for whale in party:
                    seen[team, whale].add(day)
                    statuses = ranks[day.year, whale]
                    if max(statuses.count("C"), statuses.count("M")) * 2 <= len(statuses):
                        mature_on.add((day, whale))
    return seen, mature_on, memberships


def paired(day, focal, candidates, memberships):
    with_whale = set().union(*(group for group in memberships[day] if focal in group))
    b, c = [name in with_whale for name in candidates]
    return "both" if b and c else "B" if b else "C" if c else "neither"


def recount(photos, families):
    units = published_units(families)
    sightings, mature, memberships = reconstruct(photos, units)
    groups = defaultdict(list)
    for name, group in units.items():
        groups[group].append(name)
    cases = {}
    scores = defaultdict(list)
    tally = Counter()
    for team in ("DAL", "AU"):
        for names in groups.values():
            for trio in combinations(sorted(names), 3):
                a, b, c = trio
                dates = sorted(sightings[team, a] & sightings[team, b] & sightings[team, c])
                joint = {day for day in dates if any(set(trio) <= party for party in memberships[day])}
                eligible = [day for day in dates if all((day, name) in mature for name in trio)]
                returns = {}
                for day in eligible:
                    later = next((d for d in dates if d > day), None)
                    if later and later.year == day.year and (later - day).days <= 14:
                        returns[day] = later
                for index in sorted(set(eligible) & joint):
                    tally["index_cases"] += 3
                    tally["with_return"] += 3 * (index in returns)
                    history = [(day, later) for day, later in returns.items()
                               if (index - later).days >= 14]
                    for focal in trio:
                        candidates = tuple(whale for whale in trio if whale != focal)
                        total = Counter()
                        specific = Counter()
                        for day, later in history:
                            seen = paired(later, focal, candidates, memberships)
                            total[seen] += 1
                            if day in joint:
                                specific[seen] += 1
                        n_joint = specific["B"] + specific["C"]
                        n_other = total["B"] + total["C"] - n_joint
                        key = index.isoformat(), trio, focal
                        future = returns[index].isoformat() if index in returns else None
                        actual = paired(returns[index], focal, candidates, memberships) if future else None
                        if min(n_joint, n_other) < 2:
                            cases[key] = (future, n_joint, n_other, actual, None, None)
                            continue
                        base = Fraction(total["B"] + 1, n_joint + n_other + 2)
                        order = Fraction(specific["B"] + 1, n_joint + 2)
                        cases[key] = (future, n_joint, n_other, actual, base, order)
                        tally["historically_supported"] += 1
                        if not future:
                            continue
                        tally["supported_with_return"] += 1
                        tally[actual] += 1
                        if actual in ("B", "C"):
                            target = int(actual == "B")
                            scores[index].append(((base - target) ** 2, (order - target) ** 2))
    tally["scored_dates"] = len(scores)
    tally["scored"] = sum(map(len, scores.values()))
    brier = tuple(
        sum(sum(score[i] for score in values) / len(values) for values in scores.values()) / len(scores)
        for i in range(2)
    ) if scores else (None, None)
    return cases, tally, brier


def compare(cases, private_path):
    with private_path.open(encoding="utf-8") as stream:
        source = json.load(stream)["primary"]
    original = {(item["index"], tuple(item["trio"]), item["focal"]): item for item in source}
    if original.keys() != cases.keys() or len(original) != len(source):
        raise AssertionError("Case sets differ")
    for key, (later, n_joint, n_other, actual, base, order) in cases.items():
        row = original[key]
        expected = (later, n_joint, n_other, actual,
                    None if base is None else float(base), None if order is None else float(order))
        observed = tuple(row.get(field) for field in (
            "return", "joint_exclusive", "other_exclusive", "outcome", "baseline", "ordered"
        ))
        if observed != expected:
            raise AssertionError("A case outcome, history support or prediction differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("families", type=Path)
    parser.add_argument("--against", type=Path, help="verify every case against a private scorer export")
    args = parser.parse_args()
    cases, tally, (base, order) = recount(args.photos, args.families)
    if args.against:
        compare(cases, args.against)
        print(f"Exact case verification passed for {len(cases)} index cases")
    print("Independent recount " + ", ".join(f"{key}={tally[key]}" for key in (
        "index_cases", "with_return", "historically_supported", "supported_with_return",
        "B", "C", "both", "neither", "scored", "scored_dates"
    )))
    if base is not None:
        print(f"Independent Brier baseline={float(base):.9f} ordered={float(order):.9f} "
              f"gain={float(base - order):+.9f}")


if __name__ == "__main__":
    main()
