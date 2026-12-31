"""Score the frozen Dominica trio-transition comparison."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations, pairwise
import json
from pathlib import Path
import random
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


PHOTO = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
FAMILY = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"
EPOCH = date(1899, 12, 30)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REPEAT_DAY = date(2010, 3, 5)
NIGHT_DAY = date(2016, 4, 10)


def rows(path, digest, columns):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected input digest")
    with ZipFile(path) as archive:
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            table = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in item.iter(NS + "t")) for item in table]
        with archive.open("xl/worksheets/sheet1.xml") as sheet:
            headers = None
            for _, row in ET.iterparse(sheet):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row.findall(NS + "c"):
                    column = re.match(r"[A-Z]+", cell.attrib["r"])[0]
                    if headers is not None and column not in headers:
                        continue
                    value = cell.findtext(NS + "v", "")
                    if cell.get("t") == "s":
                        value = shared[int(value)]
                    if cell.get("t") == "inlineStr":
                        value = "".join(t.text or "" for t in cell.iter(NS + "t"))
                    values[column] = value.strip()
                if headers is None:
                    headers = {col: name for col, name in values.items() if name in columns}
                    if set(headers.values()) != set(columns):
                        raise ValueError("Unexpected worksheet columns")
                else:
                    yield {name: values.get(col, "") for col, name in headers.items()}
                row.clear()


def identifier(value):
    return (int(value) or None) if re.fullmatch(r"[0-9]+", value) else None


def units(path):
    assignments = defaultdict(set)
    for row in rows(path, FAMILY, ("ID#", "Social Unit")):
        code, unit = row["ID#"], row["Social Unit"]
        if not unit:
            continue
        whale = identifier(code)
        if whale:
            assignments[whale].add(unit)
            continue
        numbers = re.findall(r"[0-9]+", code)
        if "_" in code and len(numbers) == 2 and all(4 <= len(item) <= 5 for item in numbers):
            for number in numbers:
                if int(number):
                    assignments[int(number)].add(unit)
    return {whale: next(iter(labels)) for whale, labels in assignments.items() if len(labels) == 1}


def as_date(value):
    try:
        serial = Decimal(value)
        if serial.is_finite() and serial == serial.to_integral_value():
            return EPOCH + timedelta(days=int(serial))
    except (InvalidOperation, OverflowError):
        pass
    return None


def as_second(value):
    try:
        fraction = Decimal(value)
        if 0 <= fraction < 1:
            second = int((fraction * 86400).to_integral_value(rounding=ROUND_HALF_UP))
            return second if second < 86400 else None
    except InvalidOperation:
        pass
    return None


def campaign(day, teams):
    if 2005 <= day.year <= 2012 and teams == {"DAL"}:
        return "DAL"
    if 2014 <= day.year <= 2016 and teams == {"AU"}:
        return "AU"
    return None


@dataclass
class Day:
    team: str
    adults: set
    times: dict
    joint: set
    pairs: set


def day_panel(path, unit, remove_repeat=False):
    fields = ("Date", "TrueTime", "Cluster", "Organization", "Class", "IDN")
    photos = defaultdict(list)
    for row in rows(path, PHOTO, fields):
        day = as_date(row["Date"])
        if day is not None and day != NIGHT_DAY and not (remove_repeat and day == REPEAT_DAY):
            photos[day].append(row)

    classes = defaultdict(Counter)
    panel = {}
    for day, observations in sorted(photos.items()):
        team = campaign(day, {row["Organization"] for row in observations if row["Organization"]})
        if team is None:
            continue
        clusters = defaultdict(list)
        times = defaultdict(list)
        for row in observations:
            whale = identifier(row["IDN"])
            if whale is not None:
                classes[day.year, whale][row["Class"].upper()[:1]] += 1
            tag = row["Cluster"]
            second = as_second(row["TrueTime"])
            if not tag or second is None:
                continue
            repeated = (day == REPEAT_DAY and tag in {str(i) for i in range(201026028, 201026037)})
            clusters[tag, repeated and second >= 37320].append((second, whale))
            if whale in unit:
                times[whale].append(second)
        pairs, joint = set(), set()
        for events in clusters.values():
            schools = [set()]
            previous = None
            for second, whale in sorted(events, key=lambda event: event[0]):
                if previous is not None and second - previous > 7200:
                    schools.append(set())
                if whale in unit:
                    schools[-1].add(whale)
                previous = second
            for members in schools:
                pairs.update(combinations(sorted(members), 2))
                for trio in combinations(sorted(members), 3):
                    if unit[trio[0]] == unit[trio[1]] == unit[trio[2]]:
                        joint.add(trio)
        adults = set()
        for whale in times:
            tally = classes[day.year, whale]
            if 2 * max(tally["C"], tally["M"]) <= tally.total():
                adults.add(whale)
        panel[day] = Day(team, adults, times, joint, pairs)
    return panel


def outcome(day, focal, candidates):
    b, c = candidates
    with_b = tuple(sorted((focal, b))) in day.pairs
    with_c = tuple(sorted((focal, c))) in day.pairs
    return ("neither", "C", "B", "both")[2 * with_b + with_c]


def covered(day, trio):
    merged = sorted((second, whale) for whale in trio for second in day.times[whale])
    window = Counter()
    left = 0
    for second, whale in merged:
        window[whale] += 1
        while second - merged[left][0] > 3440:
            arrived = merged[left][1]
            window[arrived] -= 1
            if not window[arrived]:
                del window[arrived]
            left += 1
        if len(window) == 3:
            return True
    return False


def chance(values):
    return (values["B"] + 1) / (values["B"] + values["C"] + 2)


def build_cases(panel, unit):
    calendar = defaultdict(list)
    for current, info in panel.items():
        parties = defaultdict(set)
        for whale in info.times:
            parties[unit[whale]].add(whale)
        for party in parties.values():
            for trio in combinations(sorted(party), 3):
                calendar[info.team, trio].append(current)

    cases = []
    for (_, trio), dates in sorted(calendar.items()):
        links = {
            start: end for start, end in pairwise(dates)
            if start.year == end.year and (end - start).days <= 14
        }
        adults = {day for day in dates if panel[day].adults.issuperset(trio)}
        for focal in trio:
            candidates = tuple(whale for whale in trio if whale != focal)
            outcomes = {day: outcome(panel[day], focal, candidates) for day in dates}
            old_edges = [(start, end) for start, end in links.items() if start in adults]
            for index in sorted(adults):
                if trio not in panel[index].joint:
                    continue
                joint = Counter()
                other = Counter()
                reversed_joint = Counter()
                for start, end in old_edges:
                    if (index - end).days < 14:
                        continue
                    stratum = joint if trio in panel[start].joint else other
                    stratum[outcomes[end]] += 1
                    if trio in panel[end].joint:
                        reversed_joint[outcomes[start]] += 1
                support = (joint["B"] + joint["C"], other["B"] + other["C"])
                record = {
                    "index": index.isoformat(), "unit": unit[focal], "trio": trio, "focal": focal,
                    "return": links[index].isoformat() if index in links else None,
                    "joint_exclusive": support[0], "other_exclusive": support[1],
                    "joint_history": dict(joint), "other_history": dict(other),
                    "reversed_history": dict(reversed_joint),
                }
                if min(support) >= 2:
                    record["baseline"] = chance(joint + other)
                    record["ordered"] = chance(joint)
                    if reversed_joint["B"] + reversed_joint["C"] >= 2:
                        record["reversed"] = chance(reversed_joint)
                if index in links:
                    later = links[index]
                    record["outcome"] = outcomes[later]
                    record["window"] = covered(panel[index], trio) and covered(panel[later], trio)
                cases.append(record)
    return cases


def loss(case, key):
    return (case[key] - (case["outcome"] == "B")) ** 2


def averages(cases, keys=("baseline", "ordered")):
    dates = Counter(case["index"] for case in cases)
    return {
        name: sum(loss(case, name) / dates[case["index"]] for case in cases) / len(dates)
        for name in keys
    } if dates else {name: None for name in keys}


def gain(case):
    return loss(case, "baseline") - loss(case, "ordered")


def percentile(values, share):
    index = share * (len(values) - 1)
    low = int(index)
    return values[low] + (index - low) * (values[low + 1] - values[low])


def blocks(cases, group):
    counts = Counter(case["index"] for case in cases)
    weight = defaultdict(float)
    total = defaultdict(float)
    for case in cases:
        label = case["index"][:4] if group == "season" else case["unit"]
        value = 1 / counts[case["index"]]
        weight[label] += value
        total[label] += gain(case) * value
    labels = sorted(weight)
    if not labels:
        return {"groups": 0, "interval": None, "deletions": {}, "dominant": None}
    rng = random.Random(2818)
    draws = []
    for _ in range(10000):
        sample = [rng.choice(labels) for _ in labels]
        draws.append(sum(total[key] for key in sample) / sum(weight[key] for key in sample))
    draws.sort()
    deletions = {}
    for omitted in labels:
        remainder = [case for case in cases if (
            case["index"][:4] if group == "season" else case["unit"]
        ) != omitted]
        scores = averages(remainder)
        deletions[omitted] = scores["baseline"] - scores["ordered"] if remainder else None
    return {
        "groups": len(labels), "interval": [percentile(draws, p) for p in (.025, .975)],
        "deletions": deletions, "dominant": min(labels, key=lambda key: (-weight[key], key)),
    }


def summarize(cases):
    supported = [case for case in cases if "baseline" in case]
    with_return = [case for case in cases if case["return"]]
    eligible = [case for case in supported if case["return"]]
    scored = [case for case in eligible if case["outcome"] in ("B", "C")]
    dates = len({case["index"] for case in scored})
    scores = averages(scored)
    return {
        "index_cases": len(cases), "index_dates": len({case["index"] for case in cases}),
        "with_return": len(with_return), "historically_supported": len(supported),
        "supported_with_return": len(eligible),
        "outcomes_on_all_returns": dict(sorted(Counter(case["outcome"] for case in with_return).items())),
        "outcomes_on_supported_returns": dict(sorted(Counter(case["outcome"] for case in eligible).items())),
        "joint_exclusive_support": dict(sorted(Counter(case["joint_exclusive"] for case in cases).items())),
        "other_exclusive_support": dict(sorted(Counter(case["other_exclusive"] for case in cases).items())),
        "scored": len(scored), "scored_dates": dates,
        "scored_return_dates": len({case["return"] for case in scored}),
        "by_season": dict(sorted(Counter(case["index"][:4] for case in scored).items())),
        "by_unit": dict(sorted(Counter(case["unit"] for case in scored).items())),
        "case_effect": dict(sorted(Counter(
            "help" if gain(case) > 0 else "hurt" if gain(case) < 0 else "tie"
            for case in scored
        ).items())),
        **scores,
        "gain": scores["baseline"] - scores["ordered"] if scored else None,
    }, scored


def assess(cases):
    summary, scored = summarize(cases)
    season, unit = (blocks(scored, group) for group in ("season", "unit"))
    interval = None
    if scored:
        interval = [min(season["interval"][0], unit["interval"][0]),
                    max(season["interval"][1], unit["interval"][1])]
    if summary["scored_dates"] < 12 or min(season["groups"], unit["groups"]) < 4:
        verdict = "coverage audit"
    elif (summary["gain"] >= 0.01 and interval[0] > 0
          and all(value is not None and value > 0
                  for part in (season, unit) for value in part["deletions"].values())):
        verdict = "supports ordered history"
    elif interval[1] < 0:
        verdict = "ordered direction falsified"
    else:
        verdict = "direction unresolved"
    reversed_cases = [case for case in scored if "reversed" in case]
    hour_cases = [case for case in scored if case["window"]]
    return {
        **summary, "verdict": verdict, "interval_envelope": interval,
        "seasons": season, "units": unit,
        "reversal": {"n": len(reversed_cases),
                     **averages(reversed_cases, ("baseline", "ordered", "reversed"))},
        "window": {"n": len(hour_cases), **averages(hour_cases)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    parser.add_argument("families", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private JSON with individual case locators")
    args = parser.parse_args()
    unit = units(args.families)
    cases = build_cases(day_panel(args.photos, unit), unit)
    omit_repeat = build_cases(day_panel(args.photos, unit, remove_repeat=True), unit)
    report = assess(cases)
    report["without_2010_03_05"] = assess(omit_repeat)
    if args.cases:
        args.cases.write_text(json.dumps({"primary": cases, "without_2010_03_05": omit_repeat},
                                         indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
