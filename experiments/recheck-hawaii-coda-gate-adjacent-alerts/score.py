"""Audit adjacent gate alerts in the pinned Hawaii minute table."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import hashlib
from io import StringIO
import json
from math import comb, fsum
from pathlib import Path
import random
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/hawaii-codas-false-alarms-minutes.csv"
DIGEST = "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
HEADER = "place,unit,start,file,other_species,rows,likely,rule,rule_during".split(",")


@dataclass(frozen=True)
class Minute:
    row: int
    place: str
    unit: str
    ship: str
    time: Decimal
    species: str
    candidates: int
    retained: int

    @property
    def stratum(self):
        return self.place, self.unit, int(self.time // 600), self.species


def read_minutes():
    blob = subprocess.check_output(["git", "show", SOURCE], cwd=ROOT)
    if hashlib.sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Source digest does not match the plan")
    reader = csv.DictReader(StringIO(blob.decode("utf-8")))
    if reader.fieldnames != HEADER:
        raise ValueError("Unexpected source header")
    minutes = []
    for row, fields in enumerate(reader, start=2):
        unit = fields["unit"]
        ship = re.search(r"-u([0-9]{4})", unit)
        stamp = date.fromisoformat(unit[:10]).toordinal() * 86400 + Decimal(fields["start"])
        candidates, retained = int(fields["rows"]), int(fields["rule"])
        if not (ship and fields["place"] and fields["file"] and stamp.is_finite()
                and 0 <= retained <= candidates and None not in fields):
            raise ValueError(f"Invalid source row {row}")
        minutes.append(Minute(row, fields["place"], unit, ship[1], stamp,
                              fields["other_species"], candidates, retained))
    if (len(minutes), len({minute.place for minute in minutes}),
        sum(minute.retained for minute in minutes)) != (10570, 27, 616):
        raise ValueError("Source frame counts do not match its published summary")
    return sorted(minutes, key=lambda minute: (minute.ship, minute.time, minute.row))


def edges_and_coverage(minutes, ledger):
    overlaps = set()
    for left, right in zip(minutes, minutes[1:]):
        if left.ship == right.ship and right.time - left.time < 60:
            overlaps.update((left.row, right.row))

    covered = [minute for minute in minutes if minute.row not in overlaps]
    counts = Counter()
    primary, restored = [], []
    for left, right in zip(covered, covered[1:]):
        if left.ship != right.ship:
            outcome = "different_ship"
        elif right.time - left.time != 60:
            outcome = "no_adjacent_coverage"
        elif left.place != right.place:
            outcome = "different_place"
        elif left.unit != right.unit:
            outcome = "different_unit"
        elif left.species != right.species:
            outcome = "different_species"
        elif left.stratum != right.stratum:
            outcome = "cell_boundary"
            restored.append((left, right))
        else:
            outcome = "primary"
            primary.append((left, right))
        counts[outcome] += 1
        if ledger:
            ledger.writerow((left.row, right.row, outcome, left.retained, right.retained))
    if ledger:
        for row in sorted(overlaps):
            ledger.writerow((row, "", "overlapping_minute", "", ""))
    return covered, primary, restored, {
        "overlapping_minutes": len(overlaps),
        "different_place": counts["different_place"],
        "different_unit": counts["different_unit"],
        "different_species": counts["different_species"],
        "cell_boundary": counts["cell_boundary"],
        "coverage_breaks": counts["no_adjacent_coverage"],
        "primary_edges": len(primary),
    }


def chance_empty(total, retained, unavailable):
    return comb(total - unavailable, retained) / comb(total, retained)


def expectation(left, right, totals):
    left_total, left_retained = totals[left.stratum]
    right_total, right_retained = totals[right.stratum]
    no_left = chance_empty(left_total, left_retained, left.candidates)
    no_right = chance_empty(right_total, right_retained, right.candidates)
    if left.stratum != right.stratum:
        return (1 - no_left) * (1 - no_right)
    no_either = chance_empty(left_total, left_retained, left.candidates + right.candidates)
    return 1 - no_left - no_right + no_either


def summarize(edges, totals):
    observed = sum(bool(left.retained and right.retained) for left, right in edges)
    expected = fsum(expectation(left, right, totals) for left, right in edges)
    alert_minutes = len({minute.row for edge in edges for minute in edge if minute.retained})
    return {"edges": len(edges), "observed": observed, "expected": expected,
            "alert_minutes": alert_minutes,
            "excess": 100 * (observed - expected) / alert_minutes if alert_minutes else None}


def count_minutes(minutes):
    return {"minutes": len(minutes),
            "alert_minutes": sum(minute.retained > 0 for minute in minutes),
            "passing_candidates": sum(minute.retained for minute in minutes)}


def allocation_diagnostic(strata, totals, edges, observed):
    rng = random.Random(1764)
    cells = []
    for key, minutes in sorted(strata.items()):
        slots = [minute.row for minute in sorted(minutes, key=lambda item: item.time)
                 for _ in range(minute.candidates)]
        cells.append((slots, totals[key][1]))
    candidate_edges = [(left.row, right.row) for left, right in edges
                       if left.candidates and right.candidates and totals[left.stratum][1] >= 2]
    draws = []
    for _ in range(1999):
        alerts = {slots[position] for slots, retained in cells
                  for position in rng.sample(range(len(slots)), retained)}
        draws.append(sum(left in alerts and right in alerts for left, right in candidate_edges))
    draws.sort()
    return {"low": draws[49], "high": draws[1949], "tail": (1 + sum(draw >= observed for draw in draws)) / 2000}


def analyze(minutes, ledger):
    covered, edges, restored, coverage = edges_and_coverage(minutes, ledger)
    all_edges = edges + restored
    coverage_flow = {
        "published": count_minutes(minutes),
        "after_overlap": count_minutes(covered),
        "primary_endpoints": count_minutes({minute for edge in edges for minute in edge}),
        "restored_endpoints": count_minutes({minute for edge in all_edges for minute in edge}),
    }
    strata = defaultdict(list)
    by_place = defaultdict(list)
    for minute in covered:
        strata[minute.stratum].append(minute)
    for edge in edges:
        by_place[edge[0].place].append(edge)
    totals = {key: (sum(m.candidates for m in members), sum(m.retained for m in members))
              for key, members in strata.items()}
    primary = summarize(edges, totals)
    places = {place: summarize(by_place[place], totals)
              for place in sorted({minute.place for minute in minutes}, key=int)}
    deletions = {}
    for place, part in places.items():
        count = primary["alert_minutes"] - part["alert_minutes"]
        difference = (primary["observed"] - part["observed"]) - (primary["expected"] - part["expected"])
        deletions[place] = 100 * difference / count if count else None
    if (primary["excess"] is None or None in deletions.values()
            or sum(bool(part["alert_minutes"]) for part in places.values()) < 3):
        verdict = "UNRESOLVED"
    elif primary["excess"] >= 5 and min(deletions.values()) > 0:
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    return {"coverage": coverage, "coverage_flow": coverage_flow, "primary": primary, "places": places,
            "deletions": deletions, "restored": summarize(all_edges, totals),
            "diagnostic": allocation_diagnostic(strata, totals, edges, primary["observed"]),
            "verdict": verdict}


def print_summary(result):
    def number(value):
        return "NA" if value is None else f"{value:+.6f}"

    print("COVERAGE " + " ".join(f"{key}={value}" for key, value in result["coverage"].items()))
    for stage, counts in result["coverage_flow"].items():
        print(f"FLOW {stage} " + " ".join(f"{key}={value}" for key, value in counts.items()))
    for key in ("primary", "restored"):
        part = result[key]
        print(f"{key.upper()} edges={part['edges']} observed={part['observed']} expected={part['expected']:.6f} "
              f"alert_minutes={part['alert_minutes']} excess_per_100={number(part['excess'])}")
    supported = [value for value in result["deletions"].values() if value is not None]
    if supported:
        print(f"PLACE DELETIONS {min(supported):+.6f} to {max(supported):+.6f} per 100")
    diagnostic = result["diagnostic"]
    print(f"CONDITIONAL REFERENCE {diagnostic['low']} to {diagnostic['high']} pairs tail={diagnostic['tail']:.4f}")
    for place, part in result["places"].items():
        print(f"PLACE {place} edges={part['edges']} observed={part['observed']} expected={part['expected']:.6f} "
              f"alert_minutes={part['alert_minutes']} excess={number(part['excess'])} "
              f"deletion={number(result['deletions'][place])}")
    print(f"VERDICT {result['verdict']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, help="write a local row-number ledger to a new file")
    parser.add_argument("--json", action="store_true", help="emit machine-readable aggregate output")
    args = parser.parse_args()
    minutes = read_minutes()
    if args.ledger:
        with args.ledger.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("left_source_line", "right_source_line", "classification", "left_passes", "right_passes"))
            result = analyze(minutes, writer)
    else:
        result = analyze(minutes, None)
    if args.json:
        print(json.dumps(result))
    else:
        print_summary(result)


if __name__ == "__main__":
    main()
