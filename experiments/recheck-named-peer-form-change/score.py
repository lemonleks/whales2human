"""Prequential next-date form prediction from the historical Dominica catalogue."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction as Q
from hashlib import sha1, sha256
from itertools import combinations_with_replacement
import json
from math import factorial, log
from pathlib import Path
from statistics import mean, median


SOURCE_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LINK_BLOB = "e53c56648399f475e24362a5442157bb6596e90f"
LINKS = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
BAD_LABEL = {"", "0", "na", "n/a", "nan", "unk", "unknown", "zzz"}
FILTERS = ("key", "linked", "date", "id", "label", "count", "gaps", "repeat")
ISSUE = ("focal history", "focal unit", "target unit", "peer count", "prior overlap", "weights")
METRICS = ("named", "common", "shifted", "focal")
COMPARATORS = METRICS[1:]
EPS = 1e-12


def integer(text):
    try:
        return int(text)
    except ValueError:
        return None


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def rows_from(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("wrong catalogue checksum")
    link_bytes = LINKS.read_bytes().replace(b"\r\n", b"\n")
    blob = b"blob " + str(len(link_bytes)).encode("ascii") + b"\x00" + link_bytes
    if sha1(blob).hexdigest() != LINK_BLOB:
        raise ValueError("wrong repeated-view link version")
    links = set()
    for item in csv.DictReader(link_bytes.decode("utf-8-sig").splitlines()):
        if item["table"] == "DominicaCodas":
            links.update((int(item["line"]), int(item["other_line"])))
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source)), links


def screen(rows, linked):
    keys = [integer(row["codaNUM2018"].strip()) for row in rows]
    counts = Counter(keys)
    drops = Counter()
    records = defaultdict(list)
    for line, (row, key) in enumerate(zip(rows, keys), 2):
        if key is None or not 1 <= key <= 4930 or counts[key] != 1:
            drops["key"] += 1
            continue
        if line in linked:
            drops["linked"] += 1
            continue
        try:
            date = datetime.strptime(row["Date"].strip().replace("-", "/"), "%d/%m/%Y").date()
        except ValueError:
            drops["date"] += 1
            continue
        if not 2005 <= date.year <= 2012:
            drops["date"] += 1
            continue
        caller = row["IDN"].strip()
        if len(caller) != 4 or not caller.isascii() or not caller.isdecimal() or caller in {"0000", "9999"}:
            drops["id"] += 1
            continue
        clan, unit, form = (row[name].strip() for name in ("Clan", "Unit", "CodaType"))
        if any(label.casefold() in BAD_LABEL for label in (clan, unit, form)) or "noise" in form.casefold():
            drops["label"] += 1
            continue
        clicks = integer(row["nClicks"].strip())
        if clicks is None or not 3 <= clicks <= 10:
            drops["count"] += 1
            continue
        values = [row[f"ICI{i}"].strip() for i in range(1, 10)]
        active = tuple(number(value) for value in values[:clicks - 1])
        inactive = values[clicks - 1:]
        if any(value is None or value < Decimal(".015") for value in active) or any(
            value.casefold() not in {"", "na", "nan"} and number(value) != 0 for value in inactive
        ):
            drops["gaps"] += 1
            continue
        records[date, clicks, active].append((caller, (clan, unit), form, line, key))

    cells = defaultdict(dict)
    for (date, _, _), copies in records.items():
        if len(copies) != 1:
            drops["repeat"] += len(copies)
            continue
        caller, unit, form, line, key = copies[0]
        cell = cells[caller].setdefault(date, {"units": set(), "forms": defaultdict(list)})
        cell["units"].add(unit)
        cell["forms"][form].append((line, key))
    return cells, {reason: drops[reason] for reason in FILTERS}


def unit_set(history):
    return set().union(*(cell["units"] for cell in history.values()))


def pool(vectors, weights):
    total = sum(weights)
    return tuple(sum(weight * value for weight, value in zip(weights, coordinate)) / total
                 for coordinate in zip(*vectors))


def normalize(vector):
    scale = sum(vector)
    return tuple(value / scale for value in vector)


def apply_change(base, old, recent):
    return normalize(tuple(x * r / o for x, o, r in zip(base, old, recent)))


def profiles(history, vocabulary):
    last = max(history)
    older = [cell["forms"] for date, cell in history.items() if date < last]
    recent = [history[last]["forms"]]

    def distribution(days):
        uniform = Q(1, 4 * len(vocabulary))
        return tuple(uniform + Q(3, 4) * sum(Q(form in forms, len(forms)) for forms in days) / len(days)
                     for form in vocabulary)

    return distribution(older), distribution(recent)


def issue(cells, caller, target, target_units):
    histories = {who: {day: cell for day, cell in dates.items() if day < target}
                 for who, dates in cells.items()}
    own = histories[caller]
    if len(own) < 3:
        return "focal history", None
    units = unit_set(own)
    if len(units) != 1:
        return "focal unit", None
    if units != target_units:
        return "target unit", None
    unit, = units
    peers = sorted(who for who, history in histories.items()
                   if who != caller and len(history) >= 3 and unit_set(history) == units)
    if len(peers) < 2:
        return "peer count", None
    overlaps = [len(own.keys() & histories[who].keys()) for who in peers]
    if max(overlaps) < 2:
        return "prior overlap", None
    weights = [Q(1 + shared, 2 + len(histories[who])) for who, shared in zip(peers, overlaps)]
    if len(set(weights)) == 1:
        return "weights", None

    donors = [histories[who] for who in peers]
    vocabulary = sorted({form for history in [own, *donors] for cell in history.values()
                         for form in cell["forms"]}) + [None]
    focal = pool(profiles(own, vocabulary), (1, 1))
    older, recent = zip(*(profiles(history, vocabulary) for history in donors))
    equal = (1,) * len(peers)
    common = apply_change(pool(older, weights), pool(older, equal), pool(recent, equal))
    named = pool(recent, weights)
    shifted = []
    for shift in range(1, len(peers)):
        reassigned = []
        for index, baseline in enumerate(older):
            other = (index + shift) % len(peers)
            reassigned.append(apply_change(baseline, older[other], recent[other]))
        shifted.append(pool(reassigned, weights))

    def blend(peer):
        return pool((focal, peer), (3, 1))

    return None, {
        "unit": unit,
        "peers": peers,
        "weights": weights,
        "peer_latest": [max(history) for history in donors],
        "own_latest": max(own),
        "vocabulary": vocabulary,
        "named": blend(named),
        "common": blend(common),
        "shifted": [blend(vector) for vector in shifted],
        "focal": focal,
    }


def score_cases(cells):
    cases, refusals = [], []
    for caller, history in sorted(cells.items()):
        for day, cell in sorted(history.items()):
            reason, forecast = issue(cells, caller, day, cell["units"])
            if reason:
                refusals.append({"caller": caller, "date": day.isoformat(), "reason": reason})
                continue
            vocab = forecast["vocabulary"]
            indices = [vocab.index(form) if form in vocab else len(vocab) - 1
                       for form in sorted(cell["forms"])]

            def loss(vector):
                return mean(-log(vector[index]) for index in indices)

            losses = {name: loss(forecast[name]) for name in ("named", "common", "focal")}
            losses["shifted"] = mean(loss(vector) for vector in forecast["shifted"])
            difference_common = forecast["named"] != forecast["common"]
            difference_shifted = any(forecast["named"] != vector for vector in forecast["shifted"])
            cases.append({
                **forecast, "caller": caller, "date": day, "target_forms": cell["forms"],
                "labels": len(indices), "unseen": indices.count(len(vocab) - 1), "losses": losses,
                "different_common": difference_common, "different_shifted": difference_shifted,
            })
    return cases, refusals


def averages(rows):
    values = {name: mean(row[name] for row in rows) for name in METRICS}
    return {**values, **{f"gain_{name}": values[name] - values["named"] for name in COMPARATORS}}


def date_scores(cases):
    dates = defaultdict(list)
    for case in cases:
        dates[case["date"]].append(case)
    result = {}
    for date, batch in sorted(dates.items()):
        losses = averages([case["losses"] for case in batch])
        result[date] = {
            **losses, "cases": len(batch), "labels": sum(case["labels"] for case in batch),
            "unseen": sum(case["unseen"] for case in batch),
            "ties_or_misses": {name: sum(case["losses"][name] - case["losses"]["named"] <= EPS
                                       for case in batch) for name in COMPARATORS},
        }
    return result


def percentile(distribution, p):
    target = (sum(weight for _, weight in distribution) - 1) * p
    lower = int(target)
    found = []
    offset = 0
    for value, weight in sorted(distribution):
        for position in (lower, lower + 1):
            if offset <= position < offset + weight:
                found.append(value)
        if len(found) == 2:
            break
        offset += weight
    return found[0] + float(target - lower) * (found[-1] - found[0])


def uncertainty(dates):
    years = sorted({date.year for date in dates})
    names = METRICS + tuple(f"gain_{name}" for name in COMPARATORS)
    spans = {year: [row for date, row in dates.items() if date.year == year] for year in years}
    draws = {name: [] for name in names}
    combinations = combinations_with_replacement(years, len(years))
    for draw in combinations:
        multiplicity = factorial(len(years))
        for count in Counter(draw).values():
            multiplicity //= factorial(count)
        rows = [row for year in draw for row in spans[year]]
        for name in names:
            draws[name].append((mean(row[name] for row in rows), multiplicity))
    return {name: [percentile(draws[name], p) for p in (Q(1, 40), Q(39, 40))]
            for name in names}


def summarize(cases, refusals, drops, input_count):
    dates = date_scores(cases)
    keys = {
        "year": lambda case: case["date"].year,
        "unit": lambda case: "/".join(case["unit"]),
        "date": lambda case: case["date"].isoformat(),
        "caller": lambda case: case["caller"],
    }
    omissions = {}
    largest = {}
    for field, key in keys.items():
        counts = Counter(map(key, cases))
        if counts:
            largest[field] = min(counts, key=lambda value: (-counts[value], value))
        omissions[field] = {}
        for value in sorted(counts):
            remaining = date_scores([case for case in cases if key(case) != value])
            label = sorted(counts).index(value) + 1 if field == "caller" else value
            omissions[field][str(label)] = {
                "removed_cases": counts[value], "remaining_dates": len(remaining),
                "gains": {name: averages(list(remaining.values()))[f"gain_{name}"]
                          for name in COMPARATORS} if remaining else None,
            }
        if field == "caller" and counts:
            largest[field] = sorted(counts).index(largest[field]) + 1

    def disagreement(case):
        return case["different_common"] and case["different_shifted"]

    diversity = {
        "cases": len(cases), "dates": len(dates), "units": len({case["unit"] for case in cases}),
        "years": len({date.year for date in dates}), "focals": len({case["caller"] for case in cases}),
        "peers": len({who for case in cases for who in case["peers"]}),
        "peer_slots": sum(len(case["peers"]) for case in cases),
        "labels": sum(case["labels"] for case in cases), "unseen": sum(case["unseen"] for case in cases),
        "different_common_cases": sum(case["different_common"] for case in cases),
        "different_shifted_cases": sum(case["different_shifted"] for case in cases),
        "jointly_different_cases": sum(map(disagreement, cases)),
        "jointly_different_dates": len({case["date"] for case in cases if disagreement(case)}),
    }
    limits = {"cases": 24, "dates": 12, "years": 4, "units": 3, "focals": 6, "jointly_different_dates": 12}
    enough = all(diversity[name] >= limit for name, limit in limits.items())
    scores = averages(list(dates.values())) if dates else {}
    intervals = uncertainty(dates) if dates else {}
    fails = []
    if enough:
        if scores["gain_common"] < .02:
            fails.append("shared-change minimum")
        for name in COMPARATORS:
            if scores[f"gain_{name}"] <= EPS or intervals[f"gain_{name}"][0] <= EPS:
                fails.append(f"{name} direction or interval")
            if any(entry["gains"][name] <= EPS for group in omissions.values()
                   for entry in group.values() if entry["gains"] is not None):
                fails.append(f"{name} omission")
    gaps = {
        "focal_latest": [(case["date"] - case["own_latest"]).days for case in cases],
        "peer_latest": [(case["date"] - day).days for case in cases for day in case["peer_latest"]],
    }
    refusal_counts = Counter(item["reason"] for item in refusals)
    return {
        "verdict": "INSUFFICIENT_SUPPORT" if not enough else "MISSES_BENCHMARK" if fails else "PASSES_BENCHMARK",
        "failed_gates": fails, "coverage": diversity, "input_rows": input_count,
        "retained_rows": input_count - sum(drops.values()), "row_exclusions": drops,
        "case_exclusions": {reason: refusal_counts[reason] for reason in ISSUE},
        "scores": scores, "year_intervals": intervals,
        "by_date": {date.isoformat(): row for date, row in dates.items()},
        "largest": largest, "omissions": omissions,
        "latest_gap_days": {name: [min(vals), median(vals), max(vals)] if vals else []
                            for name, vals in gaps.items()},
    }


def self_test():
    rows = []
    focal = ("1001", {1: "4R", 2: "4D", 3: "4R", 8: "4R"})
    close = ("1002", {1: "4D", 2: "4D", 3: "4R"})
    other = ("1003", {2: "4R", 4: "4R", 5: "4D"})
    for caller, forms in (focal, close, other):
        for day, form in forms.items():
            count = len(rows) + 1
            row = {
                "codaNUM2018": str(count), "Date": f"{day}/01/2005", "IDN": caller,
                "Clan": "EC1", "Unit": "F", "CodaType": form, "nClicks": "4",
                "ICI1": str(Decimal(".1") + Decimal(".001") * count), "ICI2": ".12", "ICI3": ".1",
            }
            row.update({f"ICI{i}": "" for i in range(4, 10)})
            rows.append(row)
    target = datetime(2005, 1, 8).date()
    cells, _ = screen(rows, set())
    units = {("EC1", "F")}
    _, split = issue(cells, focal[0], target, units)
    assert split["named"] != split["common"] and split["named"] != split["shifted"][0]
    contaminated = rows + [
        dict(rows[-1], Date="08/01/2005", codaNUM2018="55", CodaType="latest", ICI1=".271"),
        dict(rows[-1], Date="09/01/2005", codaNUM2018="56", CodaType="future", ICI1=".272"),
    ]
    _, unchanged = issue(screen(contaminated, set())[0], focal[0], target, units)
    assert unchanged == split
    agreement = [dict(row, CodaType="4D") for row in rows]
    agreement.append(dict(rows[-1], CodaType="future", codaNUM2018="57", ICI1=".001"))
    agreement_cells, drops = screen(agreement, set())
    _, stationary = issue(agreement_cells, focal[0], target, units)
    assert drops["gaps"] == 1
    assert stationary["named"] == stationary["common"] == stationary["shifted"][0]
    assert percentile([(0, 1), (10, 1)], Q(1, 40)) == .25


def encode(value):
    if isinstance(value, Q):
        return str(value)
    return value.isoformat()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path, nargs="?")
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        print("SYNTHETIC PASS")
        return
    if args.catalogue is None:
        parser.error("catalogue path required")
    rows, linked = rows_from(args.catalogue)
    cells, drops = screen(rows, linked)
    cases, refusals = score_cases(cells)
    result = summarize(cases, refusals, drops, len(rows))
    if args.audit:
        args.audit.write_text(json.dumps({"cases": cases, "refusals": refusals},
                                         default=encode, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
