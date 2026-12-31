"""Independently rebuild the roster audit using the prior bulk-XML recount."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from itertools import groupby
import json
from operator import itemgetter
from pathlib import Path
import re

PARENT = Path(__file__).resolve().parents[1] / "recheck-dive-mate-gap-support" / "check.py"
DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
DECIMAL_INTEGER = re.compile(r"^[0-9]+(?:\.0+)?$")


def parent_check():
    spec = spec_from_file_location("dive_mate_a_recount", PARENT)
    if not spec or not spec.loader:
        raise RuntimeError(f"Missing pinned parent recount: {PARENT.name}")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def census(text):
    text = text.strip()
    if DECIMAL_INTEGER.fullmatch(text) is None:
        return None
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return int(value) if value > 0 else None


def source_index(rec, path):
    rows = []
    for index, row in rec.source_table(path):
        if not row.get("Cluster"):
            continue
        identity = row.get("IDN", "").strip()
        if not identity.isdigit() or identity == "0":
            identity = ""
        rows.append((
            int(row["Date"]), row["Cluster"], float(row["TrueTime"]) * 1440,
            index, identity, row.get("Class", "").strip().upper()[:1],
            census(row.get("Adults", "")),
        ))
    groups = defaultdict(list)
    records = {}
    for (day, cluster), daily_cluster in groupby(sorted(rows), itemgetter(0, 1)):
        last = None
        group_number = 0
        for _, _, time, loc, who, age, count in daily_cluster:
            if last is not None and time - last > 15:
                group_number += 1
            key = day, cluster, group_number
            record = (time, loc, who, age, count, key)
            records[loc] = record
            groups[key].append(record)
            last = time
    other_views = defaultdict(list)
    for record in records.values():
        who = record[2]
        if who:
            other_views[record[5][0], who].append(record)
    return records, groups, other_views


def recorded_visits(rec, path):
    first_photo_to_visit = {}
    for history in rec.observations(path).values():
        for episode in rec.extract_visits(history):
            indices = tuple(item[3] for item in episode)
            first_photo_to_visit[indices[0]] = indices
    return first_photo_to_visit


def passes(left_rows, right_rows, groups, other_views, radius):
    if not left_rows or any(row[3] != "A" for row in right_rows):
        return False
    candidate = right_rows[0][2]
    for time, _, identity, age, count, key in left_rows:
        if age != "A" or count is None:
            return False
        local = [row for row in groups[key] if abs(row[0] - time) <= radius]
        if any(row[2] == candidate or row[4] != count for row in local):
            return False
        by_name = defaultdict(set)
        for _, _, who, cls, _, _ in local:
            if cls != "C" and (cls != "A" or not who):
                return False
            by_name[who].add(cls)
        adult_names = {who for who in by_name if "A" in by_name[who]}
        if len(adult_names) != count or identity not in adult_names:
            return False
        if any(by_name[who] != {"A"} for who in adult_names):
            return False
        for who in adult_names:
            if any(
                other_group != key and abs(other_time - time) <= 160 / 60
                for other_time, _, _, _, _, other_group in other_views[key[0], who]
            ):
                return False
    return True


def allowed_day(day):
    iso = day.isoformat()
    return not any(lo <= iso <= hi for lo, hi in (
        ("2009-03-18", "2009-03-18"), ("2010-02-03", "2010-02-11"),
        ("2010-03-05", "2010-03-05"), ("2015-02-01", "2015-03-31"),
        ("2016-04-10", "2016-04-10"),
    ))


def classify(pair, sides, clusters, sightings, radius):
    if pair.together:
        return "documented", None
    directions = tuple(
        allowed_day(pair.day) and radius is not None and passes(a, b, clusters, sightings, radius)
        for a, b in (sides, sides[::-1])
    )
    return ("neither", "one_way", "excluded")[sum(directions)], directions


def tally(cases):
    blocks = defaultdict(Counter)
    for pair, category in cases:
        blocks[pair.mate, pair.day][category] += 1
    rates = {}
    for mate in (True, False):
        groups = [count for (arm, _), count in blocks.items() if arm == mate]
        if not groups:
            return None
        lo = sum(Fraction(count["documented"], count.total()) for count in groups) / len(groups)
        hi = 1 - sum(Fraction(count["excluded"], count.total()) for count in groups) / len(groups)
        rates[mate] = lo, hi
    a, b = rates[True], rates[False]
    return (a[0] - b[1], a[1] - b[0]), a, b


def verify(path, private):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Workbook SHA-256 mismatch")
    rec = parent_check()
    records, clusters, sightings = source_index(rec, path)
    return_visits = recorded_visits(rec, path)
    pairs = list(rec.pairs_from_workbook(path))
    counts = Counter(pair.mate for pair in pairs)
    positive = Counter(pair.mate for pair in pairs if pair.together)
    assert (counts[True], counts[False], positive[True], positive[False]) == (152, 59, 83, 23)
    assert len({p.day for p in pairs}) == 111
    assert (len({p.day for p in pairs if p.mate}), len({p.day for p in pairs if not p.mate})) == (96, 37)

    panels = defaultdict(list)
    audit = {}
    for pair in pairs:
        a, b = (tuple(records[i] for i in return_visits[loc]) for _, loc in pair.witness)
        for label, radius in (("full", 0.5), ("exact", 0), ("no_exclusion", None)):
            kind, dirs = classify(pair, (a, b), clusters, sightings, radius)
            panels[label].append((pair, kind))
            if label == "full":
                key = tuple(tuple(rows) for rows in pair.witness)
                assert key not in audit
                audit[key] = pair, kind, dirs

    if private:
        entries = json.loads(private.read_text(encoding="utf-8"))
        visited = set()
        per_day = Counter((p.mate, p.day) for p in pairs)
        arm_dates = Counter(mate for mate, _ in per_day)
        for row in entries:
            key = tuple(tuple(index) for index in row["rows"])
            assert key not in visited
            visited.add(key)
            pair, kind, dirs = audit[key]
            assert (tuple(row["names"]), row["date"], row["mate"], row["documented"], row["category"]) == (
                pair.names, pair.day.isoformat(), pair.mate, pair.together, kind,
            )
            weight = Fraction(1, per_day[pair.mate, pair.day] * arm_dates[pair.mate])
            assert abs(row["weight"] - float(weight)) < 1e-15
            if dirs is not None:
                assert tuple(not direction["failures"] for direction in row["directions"]) == dirs
        assert visited == set(audit)
        print(f"Case-level concurrence: {len(visited)} pair returns.")

    full = panels["full"]
    most = Counter(p.names for p in pairs)
    top = min(most, key=lambda pair: (-most[pair], pair))
    panels["screened"] = [(p, y) for p, y in full if allowed_day(p.day)]
    panels["delete_top_dyad"] = [(p, y) for p, y in full if p.names != top]
    panels["DAL"] = [(p, y) for p, y in full if 2005 <= p.day.year <= 2012]
    panels["AU"] = [(p, y) for p, y in full if 2014 <= p.day.year <= 2016]
    print(f"Independent cohort: {len(pairs)} cases on {len({p.day for p in pairs})} dates.")
    for label, panel in sorted(panels.items()):
        bounds, mates, nonmates = tally(panel)
        totals = Counter((p.mate, y) for p, y in panel)
        print(f"{label}: {float(100 * bounds[0]):+.6f} to {float(100 * bounds[1]):+.6f} pp"
              f" (exclusions {totals[True, 'excluded']}, {totals[False, 'excluded']};"
              f" arm intervals [{float(100 * mates[0]):.6f}, {float(100 * mates[1]):.6f}] and"
              f" [{float(100 * nonmates[0]):.6f}, {float(100 * nonmates[1]):.6f}]).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private", type=Path, help="verify an already created private case file")
    args = parser.parse_args()
    verify(args.workbook, args.private)
