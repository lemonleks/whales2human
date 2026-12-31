"""Independently recount S23 windows from sorted slices and check the case ledger."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from math import fsum, isclose, log2
from pathlib import Path


DIGEST = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS"}
INTERVENTION = ACTIVE | {"Control approach", "Killer whale sound PB", "Noise control PB"}
BASELINE = "Baseline"
YEARS = ("2005", "2008", "2009", "2010")
VECTORS = ("active_rate", "baseline_rate", "active_bits", "baseline_bits",
           "total", "hazard", "residual", "mix_low", "mix_high")


def decimal_value(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S23 digest mismatch")
    grouped = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source)
        names = next(rows)
        indices = [names.index(field) for field in ("tagid", "sfromtot", "experiment", "state", "depth")]
        for row in rows:
            tag, elapsed, regime, state, depth = (row[index].strip() for index in indices)
            seconds = Decimal(elapsed)
            rounded = round(seconds)
            if abs(seconds - rounded) > Decimal("0.01") or rounded % 60:
                raise ValueError("Mistimed source row")
            grouped[tag].append((rounded // 60, regime, decimal_value(state), decimal_value(depth)))
    expected = """sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a
                  sw09_142a sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a""".split()
    if sorted(grouped) != sorted(expected):
        raise ValueError("Unexpected tag set")
    for rows in grouped.values():
        rows.sort(key=lambda row: row[0])
        if len({row[0] for row in rows}) != len(rows):
            raise ValueError("Duplicate source row")
    return grouped


def recount_windows(grouped, persistent):
    excluded = {}
    eligible = []
    for tag, rows in grouped.items():
        year = "20" + tag[2:4]
        first = next((i for i, (_, label, _, _) in enumerate(rows) if label in INTERVENTION),
                     len(rows))
        for index, (minute, label, origin, _) in enumerate(rows):
            key = f"{tag}/{minute}"
            if label != BASELINE and label not in ACTIVE:
                excluded[key] = {"status": "other_regime"}
                continue
            arm = "baseline" if label == BASELINE else "active"
            end = index + 1 + persistent
            window = rows[max(index - 4, 0):end + 1]
            reason = None
            if index < 4 or len(window) != 6 + persistent or window[-1][0] - window[0][0] != 5 + persistent:
                reason = "coverage_or_regime"
            elif any(row[1] != label for row in window):
                reason = "coverage_or_regime"
            elif label == BASELINE and end >= first:
                reason = "baseline_after_intervention"
            elif any(row[2] not in (1, 2, 3, 4, 5, 6) for row in window):
                reason = "invalid_state"
            else:
                depths = [row[3] for row in window[:5]]
                if any(depth is None or depth < 0 for depth in depths):
                    reason = "invalid_depth"
            if reason:
                excluded[key] = {"status": reason, "arm": arm}
                continue
            middle = sorted(depths)[2]
            depth_band = sum(middle >= edge for edge in (100, 500))
            change = depths[4] - depths[0]
            pace_band = int(change > 40) - int(change < -40)
            destination = window[5][2]
            outcome = 0 if destination == origin or (persistent and destination != window[6][2]) else int(destination)
            eligible.append((year, tag, key, arm, (int(origin), depth_band, pace_band), outcome))
    return excluded, eligible


def average(results):
    return ({name: fsum(row[name] for row in results) / len(results) for name in VECTORS}
            if results else {})


def check_total(expected, actual, label):
    if isinstance(expected, dict):
        if set(expected) != set(actual):
            raise ValueError(f"{label}: fields disagree")
        for key in expected:
            check_total(expected[key], actual[key], f"{label}/{key}")
    elif isinstance(expected, float):
        if not isclose(expected, actual, abs_tol=1e-12):
            raise ValueError(f"{label}: {expected} != {actual}")
    elif expected != actual:
        raise ValueError(f"{label}: {expected} != {actual}")


def recount(grouped, persistent, actual):
    absent, rows = recount_windows(grouped, persistent)
    cases = dict(absent)
    campaigns = {}
    for year in YEARS:
        support = Counter((tag, cell, arm) for group, tag, _, arm, cell, _ in rows if group == year)
        observed = defaultdict(Counter)
        for group, _, _, arm, cell, outcome in rows:
            if group != year and arm == "baseline" and outcome:
                observed[cell][outcome] += 1
        counts = Counter()
        tags = defaultdict(lambda: defaultdict(list))
        tag_size = Counter()
        for group, tag, key, arm, cell, outcome in rows:
            if group != year:
                continue
            active_n, baseline_n = (support[tag, cell, a] for a in ("active", "baseline"))
            frequencies = observed[cell]
            status = "matched"
            if not active_n or not baseline_n:
                status = "no_same_tag_match"
            elif not frequencies:
                status = "no_training_change"
            counts[f"eligible_{arm}"] += 1
            counts[f"{status}_{arm}"] += 1
            case = {"arm": arm, "status": status, "cell": list(cell), "destination": outcome}
            cases[key] = case
            if status != "matched":
                continue
            counts[f"matched_changes_{arm}"] += int(bool(outcome))
            labels = [state for state in range(1, 7) if state != cell[0]]
            mass = sum(frequencies.values()) + len(labels)
            surprises = {state: log2(mass) - log2(frequencies[state] + 1) for state in labels}
            reference = fsum(surprises[state] * (frequencies[state] + 1) for state in labels) / mass
            score = surprises[outcome] if outcome else 0.0
            change = int(bool(outcome))
            case.update(score=score, entropy=reference, excess=score - change * reference)
            if arm == "active":
                tag_size[tag] += 1
                factor = 1
            else:
                factor = -active_n / baseline_n
            fields = tags[tag]
            fields[f"{arm}_rate"].append(change * abs(factor))
            fields[f"{arm}_bits"].append(score * abs(factor))
            fields["total"].append(factor * score)
            fields["hazard"].append(factor * change * reference)
        # Bounds depend on the contrast's sign within each cell, not its sign overall.
        matched_changes = Counter(
            (tag, cell, arm) for group, tag, key, arm, cell, outcome in rows
            if group == year and outcome and cases[key]["status"] == "matched"
        )
        tag_results = []
        for tag, fields in tags.items():
            size = tag_size[tag]
            values = {field: fsum(numbers) / size for field, numbers in fields.items()}
            lows, highs = [], []
            cells = {cell for key_tag, cell, arm in support if key_tag == tag and arm == "active"
                     and support[tag, cell, "baseline"] and observed[cell]}
            for cell in cells:
                active_n, baseline_n = (support[tag, cell, arm] for arm in ("active", "baseline"))
                rates = (matched_changes[tag, cell, "active"]
                         - matched_changes[tag, cell, "baseline"] * active_n / baseline_n)
                ordinary = observed[cell]
                mass = sum(ordinary.values()) + 5
                products = [rates * log2(mass / (1 + ordinary[state]))
                            for state in range(1, 7) if state != cell[0]]
                lows.append(min(products))
                highs.append(max(products))
            values.update(residual=values["total"] - values["hazard"],
                          mix_low=fsum(lows) / size, mix_high=fsum(highs) / size)
            tag_results.append(values)
        campaigns[year] = {"tags": len(tag_results), "counts": dict(counts), "metrics": average(tag_results)}
    supported = {year: part["metrics"] for year, part in campaigns.items() if part["metrics"]}
    omissions = {year: average([stats for other, stats in supported.items() if other != year])
                 for year in supported}
    result = {"cases": cases, "campaigns": campaigns, "omissions": omissions,
              "metrics": average(list(supported.values())),
              "exclusions": dict(Counter(case["status"] for case in absent.values()))}
    check_total(result, actual, "persistent" if persistent else "primary")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    grouped = read(args.csv)
    reported = json.loads(args.ledger.read_text(encoding="utf-8"))
    primary, persistent = (recount(grouped, rigorous, reported["panels"][name])
                           for name, rigorous in (("primary", False), ("persistent", True)))
    verdict = "INCONCLUSIVE COVERAGE"
    if min(len(primary["omissions"]), len(persistent["omissions"])) >= 2:
        values = primary["metrics"]
        directions = [stats[name] for panel in (primary, persistent)
                      for part in panel["campaigns"].values() if (stats := part["metrics"])
                      for name in ("total", "residual")]
        passes = min(values["total"], values["residual"]) >= 0.025 and min(directions) > 0
        verdict = "DESCRIPTIVE PATTERN MET" if passes else "REGISTERED PATTERN UNSUPPORTED"
    check_total(verdict, reported["verdict"], "verdict")
    print("CHECK PASS: both opportunity ledgers and campaign decompositions agree")


if __name__ == "__main__":
    main()
