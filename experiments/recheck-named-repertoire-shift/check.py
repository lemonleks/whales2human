"""Independent recount using type totals and finite-population collision rates."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path


def whole(s):
    try:
        return int(s)
    except ValueError:
        return None


def calendar(s):
    try:
        d, m, y = s.strip().replace("-", "/").split("/")
        if len(y) == 4:
            return date(int(y), int(m), int(d))
    except ValueError:
        return None
    return None


def admit(row, multiplicity):
    key, day, _, _, _, _, _, _, _, _, _, _, _, t, clan, u, _, i = row
    k = whole(key)
    if k not in range(1, 4931) or multiplicity[k] != 1:
        return None
    day = calendar(day)
    if day is None or day.year not in range(2005, 2013) or clan.strip() != "EC1":
        return None
    t, u, i = t.strip(), u.strip(), i.strip()
    excluded = {"", "0", "unk", "unknown", "na", "n/a", "nan", "zzz"}
    if {t.lower(), u.lower()} & excluded or "noise" in t.lower():
        return None
    if len(i) != 4 or any(digit not in "0123456789" for digit in i) or i in {"0000", "9999"}:
        return None
    return u, day, i, t


def marks(path):
    if sha256(path.read_bytes()).hexdigest() != "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45":
        raise ValueError("Unexpected source bytes")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle)
        next(rows)
        rows = list(rows)
    multiplicity = Counter(whole(row[0]) for row in rows)
    first = [(admit(row, multiplicity), row) for row in rows]
    credited_units = defaultdict(set)
    for identity, _ in first:
        if identity:
            u, _, i, _ = identity
            credited_units[i].add(u)
    second = defaultdict(list)
    for identity, row in first:
        if not identity or len(credited_units[identity[2]]) > 1:
            continue
        clicks = whole(row[2])
        if clicks not in range(3, 11):
            continue
        try:
            gaps = tuple(Decimal(x.strip()) for x in row[4:3 + clicks])
            tail = [Decimal(x.strip()) for x in row[3 + clicks:13]
                    if x.strip().lower() not in {"", "na", "nan"}]
            if all(g.is_finite() and g >= Decimal("0.015") for g in gaps) and all(g == 0 for g in tail):
                second[identity[1], gaps].append(identity)
        except InvalidOperation:
            continue
    cells = defaultdict(list)
    for values in second.values():
        if len(values) == 1:
            u, d, i, t = values[0]
            cells[u, d.year, i, d].append(t)
    return {key: ts for key, ts in cells.items() if len(ts) >= 3}


def average(values):
    group = list(values)
    return sum(group, Fraction()) / len(group) if group else None


def unit_year(cells, unit, y, roster):
    series = defaultdict(list)
    for (u, year, i, d), labels in cells.items():
        if u == unit and year == y and i in roster:
            series[d].extend((i, t) for t in labels)
    totals = defaultdict(Fraction)
    for day in series.values():
        for entry in day:
            totals[entry] += Fraction(1, len(series) * len(day))
    return totals


def standardized(weights, patterns, roster, label):
    shares = {i: sum(v for (j, _), v in weights.items() if j == i) for i in roster}
    denominators = {i: sum(v for (j, _), v in patterns.items() if j == i) for i in roster}
    return sum(shares[i] * patterns.get((i, label), 0) / denominators[i] for i in roster)


def components(cells, u, a, b, earlier, later):
    roster = earlier & later
    fa, fb = unit_year(cells, u, a, earlier), unit_year(cells, u, b, later)
    sa, sb = unit_year(cells, u, a, roster), unit_year(cells, u, b, roster)
    sums = Counter()
    types = {t for _, t in fa.keys() | fb.keys()}
    for t in types:
        actual = [sum((v for (_, key), v in row.items() if t == key), Fraction())
                  for row in (fa, fb, sa, sb)]
        full_delta = actual[1] - actual[0]
        fixed_early = standardized(sb, sa, roster, t)
        fixed_late = standardized(sa, sb, roster, t)
        weight_a = fixed_early - actual[2]
        weight_b = actual[3] - fixed_late
        behavior_a = fixed_late - actual[2]
        behavior_b = actual[3] - fixed_early
        orient = Fraction((full_delta > 0) - (full_delta < 0), 2)
        sums["share"] += orient * (weight_a + weight_b) / 2
        sums["within"] += orient * (behavior_a + behavior_b) / 2
        sums["coverage"] += orient * (full_delta - (actual[3] - actual[2]))
        sums["full_tv"] += abs(full_delta) / 2
        sums["composition_error"] += abs(actual[3] - fixed_early) / 2
        sums["returner_tv"] += abs(actual[3] - actual[2]) / 2
        returner_delta = actual[3] - actual[2]
        direction = Fraction((returner_delta > 0) - (returner_delta < 0), 2)
        sums["returner_share"] += direction * (weight_a + weight_b) / 2
        sums["returner_within"] += direction * (behavior_a + behavior_b) / 2
    sums["wish"] = sums["within"] - sums["share"] - sums["coverage"]
    assert sums["full_tv"] == sums["share"] + sums["within"] + sums["coverage"]
    return sums


def direct_distance(first, second):
    # Squared proportions count matches among nine ordered sample-position pairs.
    a, b = Counter(first), Counter(second)
    def collisions(counts, n):
        return Fraction(1, 3) + Fraction(2 * sum(c * (c - 1) for c in counts.values()), 3 * n * (n - 1))
    between = Fraction(sum(a[t] * b[t] for t in a.keys() & b.keys()), len(first) * len(second))
    return collisions(a, len(first)) + collisions(b, len(second)) - 2 * between


def matched(cells, u, a, b, caller):
    first = [v for (unit, y, i, _), v in cells.items() if (u, a, caller) == (unit, y, i)]
    second = [v for (unit, y, i, _), v in cells.items() if (u, b, caller) == (unit, y, i)]
    ordinary = [average(direct_distance(x, y) for x, y in combinations(side, 2))
                for side in (first, second) if len(side) > 1]
    if not ordinary:
        return None
    across = average(direct_distance(x, y) for x in first for y in second)
    baseline = average(ordinary)
    return {"cross": across, "baseline": baseline, "gain": across - baseline, "both": len(ordinary) == 2}


def verify(cells, comparison):
    rosters = defaultdict(set)
    for u, y, i, _ in cells:
        rosters[u, y].add(i)
    records = defaultdict(list)
    detail = []
    misses = set()
    for (u, a), earlier in sorted(rosters.items()):
        for (v, b), later in sorted(rosters.items()):
            if u != v or b - a < 2:
                continue
            if len(earlier & later) < 2:
                misses.add((u, a, b))
                continue
            stats = components(cells, u, a, b, earlier, later)
            samples = {i: matched(cells, u, a, b, i) for i in earlier & later}
            records[u].append((stats, samples))
            detail.append((u, a, b, stats, samples))
    sample_ids = {i for _, _, _, _, samples in detail for i, s in samples.items() if s is not None}

    def avg_component(once):
        return average(average(s[once] for s, _ in pairs) for pairs in records.values())

    def avg_sample(metric):
        units = [average(x for _, values in pairs
                         if (x := average(s[metric] for s in values.values() if s is not None)) is not None)
                 for pairs in records.values()]
        return average(u for u in units if u is not None)

    if comparison:
        observed = json.loads(comparison.read_text(encoding="utf-8"))
        scored = {(row["unit"], row["early"], row["late"]): row for row in observed["cases"]}
        assert set(scored) == {(u, a, b) for u, a, b, _, _ in detail}
        assert misses == {(c["unit"], c["early"], c["late"]) for c in observed["missing_pairs"]}
        assert len(cells) == len(observed["coverage"])
        expected_cells = {(u, y, i, d): len(v) for (u, y, i, d), v in cells.items()}
        actual_cells = {(c["unit"], date.fromisoformat(c["date"]).year, c["id"], date.fromisoformat(c["date"])):
                        c["marks"] for c in observed["coverage"]}
        assert expected_cells == actual_cells
        for u, a, b, stats, samples in detail:
            row = scored[u, a, b]
            for key, value in stats.items():
                assert Fraction(row[key]) == value, (u, a, b, key, row[key], str(value))
            assert set(samples) == set(row["sampling"])
            for caller, sample in samples.items():
                counterpart = row["sampling"][caller]
                if sample is None:
                    assert counterpart is None
                else:
                    assert sample["both"] == counterpart["both"]
                    assert all(Fraction(counterpart[k]) == sample[k] for k in ("gain", "cross", "baseline"))
    print(f"CHECK PASS cells={len(cells)} pairs={len(detail)} ineligible={len(misses)} sample_ids={len(sample_ids)}")
    for key in ("within", "share", "coverage", "full_tv", "wish"):
        value = avg_component(key)
        print(key, f"{float(value):+.9f}" if value is not None else "undefined")
    for key in ("cross", "baseline", "gain"):
        value = avg_sample(key)
        print("sample_" + key, f"{float(value):+.9f}" if value is not None else "undefined")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("catalogue", type=Path)
    args.add_argument("--against", type=Path)
    config = args.parse_args()
    verify(marks(config.catalogue), config.against)


if __name__ == "__main__":
    main()
