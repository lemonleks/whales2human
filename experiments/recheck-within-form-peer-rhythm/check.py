"""Independently rebuild the catalogue, issue forecasts day by day and verify score.py."""

import argparse
import csv
import hashlib
import io
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from itertools import groupby
from pathlib import Path

FORMS = ("1+1+3", "5R1")
MODELS = ("own", "equal", "named", "rotated")
RIVALS = ("own", "equal", "rotated")


def avg(numbers):
    values = list(numbers)
    return math.fsum(values) / len(values)


def number(value):
    try:
        return int(value)
    except ValueError:
        return None


def catalogue(path):
    sibling = Path(__file__).parent.parent.parent / "tools" / "coda-pairs.csv"
    links = sibling.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha1(b"blob %d\x00" % len(links) + links).hexdigest() == "e53c56648399f475e24362a5442157bb6596e90f"
    omit = set()
    for rec in csv.DictReader(io.StringIO(links.decode("utf-8"))):
        if rec["table"] == "DominicaCodas":
            omit.update((int(rec["line"]), int(rec["other_line"])))
    catalogue_bytes = path.read_bytes()
    assert hashlib.sha256(catalogue_bytes).hexdigest() == "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    source = list(csv.DictReader(io.StringIO(catalogue_bytes.decode("utf-8-sig"))))
    counts = Counter(number(r["codaNUM2018"]) for r in source)
    flow = dict.fromkeys(("key", "linked", "date", "id", "labels", "count",
                          "gaps", "fingerprint", "retained"), 0)
    eligible = []
    fingerprint_count = Counter()
    for line, item in enumerate(source, start=2):
        key = number(item["codaNUM2018"])
        if key not in range(1, 4931) or counts[key] != 1:
            flow["key"] += 1
            continue
        if line in omit:
            flow["linked"] += 1
            continue
        match = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{4})",
                             item["Date"].strip().replace("-", "/"))
        try:
            if not match:
                raise ValueError
            daynum, month, year = map(int, match.groups())
            when = date(year, month, daynum)
            if year not in range(2005, 2013):
                raise ValueError
        except ValueError:
            flow["date"] += 1
            continue
        owner = item["IDN"].strip()
        if len(owner) != 4 or any(c not in "0123456789" for c in owner) or owner in ("0000", "9999"):
            flow["id"] += 1
            continue
        clan = item["Clan"].strip()
        unit = item["Unit"].strip()
        form = item["CodaType"].strip()
        if any(s.lower() in ("", "unknown", "na", "nan", "0") for s in (clan, unit, form)) or "noise" in form.lower():
            flow["labels"] += 1
            continue
        size = number(item["nClicks"])
        if size not in range(3, 11):
            flow["count"] += 1
            continue
        try:
            gaps = tuple(Fraction(item[f"ICI{i}"]) for i in range(1, size))
            if min(gaps) < Fraction(3, 200):
                raise ValueError
        except (ValueError, ZeroDivisionError):
            flow["gaps"] += 1
            continue
        stamp = when.isoformat()
        mark = (stamp, size, gaps)
        fingerprint_count[mark] += 1
        eligible.append((stamp, owner, clan + "/" + unit, form, size, gaps, line, key))
    days = defaultdict(list)
    for stamp, owner, unit, form, size, gaps, line, key in eligible:
        if fingerprint_count[stamp, size, gaps] != 1:
            flow["fingerprint"] += 1
        else:
            timing = None
            if size == 5 and form in FORMS:
                timing = math.log(float((gaps[0] + gaps[1]) / (gaps[2] + gaps[3])))
            days[stamp].append((owner, unit, form if timing is not None else None, timing, line, key))
            flow["retained"] += 1
    return days, flow


def replicate(days):
    old_days = defaultdict(set)
    old_units = defaultdict(set)
    old_profiles = defaultdict(list)
    predictions = {}
    omissions = {}
    peer_rosters = {}
    profile_marks = {}
    eligible_counts = dict.fromkeys(("focal_history", "focal_labels", "target_labels", "peers",
                                     "overlap", "equal_weights", "scored"), 0)
    for stamp, events in sorted(days.items()):
        day_labels = defaultdict(set)
        day_marks = defaultdict(list)
        for caller, unit, form, value, line, key in events:
            day_labels[caller].add(unit)
            if form is not None:
                day_marks[caller, form].append((value, line, key))
        profiles = {pair: avg(value for value, _, _ in marks)
                    for pair, marks in day_marks.items() if len(marks) >= 2}
        for (caller, form), target in profiles.items():
            ident = (caller, form, stamp)
            focal_history = old_profiles[caller, form]
            profile_marks[ident] = {line for _, line, _ in day_marks[caller, form]}
            if len(old_days[caller]) < 2 or not focal_history:
                omissions[ident] = "focal_history"
                continue
            if len(old_units[caller]) != 1:
                omissions[ident] = "focal_labels"
                continue
            if day_labels[caller] != old_units[caller]:
                omissions[ident] = "target_labels"
                continue
            cohort = []
            for peer in sorted(old_days):
                prior = old_profiles[peer, form]
                if (peer != caller and len(prior) > 1 and old_units[peer] == old_units[caller]):
                    n = len(old_days[peer])
                    c = sum(when in old_days[caller] for when in old_days[peer])
                    step = prior[-1][1] - avg(value for _, value in prior[:-1])
                    cohort.append((peer, c, n, Fraction(c + 1, n + 2), step,
                                   [when for when, _ in prior]))
            if len(cohort) < 2:
                omissions[ident] = "peers"
                continue
            if max(row[1] for row in cohort) == 0:
                omissions[ident] = "overlap"
                continue
            if len({row[3] for row in cohort}) <= 1:
                omissions[ident] = "equal_weights"
                continue
            own = focal_history[-1][1]
            weights = [peer[3] for peer in cohort]
            steps = [peer[4] for peer in cohort]
            total = sum(weights)
            blended = [own + math.fsum(step * float(weights[(i + shift) % len(weights)] / total)
                                       for i, step in enumerate(steps)) * 0.5
                       for shift in range(len(steps))]
            prediction = {"own": [own], "named": [blended[0]], "rotated": blended[1:],
                          "equal": [own + avg(steps) * 0.5]}
            unit = next(iter(old_units[caller]))
            predictions[ident] = (unit, target, prediction, focal_history[-1][0])
            peer_rosters[ident] = cohort
        for caller, units in day_labels.items():
            old_days[caller].add(stamp)
            old_units[caller].update(units)
        for pair, profile in profiles.items():
            old_profiles[pair].append((stamp, profile))
    for reason in omissions.values():
        eligible_counts[reason] += 1
    eligible_counts["scored"] = len(predictions)
    return predictions, omissions, peer_rosters, profile_marks, eligible_counts


def losses_for(results):
    cells = {}
    for ident, (_, target, forecasts, _) in results.items():
        cells[ident] = [avg(abs(value - target) for value in forecasts[m]) for m in MODELS]
    return cells


def daily_means(cells):
    ordered = sorted(cells, key=lambda key: (key[2], key[0], key[1]))
    by_day = {}
    for when, group in groupby(ordered, key=lambda key: key[2]):
        callers = []
        for _, sources in groupby(group, key=lambda key: key[0]):
            callers.append([avg(values) for values in zip(*(cells[key] for key in sources))])
        by_day[when] = dict(zip(MODELS, (avg(values) for values in zip(*callers))))
    return by_day


def raw_means(daily):
    if not daily:
        return None
    return {m: avg(entries[m] for entries in daily.values()) for m in MODELS}


def differences(losses):
    return {m: losses[m] - losses["named"] for m in RIVALS} if losses else None


def uncertainty(daily):
    if not daily:
        return None
    year_groups = defaultdict(list)
    for when in sorted(daily):
        year_groups[when[:4]].append(differences(daily[when]))
    years = sorted(year_groups)
    rng = random.Random(453142)
    samples = defaultdict(list)
    for _ in range(10_000):
        sample = [result for index in (rng.randrange(len(years)) for _ in years)
                  for result in year_groups[years[index]]]
        for m in RIVALS:
            samples[m].append(avg(row[m] for row in sample))
    intervals = {}
    for model, values in samples.items():
        ordered = sorted(values)
        bounds = []
        for percent in (0.025, 0.975):
            index, weight = divmod((len(values) - 1) * percent, 1)
            low = int(index)
            bounds.append(ordered[low] + weight * (ordered[low + 1] - ordered[low]))
        intervals[model] = bounds
    return intervals


def nested_error(expected, observed):
    if isinstance(expected, dict):
        assert observed.keys() == expected.keys(), (expected.keys(), observed.keys())
        return max((nested_error(value, observed[key]) for key, value in expected.items()), default=0)
    if isinstance(expected, (list, tuple)):
        assert len(expected) == len(observed), (expected, observed)
        return max((nested_error(a, b) for a, b in zip(expected, observed)), default=0)
    if isinstance(expected, float):
        error = abs(expected - observed)
        assert error < 1e-12, (expected, observed)
        return error
    assert expected == observed, (expected, observed)
    return 0


def verify(rows, recorded, row_flow, cases):
    results, rejected, cohorts, profiles, case_flow = rows
    errors = [nested_error(row_flow, recorded["rowing"]), nested_error(case_flow, recorded["eligibility"])]
    assert {tuple(row[:3]): row[3] for row in cases["abstentions"]} == rejected
    assert set(results) == {(row["caller"], row["form"], row["day"]) for row in cases["scored"]}
    cells = losses_for(results)
    for actual in cases["scored"]:
        ident = (actual["caller"], actual["form"], actual["day"])
        unit, target, forecasts, origin = results[ident]
        expected_peers = cohorts[ident]
        assert unit == "/".join(actual["unit"])
        assert origin == actual["latest"]
        assert profiles[ident] == {line for line, _, _ in actual["target"]["rows"]}
        errors.append(nested_error(target, actual["target"]["mean"]))
        errors.append(nested_error(forecasts, actual["forecasts"]))
        errors.append(nested_error(dict(zip(MODELS, cells[ident])), actual["losses"]))
        assert [str(row[3]) for row in expected_peers] == actual["weights"]
        assert len(expected_peers) == len(actual["peers"])
        for (caller, c, n, _, step, days), peer in zip(expected_peers, actual["peers"]):
            errors.append(nested_error([caller, c, n, step, days],
                                       [peer["caller"], peer["c"], peer["n"], peer["deviation"], peer["profile_dates"]]))
    daily = daily_means(cells)
    pooled = raw_means(daily)
    contrasts = differences(pooled)
    intervals = uncertainty(daily)
    errors.append(nested_error(pooled, recorded["losses"]))
    errors.append(nested_error(contrasts, recorded["gains"]))
    errors.append(nested_error(intervals, recorded["year_intervals"]))
    errors.append(nested_error({when: differences(loss) for when, loss in daily.items()}, recorded["dates"]))
    for form in FORMS:
        subset = {key: value for key, value in cells.items() if key[1] == form}
        per_form = daily_means(subset)
        errors.append(nested_error({"cells": len(subset), "dates": len(per_form),
                                    "gains": differences(raw_means(per_form))}, recorded["forms"][form]))
    for model in RIVALS:
        adverse = {"cells": sum(values[MODELS.index(model)] <= values[MODELS.index("named")]
                                for values in cells.values()),
                   "dates": [when for when, losses in daily.items() if differences(losses)[model] <= 0]}
        errors.append(nested_error(adverse, recorded["adverse_or_tied"][model]))
    unit_counts = Counter(result[0] for result in results.values())
    years = Counter(ident[2][:4] for ident in results)
    callers = {ident[0] for ident in results}
    coverage = {"cells": len(cells), "dates": len(daily), "callers": len(callers),
                "units": dict(unit_counts), "years": dict(years),
                "largest_unit": min(unit_counts, key=lambda k: (-unit_counts[k], k), default=None),
                "largest_year": int(min(years, key=lambda k: (-years[k], k))) if years else None}
    errors.append(nested_error(coverage, recorded["coverage"]))
    omits = {}
    for name, key in {"caller": lambda ident: ident[0], "date": lambda ident: ident[2],
                      "year": lambda ident: ident[2][:4], "unit": lambda ident: results[ident][0]}.items():
        all_gains = {}
        for excluded in {key(ident) for ident in cells}:
            retained = {ident: value for ident, value in cells.items() if key(ident) != excluded}
            all_gains[excluded] = differences(raw_means(daily_means(retained)))
        if name in ("year", "unit"):
            errors.append(nested_error(all_gains, recorded["unit_and_year_omissions"][name]))
            omits.update({(name, item): value for item, value in all_gains.items()})
        for model in RIVALS:
            projected = [comparison[model] for comparison in all_gains.values() if comparison]
            bounds = [min(projected), max(projected)] if projected else None
            errors.append(nested_error(bounds, recorded["omission_ranges"][name][model]))
    verdict = "UNDER_SUPPORTED"
    if len(daily) >= 12 and len(callers) >= 8 and len(unit_counts) >= 3 and len(years) >= 4:
        verdict = "FAILS_BENCHMARK"
        if (contrasts["equal"] >= 0.01 and min(contrasts.values()) > 0
                and min(bounds[0] for bounds in intervals.values()) > 0
                and all(value and min(value.values()) > 0 for value in omits.values())):
            verdict = "PASSES_BENCHMARK"
    assert verdict == recorded["verdict"]
    return max(errors, default=0)


def synthetic_cases():
    def marks(caller, value, unit="EC1/A"):
        return [(caller, unit, "5R1", value, 1, 1), (caller, unit, "5R1", value, 2, 2)]

    earlier = {
        "2008-01-01": marks("F", 0.0) + marks("A", 0.0) + marks("B", 0.0),
        "2008-01-02": marks("F", 0.0) + marks("A", 2.0),
        "2008-01-03": marks("B", 0.0),
    }
    target_day = "2008-01-04"
    key = ("F", "5R1", target_day)
    with_target = {**earlier, target_day: marks("F", 0.6)}
    case = replicate(with_target)[0][key]
    assert case[2]["named"] != case[2]["rotated"]
    assert case[2]["named"] == [0.6]
    altered = {**with_target, target_day: marks("F", 0.6) + marks("A", -101.0, "EC1/B"),
               "2008-01-05": marks("F", 200.0) + marks("B", 275.0, "EC1/B")}
    assert replicate(altered)[0][key] == case
    same_step = {**with_target, "2008-01-03": marks("B", 2.0)}
    forecasts = replicate(same_step)[0][key][2]
    assert forecasts["named"] == forecasts["rotated"] == forecasts["equal"] == [1.0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    args = parser.parse_args()
    synthetic_cases()
    days, row_flow = catalogue(args.catalogue)
    expected = replicate(days)
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as scratch:
        private = Path(scratch) / "case-check.json"
        completed = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")),
             str(args.catalogue), "--private-cases", str(private)],
            check=True, capture_output=True, text=True, encoding="utf-8",
        )
        actual = json.loads(completed.stdout)
        cases = json.loads(private.read_text(encoding="utf-8"))
    error = verify(expected, actual, row_flow, cases)
    cover = actual["coverage"]
    print(f"CHECK PASS | {cover['cells']} caller-form-days | {cover['dates']} dates | "
          f"{actual['verdict']} | max_abs_difference={error:.3g}")
    print("Synthetic weighting agreement, disagreement and date cutoff passed.")


if __name__ == "__main__":
    main()
