"""Independently reconstruct coverage, edge counts and the frozen comparison."""

from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from math import isclose, prod
from pathlib import Path
from random import Random
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/hawaii-codas-false-alarms-minutes.csv"


def close(actual, exact):
    assert isclose(actual, float(exact), rel_tol=0, abs_tol=1e-9), (actual, exact)


def no_selection(total, draws, marked):
    if draws > total - marked:
        return Fraction(0)
    return prod((Fraction(total - marked - index, total - index) for index in range(draws)), start=Fraction(1))


def build():
    raw = subprocess.check_output(["git", "show", PIN], cwd=ROOT)
    assert sha256(raw).hexdigest() == "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
    rows = list(csv.reader(StringIO(raw.decode("utf-8"))))
    assert rows.pop(0) == ["place", "unit", "start", "file", "other_species", "rows", "likely", "rule", "rule_during"]
    groups = defaultdict(list)
    places = set()
    before = 0
    for place, unit, start, file_id, species, source_rows, _, passes, _ in rows:
        clock = 86400 * date.fromisoformat(unit[:10]).toordinal() + Fraction(start)
        count, kept = int(source_rows), int(passes)
        assert 0 <= kept <= count and place and file_id
        ship = unit.split("-u")[1][:4]
        assert len(ship) == 4 and ship.isdigit()
        groups[ship].append((clock, (place, unit, clock // 600, species), count, kept))
        before += kept
        places.add(place)
    assert (len(rows), len(places), before) == (10570, 27, 616)

    lookup, cells = {}, defaultdict(list)
    for ship, minutes in groups.items():
        minutes.sort()
        padded = [minutes[0][0] - 60, *(minute[0] for minute in minutes), minutes[-1][0] + 60]
        for index, (time, cell, count, kept) in enumerate(minutes, 1):
            if min(time - padded[index - 1], padded[index + 1] - time) < 60:
                continue
            key = ship, time
            lookup[key] = cell, count, kept
            cells[cell].append(key)
    omissions = Counter()
    primary, boundary = [], []
    for left in lookup:
        ship, time = left
        right = ship, time + 60
        if right not in lookup:
            continue
        lkey, rkey = lookup[left][0], lookup[right][0]
        if lkey[0] != rkey[0]:
            omissions["different_place"] += 1
        elif lkey[1] != rkey[1]:
            omissions["different_unit"] += 1
        elif lkey[3] != rkey[3]:
            omissions["different_species"] += 1
        elif lkey[2] != rkey[2]:
            omissions["cell_boundary"] += 1
            boundary.append((left, right))
        else:
            primary.append((left, right))
    exact_steps = len(primary) + sum(omissions.values())
    omissions["coverage_breaks"] = len(lookup) - len({ship for ship, _ in lookup}) - exact_steps
    omissions["overlapping_minutes"] = len(rows) - len(lookup)
    omissions["primary_edges"] = len(primary)
    stages = {
        "published": [minute[-1] for ship_minutes in groups.values() for minute in ship_minutes],
        "after_overlap": [minute[-1] for minute in lookup.values()],
    }
    for stage, edges in (("primary_endpoints", primary), ("restored_endpoints", primary + boundary)):
        endpoints = {key for left, right in edges for key in (left, right)}
        stages[stage] = [lookup[key][-1] for key in endpoints]
    return places, lookup, cells, omissions, primary, boundary, stages


def audit(result):
    places, lookup, cells, omissions, primary, boundary, stages = build()
    assert all(omissions[key] == value for key, value in result["coverage"].items())
    for stage, passes in stages.items():
        positive = [kept for kept in passes if kept]
        assert result["coverage_flow"][stage] == {
            "minutes": len(passes), "alert_minutes": len(positive), "passing_candidates": sum(positive),
        }
    occupancy = {cell: (sum(lookup[key][1] for key in keys), sum(lookup[key][2] for key in keys))
                 for cell, keys in cells.items()}

    def summarize(edges, target):
        active = {key for edge in edges for key in edge if lookup[key][2] > 0}
        observed = 0
        expected = Fraction(0)
        for left, right in edges:
            lcell, lcount, lkept = lookup[left]
            rcell, rcount, rkept = lookup[right]
            observed += lkept > 0 and rkept > 0
            ltotal, ldraw = occupancy[lcell]
            rtotal, rdraw = occupancy[rcell]
            lmiss = no_selection(ltotal, ldraw, lcount)
            rmiss = no_selection(rtotal, rdraw, rcount)
            joint_miss = lmiss * rmiss
            if lcell == rcell:
                joint_miss = no_selection(ltotal, ldraw, lcount + rcount)
            expected += 1 - lmiss - rmiss + joint_miss
        assert (len(edges), observed, len(active)) == (target["edges"], target["observed"], target["alert_minutes"])
        close(target["expected"], expected)
        if active:
            close(target["excess"], 100 * (observed - expected) / len(active))
        else:
            assert target["excess"] is None
        return observed, expected, len(active)

    observed, expected, alerts = summarize(primary, result["primary"])
    summarize(primary + boundary, result["restored"])

    deletions = []
    support = 0
    for place in places:
        local = [edge for edge in primary if lookup[edge[0]][0][0] == place]
        local_observed, local_expected, local_alerts = summarize(local, result["places"][place])
        support += bool(local_alerts)
        remaining = alerts - local_alerts
        reported = result["deletions"][place]
        if remaining:
            excess = 100 * (observed - local_observed - expected + local_expected) / remaining
            close(reported, excess)
            deletions.append(excess)
        else:
            assert reported is None
    if not alerts or len(deletions) != len(places) or support < 3:
        verdict = "UNRESOLVED"
    elif 100 * (observed - expected) >= 5 * alerts and min(deletions) > 0:
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"
    assert verdict == result["verdict"]

    rng = Random(1764)
    ranges = []
    for cell in sorted(cells):
        start = 0
        bounds = []
        for key in sorted(cells[cell], key=lambda key: key[1]):
            end = start + lookup[key][1]
            if end > start:
                bounds.append((key, start, end))
            start = end
        ranges.append((start, occupancy[cell][1], bounds))
    selectable = [(left, right) for left, right in primary
                  if occupancy[lookup[left][0]][1] >= 2 and lookup[left][1] and lookup[right][1]]
    draws = []
    for _ in range(1999):
        active = set()
        for length, count, bounds in ranges:
            chosen = rng.sample(range(length), count)
            if chosen:
                active.update(key for key, start, end in bounds
                              if any(start <= position < end for position in chosen))
        draws.append(sum(left in active and right in active for left, right in selectable))
    draws.sort()
    tail_count = sum(draw >= observed for draw in draws)
    assert result["diagnostic"] == {"low": draws[49], "high": draws[1949], "tail": (1 + tail_count) / 2000}
    print(f"INDEPENDENT CHECK PASS: edges={len(primary)} observed={observed} "
          f"expected={float(expected):.6f} places={len(places)} verdict={verdict}")
    print("COVERAGE FLOW CHECK PASS")


if __name__ == "__main__":
    scorer = Path(__file__).with_name("score.py")
    result = subprocess.check_output([sys.executable, "-I", "-B", str(scorer), "--json"], cwd=ROOT)
    audit(json.loads(result))
