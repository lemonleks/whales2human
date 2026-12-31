"""Score the frozen T-4531 within-form forecast on the reused catalogue."""

import argparse
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from statistics import mean

SOURCE_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LINK_BLOB = "e53c56648399f475e24362a5442157bb6596e90f"
FORMS = ("1+1+3", "5R1")
RIVALS = ("own", "equal", "rotated")
ROW_FLOW = ("key", "linked", "date", "id", "labels", "count", "gaps", "fingerprint", "retained")
CASE_FLOW = ("focal_history", "focal_labels", "target_labels", "peers", "overlap", "equal_weights", "scored")


def integer(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def read_catalogue(path):
    links = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    data = links.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != LINK_BLOB:
        raise ValueError("Unexpected repeated-view link table")
    blocked = {
        int(row[column])
        for row in csv.DictReader(data.decode("utf-8").splitlines())
        if row["table"] == "DominicaCodas"
        for column in ("line", "other_line")
    }
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Unexpected catalogue")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = Counter(integer(row["codaNUM2018"]) for row in rows)
    flow = dict.fromkeys(ROW_FLOW, 0)
    accepted = []
    reject = {"", "0", "unknown", "na", "nan"}
    for line, row in enumerate(rows, 2):
        key = integer(row["codaNUM2018"])
        if key is None or not 1 <= key <= 4930 or keys[key] != 1:
            flow["key"] += 1
            continue
        if line in blocked:
            flow["linked"] += 1
            continue
        try:
            raw_date = row["Date"].strip().replace("-", "/")
            if not re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}", raw_date):
                raise ValueError
            day = datetime.strptime(raw_date, "%d/%m/%Y").date()
            if not 2005 <= day.year <= 2012:
                raise ValueError
        except ValueError:
            flow["date"] += 1
            continue
        caller = row["IDN"].strip()
        if not re.fullmatch(r"[0-9]{4}", caller) or caller in {"0000", "9999"}:
            flow["id"] += 1
            continue
        clan, unit, form = (row[field].strip() for field in ("Clan", "Unit", "CodaType"))
        if reject.intersection(value.lower() for value in (clan, unit, form)) or "NOISE" in form.upper():
            flow["labels"] += 1
            continue
        count = integer(row["nClicks"])
        if count is None or not 3 <= count <= 10:
            flow["count"] += 1
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, count))
            if not all(gap.is_finite() and gap >= Decimal("0.015") for gap in gaps):
                raise ValueError
        except (InvalidOperation, TypeError, ValueError):
            flow["gaps"] += 1
            continue
        accepted.append((line, key, caller, (clan, unit), form, (day, count, gaps)))
    frequencies = Counter(row[-1] for row in accepted)
    records = [row for row in accepted if frequencies[row[-1]] == 1]
    flow["retained"] = len(records)
    flow["fingerprint"] = len(accepted) - len(records)
    return records, flow


def histories(records):
    labels = defaultdict(lambda: defaultdict(set))
    marks = defaultdict(list)
    for line, key, caller, identity, form, (day, count, gaps) in records:
        labels[caller][day].add(identity)
        if count == 5 and form in FORMS:
            ratio = (gaps[0] + gaps[1]) / (gaps[2] + gaps[3])
            marks[caller, form, day].append((line, key, math.log(float(ratio))))
    profiles = defaultdict(dict)
    for (caller, form, day), values in marks.items():
        if len(values) >= 2:
            profiles[caller, form][day] = {
                "mean": mean(value for _, _, value in values),
                "rows": values,
            }
    return labels, profiles


def prior(daily, cutoff):
    return {day: value for day, value in daily.items() if day < cutoff}


def candidate(caller, form, day, labels, profiles):
    focal_labels = prior(labels[caller], day)
    focal_forms = prior(profiles[caller, form], day)
    if len(focal_labels) < 2 or not focal_forms:
        return "focal_history", {}
    groups = set().union(*focal_labels.values())
    if len(groups) != 1:
        return "focal_labels", {}
    if labels[caller][day] != groups:
        return "target_labels", {}
    peers = []
    for peer in sorted(set(labels) - {caller}):
        peer_forms = prior(profiles.get((peer, form), {}), day)
        if len(peer_forms) < 2:
            continue
        peer_labels = prior(labels[peer], day)
        if set().union(*peer_labels.values()) != groups:
            continue
        latest = max(peer_forms)
        deviation = peer_forms[latest]["mean"] - mean(
            profile["mean"] for d, profile in peer_forms.items() if d != latest
        )
        peers.append({
            "caller": peer,
            "n": len(peer_labels),
            "c": len(peer_labels.keys() & focal_labels.keys()),
            "deviation": deviation,
            "profile_dates": sorted(peer_forms),
        })
    if len(peers) < 2:
        return "peers", {}
    if not any(peer["c"] for peer in peers):
        return "overlap", {}
    weights = [Fraction(1 + peer["c"], 2 + peer["n"]) for peer in peers]
    if len(set(weights)) < 2:
        return "equal_weights", {}
    latest = max(focal_forms)
    return "scored", {
        "unit": next(iter(groups)),
        "latest": latest,
        "own": focal_forms[latest]["mean"],
        "peers": peers,
        "weights": weights,
    }


def predictions(details):
    own = details["own"]
    deviations = [peer["deviation"] for peer in details["peers"]]
    weights = details["weights"]
    total = float(sum(weights))
    weighted = []
    for shift in range(len(weights)):
        rotated = weights[shift:] + weights[:shift]
        step = math.fsum(float(w) * deviation for w, deviation in zip(rotated, deviations)) / total
        weighted.append(own + step / 2)
    return {
        "own": [own],
        "equal": [own + mean(deviations) / 2],
        "named": weighted[:1],
        "rotated": weighted[1:],
    }


def cases(records):
    labels, profiles = histories(records)
    results = []
    abstentions = []
    flow = dict.fromkeys(CASE_FLOW, 0)
    for (caller, form), daily in sorted(profiles.items()):
        for day, profile in sorted(daily.items()):
            status, details = candidate(caller, form, day, labels, profiles)
            flow[status] += 1
            if status != "scored":
                abstentions.append((caller, form, day, status, profile["rows"]))
                continue
            forecasts = predictions(details)
            observed = profile["mean"]
            losses = {model: mean(abs(prediction - observed) for prediction in values)
                      for model, values in forecasts.items()}
            for peer in details["peers"]:
                peer["profiles"] = {
                    d.isoformat(): profiles[peer["caller"], form][d]
                    for d in peer["profile_dates"]
                }
            results.append({
                "caller": caller, "form": form, "day": day, **details,
                "own_profile": profiles[caller, form][details["latest"]],
                "target": profile, "forecasts": forecasts, "losses": losses,
            })
    return results, abstentions, flow


def date_losses(results):
    by_caller = defaultdict(list)
    for case in results:
        by_caller[case["day"], case["caller"]].append(case["losses"])
    by_date = defaultdict(list)
    for (day, _), values in by_caller.items():
        by_date[day].append({m: mean(loss[m] for loss in values) for m in values[0]})
    return {day: {m: mean(loss[m] for loss in values) for m in values[0]}
            for day, values in sorted(by_date.items())}


def gains(losses):
    return {m: losses[m] - losses["named"] for m in RIVALS}


def pooled(daily):
    if not daily:
        return None
    return {m: mean(values[m] for values in daily.values()) for m in next(iter(daily.values()))}


def bootstrap(daily):
    if not daily:
        return None
    year_totals = defaultdict(lambda: [0, dict.fromkeys(RIVALS, 0.0)])
    for day, losses in daily.items():
        year_totals[day.year][0] += 1
        for model, gain in gains(losses).items():
            year_totals[day.year][1][model] += gain
    years = [year_totals[year] for year in sorted(year_totals)]
    generator = random.Random(453142)
    draws = {m: [] for m in RIVALS}
    for _ in range(10_000):
        blocks = [years[generator.randrange(len(years))] for _ in years]
        count = sum(n for n, _ in blocks)
        for model in RIVALS:
            draws[model].append(math.fsum(totals[model] for _, totals in blocks) / count)

    def quantile(values, p):
        index = (len(values) - 1) * p
        lower, upper = math.floor(index), math.ceil(index)
        share = index - lower
        return (1 - share) * values[lower] + share * values[upper]

    return {m: [quantile(sorted(v), p) for p in (0.025, 0.975)] for m, v in draws.items()}


def summarize(results, row_flow, case_flow):
    daily = date_losses(results)
    losses = pooled(daily)
    intervals = bootstrap(daily)
    contrasts = gains(losses) if losses else None
    units = Counter("/".join(case["unit"]) for case in results)
    years = Counter(case["day"].year for case in results)
    callers = {case["caller"] for case in results}

    def omissions(key):
        estimates = {}
        for dropped in sorted({key(case) for case in results}):
            remaining = pooled(date_losses([case for case in results if key(case) != dropped]))
            estimates[str(dropped)] = gains(remaining) if remaining else None
        return estimates

    influence = {
        "year": omissions(lambda case: case["day"].year),
        "date": omissions(lambda case: case["day"].isoformat()),
        "unit": omissions(lambda case: "/".join(case["unit"])),
        "caller": omissions(lambda case: case["caller"]),
    }
    ranges = {}
    for grouping, omitted in influence.items():
        ranges[grouping] = {
            m: [min(values), max(values)] if values else None
            for m in RIVALS
            for values in [[item[m] for item in omitted.values() if item is not None]]
        }
    coverage = len(daily) >= 12 and len(callers) >= 8 and len(units) >= 3 and len(years) >= 4
    verdict = "UNDER_SUPPORTED"
    if coverage:
        passed = (contrasts["equal"] >= 0.01
                  and all(contrast > 0 for contrast in contrasts.values())
                  and all(bounds[0] > 0 for bounds in intervals.values())
                  and all(drop is not None and all(value > 0 for value in drop.values())
                          for grouping in ("year", "unit") for drop in influence[grouping].values()))
        verdict = "PASSES_BENCHMARK" if passed else "FAILS_BENCHMARK"
    per_form = {}
    for form in FORMS:
        subset = [case for case in results if case["form"] == form]
        form_daily = date_losses(subset)
        form_losses = pooled(form_daily)
        per_form[form] = {"cells": len(subset), "dates": len(form_daily),
                          "gains": gains(form_losses) if form_losses else None}
    adverse = {
        m: {"dates": [day.isoformat() for day, values in daily.items() if gains(values)[m] <= 0],
            "cells": sum(gains(case["losses"])[m] <= 0 for case in results)}
        for m in RIVALS
    }
    return {
        "verdict": verdict, "rowing": row_flow, "eligibility": case_flow,
        "coverage": {"cells": len(results), "dates": len(daily), "callers": len(callers),
                     "units": dict(sorted(units.items())), "years": dict(sorted(years.items())),
                     "largest_unit": min(units, key=lambda key: (-units[key], key), default=None),
                     "largest_year": min(years, key=lambda key: (-years[key], key), default=None)},
        "losses": losses, "gains": contrasts, "year_intervals": intervals,
        "forms": per_form, "adverse_or_tied": adverse,
        "dates": {day.isoformat(): gains(values) for day, values in daily.items()},
        "omission_ranges": ranges,
        "unit_and_year_omissions": {group: influence[group] for group in ("unit", "year")},
    }


def encode(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("--private-cases", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    records, flow = read_catalogue(args.catalogue)
    results, abstentions, eligibility = cases(records)
    result = summarize(results, flow, eligibility)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8", newline="\n")
    print(rendered, end="")
    if args.private_cases:
        args.private_cases.write_text(
            json.dumps({"scored": results, "abstentions": abstentions},
                       default=encode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )


if __name__ == "__main__":
    main()
