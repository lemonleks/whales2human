"""Frozen T-4161 reconstruction on S02 and the published #4403 time linkage."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import math
from pathlib import Path
import random
import statistics
import subprocess

SOURCE_HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
TIME_HASH = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
TIME_PIN = "f5ee284b2e15b8ffff9a164c50fe8c492341a2d9:experiments/pacific-clock/times.csv"
CLANS = set("FP PALI PO REG RI SH SI".split())
MISSING = {"", "NA", "#N/A", "NAN", "UNK"}
GAPS = [f"ICI{i}" for i in range(1, 31)]
ORDERS = ("catalogue", "stamp")
ARMS = ("template", "catalogue_pooled", "catalogue_clan", "stamp_pooled", "stamp_clan")


def records(blob, sha):
    if hashlib.sha256(blob).hexdigest() != sha:
        raise ValueError(f"Input checksum must be {sha}")
    return [{k: v.strip() for k, v in row.items()} for row in
            csv.DictReader(io.StringIO(blob.decode("utf-8-sig")))]


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def integer(text):
    value = number(text)
    return int(value) if value is not None and value == int(value) else None


def same_id(first, second):
    left = integer(first)
    return first == second or (left is not None and left == integer(second))


def calendar(row):
    try:
        day = date.fromisoformat(row["date"])
    except ValueError:
        return None
    return day if day.isoformat() == row["date"] and day.year == integer(row["year"]) else None


def present(text):
    return text.upper() not in MISSING


def interval_vector(row, size, minimum):
    values = tuple(number(row[key]) for key in GAPS[:size - 1])
    if any(value is None or value < minimum for value in values):
        return None
    return values


def build_blocks(rows):
    parent = {}

    def root(key):
        parent.setdefault(key, key)
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    unresolved = set()
    for row in rows.values():
        repertoire = row["grpvar"]
        day = row["day"]
        if day is None:
            if present(repertoire):
                unresolved.add(("grp", repertoire))
            continue
        if present(repertoire):
            parent[root(("grp", repertoire))] = root(("day", day))
        if present(row["loc"]):
            parent[root(("area", row["loc"], day.year))] = root(("day", day))
    dates = defaultdict(list)
    for day in sorted({r["day"] for r in rows.values()} - {None}):
        dates[root(("day", day))].append(day)
    blocked = {root(key) for key in unresolved}
    return {day: dates[key][0] for key in dates for day in dates[key] if key not in blocked}


def prepare(source, times):
    rows = dict(enumerate(source, 1))
    for row in rows.values():
        row["day"] = calendar(row)
    blocks = build_blocks(rows)
    banned = set()
    seen = set()
    for link in times:
        record = int(link["row"])
        if record not in rows or record in seen:
            raise ValueError(f"Invalid or duplicate time locator {record}")
        seen.add(record)
        stamp = datetime.strptime(link["time"], "%Y-%m-%d %H:%M:%S")
        if stamp.isoformat(sep=" ") != link["time"]:
            raise ValueError(f"Malformed timestamp at {record}")
        row = rows[record]
        if link["gaps"] == "doubled":
            banned.update((stamp.date(), row["day"]))
        if (same_id(link["coda_number"], row["coda_number"]) and
                row["day"] == stamp.date() and link["step_s"] == "1"):
            row["link"] = link
            row["stamp"] = stamp.hour * 3600 + stamp.minute * 60 + stamp.second

    for row in rows.values():
        day = row["day"]
        if day is None or not date(1992, 6, 1) <= day <= date(1993, 4, 30):
            continue
        size = integer(row["nclicks"])
        if size is None or not 3 <= size <= 31:
            continue
        vector = interval_vector(row, size, Decimal(0))
        if vector and all(v > 0 and abs(v / Decimal(".005") - round(v / Decimal(".005")))
                          < Decimal(".000051") / Decimal(".005") for v in vector):
            banned.add(day)

    ordered = defaultdict(list)
    dated_ids = Counter((row["day"], row["grpvar"], row["coda_number"]) for row in rows.values())
    for locator, row in rows.items():
        day = row["day"]
        if day not in blocks:
            row["excluded"] = "date_or_repertoire"
        elif day in banned or not 1985 <= day.year <= 2000:
            row["excluded"] = "out_of_period_or_coarse_day"
        elif not present(row["loc"]) or not present(row["grpvar"]):
            row["excluded"] = "missing_group"
        else:
            group = (day, row["loc"], row["grpvar"])
            row["group"] = group
            row["block"] = blocks[day]
            ordered[group].append(locator)

    neighbors = {}
    stamp_counts = {}
    for group, indices in ordered.items():
        buckets = defaultdict(list)
        for locator in indices:
            stamp = rows[locator].get("stamp")
            if stamp is not None:
                buckets[stamp].append(locator)
        sorted_seconds = sorted(buckets)
        previous_stamp = dict(zip(sorted_seconds[1:], sorted_seconds))
        prior_catalogue = dict(zip(indices[1:], indices))
        group_missing = sum("stamp" not in rows[locator] for locator in indices)
        for stamp, locators in buckets.items():
            stamp_counts[group, stamp] = len(locators)
            prev = previous_stamp.get(stamp)
            if prev is not None and len(locators) == len(buckets[prev]) == 1 and 2 <= stamp - prev <= 10:
                locator = locators[0]
                if locator in prior_catalogue:
                    neighbors[locator] = (prior_catalogue[locator], buckets[prev][0], group_missing)

    for row in (rows[i] for indices in ordered.values() for i in indices):
        stamp = row.get("stamp")
        identifier = row["coda_number"]
        if not present(identifier) or dated_ids[row["day"], row["grpvar"], identifier] != 1:
            row["excluded"] = "missing_or_duplicate_id"
        elif stamp is None or stamp_counts[row["group"], stamp] != 1:
            row["excluded"] = "missing_or_tied_stamp"
        elif row["link"]["gaps"] != "same" or row["link"]["note"]:
            row["excluded"] = "link_flag"
        elif row["clan_name"] not in CLANS or not present(row["coda_type"]):
            row["excluded"] = "clan_or_type"
        else:
            size = integer(row["nclicks"])
            vector = (interval_vector(row, size, Decimal(".015"))
                      if size is not None and 4 <= size <= 10 else None)
            if vector is None or any(present(row[key]) and number(row[key]) != 0 for key in GAPS[size - 1:]):
                row["excluded"] = "intervals_or_count"
            else:
                row["vector"] = vector
                row["log_ici"] = math.log(float(vector[0]))
                row["form"] = (row["coda_type"], size)

    copies = set()
    by_day = defaultdict(list)
    for locator, row in rows.items():
        if "excluded" not in row:
            by_day[row["day"]].append(locator)
    for locators in by_day.values():
        locators.sort(key=lambda i: rows[i]["stamp"])
        for rank, locator in enumerate(locators):
            row = rows[locator]
            for other in locators[rank + 1:]:
                peer = rows[other]
                if peer["stamp"] - row["stamp"] > 2:
                    break
                if len(row["vector"]) == len(peer["vector"]) and all(
                        abs(a - b) <= Decimal(".001") for a, b in zip(row["vector"], peer["vector"])):
                    copies.update((locator, other))
    return rows, neighbors, copies


def library(rows, eligible, held):
    dated = defaultdict(list)
    for locator in eligible:
        row = rows[locator]
        if row["block"] != held:
            dated[row["form"], row["day"], row["block"]].append(row["log_ici"])
    forms = defaultdict(list)
    for (form, day, block), samples in dated.items():
        forms[form].append((block, statistics.median(samples)))
    return {form: statistics.median(median for _, median in values)
            for form, values in forms.items()
            if len(values) >= 3 and len({block for block, _ in values}) >= 2}


def coefficient(terms):
    support = sorted((y / x, abs(x) * weight) for x, y, weight in terms if x != 0)
    cumulative = 0
    halfway = math.fsum(weight for _, weight in support) / 2
    for value, weight in support:
        cumulative += weight
        if cumulative >= halfway:
            return max(-1.0, min(1.0, value))
    return 0.0


def sample(rows, neighbors, excluded):
    eligible = set(rows) - set(excluded)
    cases = {}
    for target, (catalogue, stamp, missing) in neighbors.items():
        if {target, catalogue, stamp} <= eligible and len(
                {rows[locator]["clan_name"] for locator in (target, catalogue, stamp)}) == 1:
            cases[target] = (catalogue, stamp, missing)
    return eligible, cases


def compute(rows, neighbors, copies):
    excluded = {i: row["excluded"] for i, row in rows.items() if "excluded" in row}
    excluded.update(dict.fromkeys(copies, "near_copy"))
    eligible, cases = sample(rows, neighbors, excluded)
    rejected = dict(excluded)
    rejected.update({i: "no_common_predecessors_or_clan" for i in eligible - cases.keys()})
    scored = {}
    folds = {}
    for held in sorted({rows[i]["block"] for i in cases}):
        template = library(rows, eligible, held)
        test = [i for i in cases if rows[i]["block"] == held]
        accepted = {i: tuple(template[rows[j]["form"]] for j in (i, *cases[i][:2]))
                    for i in cases if all(rows[j]["form"] in template for j in (i, *cases[i][:2]))}
        training = [i for i in accepted if rows[i]["block"] != held]
        training_dates = Counter(rows[i]["day"] for i in training)
        by_clan = {clan: [i for i in training if rows[i]["clan_name"] == clan] for clan in sorted(CLANS)}
        coefficients = {}
        for rank, order in enumerate(ORDERS, 1):
            terms = {}
            for i in training:
                predecessor = cases[i][rank - 1]
                y = rows[i]["log_ici"] - accepted[i][0]
                x = rows[predecessor]["log_ici"] - accepted[i][rank]
                terms[i] = (x, y, 1 / training_dates[rows[i]["day"]])
            coefficients[order] = {"pool": coefficient(terms.values())}
            for clan, indices in by_clan.items():
                if (len({rows[i]["day"] for i in indices}) >= 5 and
                        len({rows[i]["block"] for i in indices}) >= 2):
                    coefficients[order][clan] = coefficient(terms[i] for i in indices)
        folds[held.isoformat()] = {
            "test_dates": sorted({row["day"].isoformat() for row in rows.values() if row.get("block") == held}),
            "training_dates": sorted(day.isoformat() for day in training_dates),
            "training_cases": len(training),
            "coefficients": coefficients,
        }
        for i in test:
            row = rows[i]
            clan = row["clan_name"]
            if i not in accepted:
                rejected[i] = "training_form_support"
                continue
            if clan not in coefficients["catalogue"]:
                rejected[i] = "training_clan_support"
                continue
            baseline, *prior_templates = accepted[i]
            prior_cat, prior_stamp, missing = cases[i]
            predictions = {"template": baseline}
            for order, predecessor, prior_template in zip(ORDERS, (prior_cat, prior_stamp), prior_templates):
                x = rows[predecessor]["log_ici"] - prior_template
                for suffix, key in (("pooled", "pool"), ("clan", clan)):
                    predictions[f"{order}_{suffix}"] = baseline + coefficients[order][key] * x
            losses = {arm: abs(row["log_ici"] - value) for arm, value in predictions.items()}
            scored[i] = {
                "day": row["day"].isoformat(), "block": held.isoformat(), "clan": clan,
                "predecessors": [prior_cat, prior_stamp], "observed_gap_s": str(row["vector"][0]),
                "templates": [baseline, *prior_templates], "predictions": predictions, "losses": losses,
                "comparisons": {f"{order}_{pair}": (losses[left] > losses[right]) - (losses[left] < losses[right])
                                for order in ORDERS for pair, left, right in
                                (("pooled_gain", "template", order + "_pooled"),
                                 ("clan_gain", order + "_pooled", order + "_clan"),
                                 ("total_gain", "template", order + "_clan"))},
                "catalogue_displayed_wait_s": row["stamp"] - rows[prior_cat]["stamp"],
                "stamp_displayed_wait_s": row["stamp"] - rows[prior_stamp]["stamp"],
                "untimed_rows_in_group": missing,
            }
    return scored, rejected, folds


def average_losses(records):
    if not records:
        return {}
    return {arm: statistics.mean(row[arm] for row in records) for arm in ARMS}


def differences(losses):
    return {f"{order}_{comparison}": losses[left] - losses[right] for order in ORDERS
            for comparison, left, right in (("pooled_gain", "template", order + "_pooled"),
                                            ("clan_gain", order + "_pooled", order + "_clan"),
                                            ("total_gain", "template", order + "_clan"))}


def aggregate(scored, assign_weights=False):
    grouped = defaultdict(lambda: defaultdict(list))
    for case in scored.values():
        grouped[case["block"]][case["day"]].append(case)
    if assign_weights:
        for days in grouped.values():
            for cases in days.values():
                for case in cases:
                    case["weight"] = 1 / (len(grouped) * len(days) * len(cases))
    block_dates = {}
    for block, days in grouped.items():
        block_dates[block] = {day: average_losses([case["losses"] for case in cases])
                             for day, cases in sorted(days.items())}
    return {block: average_losses(list(days.values())) for block, days in block_dates.items()}, block_dates


def quantile(ordered, probability):
    index = (len(ordered) - 1) * probability
    lo = math.floor(index)
    return ordered[lo] + (index - lo) * (ordered[math.ceil(index)] - ordered[lo])


def summarize(scored):
    blocks, block_dates = aggregate(scored, assign_weights=True)
    days = {row["day"] for row in scored.values()}
    clan_dates = {clan: len({row["day"] for row in scored.values() if row["clan"] == clan})
                  for clan in sorted({row["clan"] for row in scored.values()})}
    counts = Counter(row["block"] for row in scored.values())
    summary = {
        "targets": len(scored), "dates": len(days), "blocks": len(blocks), "clan_dates": clan_dates,
        "counts_by_block": counts, "by_date": {day: losses for dates in block_dates.values() for day, losses in dates.items()},
        "clan_losses": {clan: average_losses(list(aggregate(
            {i: row for i, row in scored.items() if row["clan"] == clan})[0].values())) for clan in clan_dates},
        "order": {
            "same_predecessor": sum(r["predecessors"][0] == r["predecessors"][1] for r in scored.values()),
            "catalogue_tied_stamp": sum(r["catalogue_displayed_wait_s"] == 0 for r in scored.values()),
            "catalogue_later_stamp": sum(r["catalogue_displayed_wait_s"] < 0 for r in scored.values()),
            "catalogue_abs_wait_gt_10": sum(abs(r["catalogue_displayed_wait_s"]) > 10 for r in scored.values()),
            "targets_with_untimed_group_rows": sum(r["untimed_rows_in_group"] > 0 for r in scored.values()),
        },
        "strata": {},
    }
    for agree in (True, False):
        subset = {i: r for i, r in scored.items() if (r["predecessors"][0] == r["predecessors"][1]) == agree}
        means = average_losses(list(aggregate(subset)[0].values()))
        summary["strata"]["agree" if agree else "disagree"] = {"targets": len(subset), "losses": means}
    if not blocks:
        summary["verdict"] = dict.fromkeys(ORDERS, "inconclusive coverage")
        return summary

    keys = sorted(blocks, key=lambda key: min(block_dates[key]))
    losses = average_losses(list(blocks.values()))
    point = differences(losses)
    gain_keys = list(point)
    block_gains = [differences(blocks[key]) for key in keys]
    generator = random.Random(20261231)
    draws = {key: [] for key in gain_keys}
    for _ in range(10000):
        sample = [block_gains[generator.randrange(len(keys))] for _ in keys]
        for key in gain_keys:
            draws[key].append(statistics.mean(block[key] for block in sample))
    intervals = {key: [quantile(sorted(values), p) for p in (.0125, .9875)] for key, values in draws.items()}
    omissions = {key: differences(average_losses([loss for block, loss in blocks.items() if block != key]))
                 for key in keys} if len(keys) > 1 else {}
    busiest = min(keys, key=lambda key: (-counts[key], min(block_dates[key])))
    coverage = len(days) >= 12 and len(keys) >= 6 and sum(n >= 5 for n in clan_dates.values()) >= 2

    verdicts = {}
    for order in ORDERS:
        pooled = order + "_pooled_gain"
        clan = order + "_clan_gain"
        total = order + "_total_gain"
        if not coverage:
            verdicts[order] = "inconclusive coverage"
            continue
        omitted = omissions[busiest]
        if all(point[key] >= .02 and intervals[key][0] > 0 and omitted[key] >= .02 for key in (clan, total)):
            verdicts[order] = "useful clan correction"
        elif all(intervals[key][1] < .02 and omitted[key] < .02 for key in (pooled, total)):
            verdicts[order] = "type template accounts for neighbor gains"
        elif intervals[clan][1] < .02 and omitted[clan] < .02:
            verdicts[order] = "clan addition below margin"
        else:
            verdicts[order] = "unresolved"
    summary.update(losses=losses, gains=point, intervals=intervals, omissions=omissions, busiest=busiest,
                   order_gain_difference={gain: point[f"catalogue_{gain}"] - point[f"stamp_{gain}"]
                                          for gain in ("pooled_gain", "clan_gain", "total_gain")},
                   verdict=verdicts)
    return summary


def run(source, time):
    rows, neighbors, copies = prepare(records(source, SOURCE_HASH), records(time, TIME_HASH))
    output = {}
    for name, omitted in (("primary", copies), ("retain_copies", set())):
        scored, rejected, folds = compute(rows, neighbors, omitted)
        summary = summarize(scored)
        summary["exclusions"] = Counter(rejected.values())
        output[name] = {"cases": scored, "exclusions": rejected, "folds": folds, "summary": summary}
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    time = subprocess.check_output(["git", "show", TIME_PIN], cwd=root)
    output = run(args.source.read_bytes(), time)
    args.audit.write_text(json.dumps(output, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, result in output.items():
        summary = result["summary"]
        print(f"{name}: {summary['targets']} targets, {summary['dates']} dates, {summary['blocks']} blocks")
        for order in ORDERS:
            loss = summary.get("losses", {})
            if loss:
                gains = summary["gains"]
                print(f"{order}: template={loss['template']:.5f} pooled={loss[order + '_pooled']:.5f} "
                      f"clan={loss[order + '_clan']:.5f}; clan gain={gains[order + '_clan_gain']:+.5f}")
            print(f"{order}: {summary['verdict'][order]}")


if __name__ == "__main__":
    main()
