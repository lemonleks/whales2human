"""Independently reconstruct source cells, forecasts and log-loss summaries."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile


CATALOGUE_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
DROP_LABELS = {"", "0", "na", "n/a", "nan", "unk", "unknown", "zzz"}
NAMES = ("named", "common", "shifted", "focal")
EPS = 1e-12


def rejected(message):
    raise ValueError(message)


def reconstruction(path):
    if sha256(path.read_bytes()).hexdigest() != CATALOGUE_SHA:
        rejected("wrong source digest")
    shared = Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv"
    with shared.open(encoding="utf-8-sig", newline="") as stream:
        linked = {
            int(pair[column]) for pair in csv.DictReader(stream) if pair["table"] == "DominicaCodas"
            for column in ("line", "other_line")
        }
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))

    def as_int(value):
        try:
            return int(value)
        except ValueError:
            return None

    counts = Counter(as_int(row["codaNUM2018"]) for row in rows)

    def parse(record, line):
        key = as_int(record["codaNUM2018"])
        if key is None or key not in range(1, 4931) or counts[key] != 1:
            rejected("key")
        if line in linked:
            rejected("linked")
        try:
            day, month, year = record["Date"].strip().replace("-", "/").split("/")
            if len(year) != 4 or len(day) not in (1, 2) or len(month) not in (1, 2):
                rejected("date")
            when = date(int(year), int(month), int(day))
        except ValueError:
            rejected("date")
        if when.year not in range(2005, 2013):
            rejected("date")
        caller = record["IDN"].strip()
        if len(caller) != 4 or any(char not in "0123456789" for char in caller) or caller in ("0000", "9999"):
            rejected("id")
        form = record["CodaType"].strip()
        unit = (record["Clan"].strip(), record["Unit"].strip())
        if {entry.lower() for entry in (*unit, form)} & DROP_LABELS or "noise" in form.lower():
            rejected("label")
        count = as_int(record["nClicks"])
        if count not in range(3, 11):
            rejected("count")

        def interval(position):
            token = record[f"ICI{position}"].strip()
            if position >= count and token.lower() in ("", "na", "nan"):
                return Decimal(0)
            try:
                value = Decimal(token)
            except InvalidOperation:
                rejected("gaps")
            if not value.is_finite() or (position < count and value < Decimal("0.015")):
                rejected("gaps")
            if position >= count and value != 0:
                rejected("gaps")
            return value

        gaps = tuple(interval(index) for index in range(1, 10))[:count - 1]
        return (when, count, gaps), (caller, when, unit, form, (line, key))

    errors = Counter()
    parsed = []
    for line, row in enumerate(rows, start=2):
        try:
            parsed.append(parse(row, line))
        except ValueError as error:
            errors[str(error)] += 1
    duplicates = Counter(signature for signature, _ in parsed)
    groups = defaultdict(dict)
    for signature, (caller, when, unit, form, locator) in parsed:
        if duplicates[signature] > 1:
            errors["repeat"] += 1
        else:
            entries = groups[when].setdefault(caller, [])
            entries.append((unit, form, locator))
    return groups, errors, len(rows)


def rescale(distribution):
    normalizer = sum(distribution.values())
    return {key: value / normalizer for key, value in distribution.items()}


def produce(archive, threshold, focal, units):
    prior = {who: history for who, history in archive.items() if len(history) >= 3}
    if focal not in prior:
        return "focal history", None
    focal_history = prior.pop(focal)
    unit = set().union(*(entry[0] for entry in focal_history.values()))
    if len(unit) != 1:
        return "focal unit", None
    if unit != units:
        return "target unit", None
    pool = {who: bounds for who, bounds in prior.items()
            if set().union(*(entry[0] for entry in bounds.values())) == unit}
    if len(pool) < 2:
        return "peer count", None
    weights = {}
    successes = []
    for who, dates in pool.items():
        shared = sum(when in focal_history for when in dates)
        successes.append(shared)
        weights[who] = Fraction(shared + 1, len(dates) + 2)
    if max(successes) < 2:
        return "prior overlap", None
    if len(set(weights.values())) == 1:
        return "weights", None

    people = {focal: focal_history, **pool}
    labels = {label for history in people.values() for _, forms in history.values() for label in forms}
    vocabulary = sorted(labels) + [None]
    later = {who: max(history) for who, history in people.items()}
    assert all(when < threshold for when in later.values())

    def distribution(who, recent):
        newest = later[who]
        history = people[who]
        sample = [forms for when, (_, forms) in history.items() if (when == newest) == recent]
        return {
            name: (1 / Fraction(len(vocabulary)) +
                   3 * sum(Fraction(name in forms, len(forms)) for forms in sample) / len(sample)) / 4
            for name in vocabulary
        }

    old = {who: distribution(who, recent=False) for who in people}
    new = {who: distribution(who, recent=True) for who in people}
    own = {name: (old[focal][name] + new[focal][name]) / 2 for name in vocabulary}
    peers = sorted(weights)
    total = sum(weights.values())
    common = rescale({
        name: (sum(old[who][name] * weights[who] for who in peers)
               * sum(new[who][name] for who in peers)
               / sum(old[who][name] for who in peers))
        for name in vocabulary
    })
    named = {name: sum(new[who][name] * weights[who] for who in peers) / total for name in vocabulary}
    remapped = []
    for offset in range(1, len(peers)):
        donors = peers[offset:] + peers[:offset]
        updates = {
            who: rescale({name: old[who][name] * new[donor][name] / old[donor][name]
                          for name in vocabulary})
            for who, donor in zip(peers, donors)
        }
        remapped.append({name: sum(updates[who][name] * weights[who] for who in peers) / total
                         for name in vocabulary})

    def blend(values):
        return {name: (3 * own[name] + values[name]) / 4 for name in vocabulary}

    return None, {
        "unit": sorted(unit)[0], "peers": peers, "weights": weights, "vocabulary": vocabulary,
        "named": blend(named), "common": blend(common), "shifted": [blend(item) for item in remapped],
        "focal": own, "latest": later,
    }


def independent(groups):
    history = defaultdict(dict)
    cases, refusals = {}, {}
    for when, batch in sorted(groups.items()):
        for caller, records in batch.items():
            units = {unit for unit, _, _ in records}
            forms = defaultdict(list)
            for _, form, locator in records:
                forms[form].append(list(locator))
            reason, report = produce(history, when, caller, units)
            key = (caller, when.isoformat())
            if reason:
                refusals[key] = reason
                continue

            def loss(probabilities):
                return -math.fsum(math.log(probabilities.get(form, probabilities[None])) for form in forms) / len(forms)

            report["losses"] = {name: loss(report[name]) for name in ("named", "common", "focal")}
            report["losses"]["shifted"] = statistics.fmean(map(loss, report["shifted"]))
            report["target_forms"] = forms
            report["unseen"] = sum(label not in report["focal"] for label in forms)
            cases[key] = report

        for caller, records in batch.items():
            history[caller][when] = ({unit for unit, _, _ in records}, {form for _, form, _ in records})

    return cases, refusals


def choose_interval(values):
    values.sort()

    def quantile(p):
        at = p * (len(values) - 1)
        left, right = math.floor(at), math.ceil(at)
        return values[left] * (right - at) + values[right] * (at - left) if left != right else values[left]

    return [quantile(.025), quantile(.975)]


def daily(cases):
    dates = defaultdict(list)
    for (_, when), case in cases.items():
        dates[when].append(case["losses"])
    return {when: {name: statistics.fmean(row[name] for row in rows) for name in NAMES}
            for when, rows in dates.items()}


def average(days):
    return {name: statistics.fmean(values[name] for values in days) for name in NAMES}


def close(left, right):
    assert abs(left - right) <= EPS, (left, right)


def validate(cases, failures, counts, row_count, primary, audit):
    assert primary["input_rows"] == row_count
    assert +Counter(primary["row_exclusions"]) == +counts
    assert primary["retained_rows"] == row_count - sum(counts.values())
    assert {(row["caller"], row["date"]): row["reason"] for row in audit["refusals"]} == failures
    assert +Counter(primary["case_exclusions"]) == Counter(failures.values())
    assert set(cases) == {(row["caller"], row["date"]) for row in audit["cases"]}
    differing = defaultdict(set)
    for row in audit["cases"]:
        key = row["caller"], row["date"]
        item = cases[key]
        assert tuple(row["unit"]) == item["unit"] and row["peers"] == item["peers"]
        assert [Fraction(value) for value in row["weights"]] == [item["weights"][who] for who in item["peers"]]
        assert row["peer_latest"] == [item["latest"][who].isoformat() for who in item["peers"]]
        assert row["own_latest"] == item["latest"][key[0]].isoformat()
        assert row["vocabulary"] == item["vocabulary"]
        assert row["target_forms"] == item["target_forms"]
        assert row["unseen"] == item["unseen"] and row["labels"] == len(item["target_forms"])
        for name in ("named", "common", "focal"):
            assert list(map(Fraction, row[name])) == list(item[name].values())
        assert [list(map(Fraction, vector)) for vector in row["shifted"]] == [
            list(vector.values()) for vector in item["shifted"]
        ]
        for name in NAMES:
            close(row["losses"][name], item["losses"][name])
        common = item["named"] != item["common"]
        shifted = any(vector != item["named"] for vector in item["shifted"])
        if common:
            differing["common"].add(key)
        if shifted:
            differing["shifted"].add(key)
        assert (row["different_common"], row["different_shifted"]) == (common, shifted)

    coverage = primary["coverage"]
    assert coverage["cases"] == len(cases)
    dates = daily(cases)
    assert len(dates) == coverage["dates"]
    assert coverage["years"] == len({when[:4] for when in dates})
    assert coverage["units"] == len({case["unit"] for case in cases.values()})
    assert coverage["focals"] == len({who for who, _ in cases})
    assert coverage["peers"] == len({who for case in cases.values() for who in case["peers"]})
    assert coverage["peer_slots"] == sum(len(case["peers"]) for case in cases.values())
    assert coverage["unseen"] == sum(case["unseen"] for case in cases.values())
    assert coverage["labels"] == sum(len(case["target_forms"]) for case in cases.values())
    assert coverage["different_common_cases"] == len(differing["common"])
    assert coverage["different_shifted_cases"] == len(differing["shifted"])
    joint = differing["common"] & differing["shifted"]
    assert coverage["jointly_different_cases"] == len(joint)
    assert coverage["jointly_different_dates"] == len({when for _, when in joint})
    for when, losses in dates.items():
        day = primary["by_date"][when]
        targets = [case for (_, d), case in cases.items() if d == when]
        assert day["cases"] == len(targets)
        assert day["labels"] == sum(len(case["target_forms"]) for case in targets)
        assert day["unseen"] == sum(case["unseen"] for case in targets)
        for name in NAMES:
            close(day[name], losses[name])
            if name != "named":
                close(day[f"gain_{name}"], losses[name] - losses["named"])
                assert day["ties_or_misses"][name] == sum(
                    case["losses"][name] - case["losses"]["named"] <= EPS for case in targets
                )
    if not dates:
        assert primary["verdict"] == "INSUFFICIENT_SUPPORT"
        return
    values = average(dates.values())
    for name in NAMES:
        close(primary["scores"][name], values[name])

    years = sorted({when[:4] for when in dates})
    date_sets = {year: [losses for when, losses in dates.items() if when.startswith(year)] for year in years}
    draws = defaultdict(list)
    for resample in product(years, repeat=len(years)):
        values_draw = average([loss for year in resample for loss in date_sets[year]])
        for name in NAMES:
            draws[name].append(values_draw[name])
            if name != "named":
                draws[f"gain_{name}"].append(values_draw[name] - values_draw["named"])
    for name, samples in draws.items():
        for observed, expected in zip(primary["year_intervals"][name], choose_interval(samples)):
            close(observed, expected)

    callers = sorted({who for who, _ in cases})
    fields = {
        "date": lambda key, case: key[1],
        "year": lambda key, case: key[1][:4],
        "unit": lambda key, case: "/".join(case["unit"]),
        "caller": lambda key, case: str(callers.index(key[0]) + 1),
    }
    min_omit = {name: math.inf for name in NAMES[1:]}
    for field, label in fields.items():
        grouped = defaultdict(set)
        for key, case in cases.items():
            grouped[label(key, case)].add(key)
        for value, omitted in grouped.items():
            reported = primary["omissions"][field][value]
            assert reported["removed_cases"] == len(omitted)
            retained = daily({key: case for key, case in cases.items() if key not in omitted})
            assert reported["remaining_dates"] == len(retained)
            if retained:
                vals = average(retained.values())
                for name in NAMES[1:]:
                    gain = vals[name] - vals["named"]
                    close(reported["gains"][name], gain)
                    min_omit[name] = min(gain, min_omit[name])
            else:
                assert reported["gains"] is None
    for name in NAMES[1:]:
        close(primary["scores"][f"gain_{name}"], values[name] - values["named"])
    gates = {"cases": 24, "dates": 12, "years": 4, "units": 3, "focals": 6, "jointly_different_dates": 12}
    enough = all(coverage[name] >= minimum for name, minimum in gates.items())
    supported = values["common"] - values["named"] >= .02 and all(
        values[name] - values["named"] > EPS and primary["year_intervals"][f"gain_{name}"][0] > EPS
        and min_omit[name] > EPS for name in NAMES[1:]
    )
    expected = "INSUFFICIENT_SUPPORT" if not enough else "PASSES_BENCHMARK" if supported else "MISSES_BENCHMARK"
    assert primary["verdict"] == expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    args = parser.parse_args()
    groups, errors, input_rows = reconstruction(args.catalogue)
    cases, refusals = independent(groups)
    with tempfile.TemporaryDirectory() as temporary:
        audit_file = Path(temporary) / "audit.json"
        call = [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")),
                str(args.catalogue), "--audit", str(audit_file)]
        result = subprocess.run(call, check=True, capture_output=True, encoding="utf-8")
        primary = json.loads(result.stdout)
        validate(cases, refusals, errors, input_rows, primary, json.loads(audit_file.read_text(encoding="utf-8")))
    print(f"CHECK PASS | {len(cases)} focal-dates, {primary['coverage']['dates']} dates | {primary['verdict']}")


if __name__ == "__main__":
    main()
