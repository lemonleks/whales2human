"""Independently recount the source roster and verify any scored margins."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import accumulate
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "tools"
TAGS = "sw119a sw119b sw078a sw078b sw078c sw090a sw090b sw091a sw091b sw133a sw133b".split()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def click_times(row, minimum=2, floor=F(0)):
    try:
        count = F(row["nClicks"])
        if count.denominator != 1 or not minimum <= count <= 41:
            return ()
        gaps = [F(row[f"ICI{i}"]) for i in range(1, int(count))]
        if any(gap < floor for gap in gaps):
            return ()
        return tuple(accumulate([F(row["TsTo"]), *gaps]))
    except (ValueError, ZeroDivisionError):
        return ()


def local_roles(first, second):
    try:
        one, two = (F(row["Whale"]) for row in (first, second))
    except (ValueError, ZeroDivisionError):
        return False
    return (one > 0 and two > 0 and one.denominator == two.denominator == 1 and one != two
            and first["REC"].strip() == second["REC"].strip() != ""
            and first["Bout"].strip() == second["Bout"].strip() != "")


def index_shared(data):
    positions, linked = defaultdict(set), defaultdict(set)
    for item in data:
        if item["table"] == "S19A":
            a, b, i, j = (int(item[key]) for key in ("line", "other_line", "click", "other_click"))
            positions[a].add(i)
            positions[b].add(j)
            if a < b:
                linked[a, b].add((i, j))
            else:
                linked[b, a].add((j, i))
    return positions, linked


def overlapping_margin(a, b, shift=F(0)):
    return min(a[-1] - a[0], b[-1] - b[0], a[-1] - b[0] - shift, b[-1] - a[0] + shift)


def at_edge(a, b, indices):
    return any(i == 1 or i == len(a) or j == 1 or j == len(b) for i, j in indices)


def balance(values):
    values = sorted(values)
    return (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2


def crossing_envelope(a, b, lo, hi):
    # The two crossing terms can meet each other or a constant duration term.
    early, late = a[-1] - b[0], b[-1] - a[0]
    durations = (a[-1] - a[0], b[-1] - b[0])
    breaks = [lo, hi, (early - late) / 2]
    for duration in durations:
        breaks.extend((early - duration, duration - late))
    return min(overlapping_margin(a, b, x) for x in (lo, hi)), max(
        overlapping_margin(a, b, x) for x in breaks if lo <= x <= hi
    )


def verify_witness(case, rows, shared, flags):
    a, b, c, d = case["lines"]
    first, second, third, fourth = (click_times(rows[line], 4, F(".015")) for line in (a, b, c, d))
    assert all((first, second, third, fourth))
    assert local_roles(rows[a], rows[b]) and local_roles(rows[c], rows[d])
    assert len(first) == len(third) and len(second) == len(fourth)
    assert F(case["source"]) == overlapping_margin(first, second)
    if any(line in flags for line in case["lines"]):
        assert case["gate"] == "flag"
        return
    shifts = [
        [src[n - 1] - dst[n - 1] for n in range(2, len(src))
         if n not in shared[x] and n not in shared[y]]
        for src, dst, x, y in ((first, third, a, c), (second, fourth, b, d))
    ]
    if any(len(offsets) < 2 or max(abs(x - balance(offsets)) for x in offsets) > F(".0015")
           for offsets in shifts):
        assert case["gate"] == "anchor"
        return
    if {1, len(third)} & shared[c] or {1, len(fourth)} & shared[d]:
        assert case["gate"] == "witness-shared"
        return
    if any(abs(third[i] - fourth[j]) <= F(".001") for i, j in case["links"]):
        assert case["gate"] == "witness-close"
        return
    offsets_a, offsets_b = shifts
    lo = min(offsets_b) - max(offsets_a) - F(".003")
    hi = max(offsets_b) - min(offsets_a) + F(".003")
    low, high = crossing_envelope(third, fourth, lo, hi)
    point = overlapping_margin(third, fourth, balance(offsets_b) - balance(offsets_a))
    assert case["gate"] == "scored"
    assert tuple(F(case[k]) for k in ("witness", "point", "low", "high")) == (
        overlapping_margin(third, fourth), point, low, high,
    )


def synthetic_checks():
    a, b = (F(0), F(4)), (F(3), F(5))
    assert crossing_envelope(a, b, F(-10), F(10)) == (F(-9), F(2))
    assert crossing_envelope(a, b, F(1), F(2)) == (F(-1), F(0))
    assert crossing_envelope(a, b, F(-2), F(-1)) == (F(2), F(2))
    print("Synthetic interval checks: gap, touch, overlap and containment agree")


def recount(args):
    rows = dict(enumerate(read(args.retag), 2))
    flags = {int(item["line"]) for item in read(args.flags)}
    assert len(flags) == 76
    marks, linked = index_shared(read(TOOLS / "shared-clicks.csv"))
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    actual, details = Counter(), defaultdict(Counter)
    outside, close_raw = set(), set()
    distances, endpoint_distances = [], []
    for (a, b), indices in linked.items():
        row_a, row_b = rows[a], rows[b]
        tag = row_a["Tag"]
        if tag not in TAGS:
            continue
        assert tag == row_b["Tag"]
        counts = details[tag[:-1]]
        counts["pairs"] += 1
        if flags.intersection((a, b)):
            counts["raw_flagged"] += 1
        x, y = click_times(row_a), click_times(row_b)
        if x and y:
            counts["raw_reconstructed"] += 1
            distance = abs(overlapping_margin(x, y))
            distances.append(distance)
            if at_edge(x, y, indices):
                counts["raw_endpoint"] += 1
                endpoint_distances.append(distance)
                if distance <= F(".025"):
                    counts["raw_endpoint_close"] += 1
                    close_raw.add((a, b))
            if distance <= F(".025"):
                counts["raw_close"] += 1
        x, y = click_times(row_a, 4, F(".015")), click_times(row_b, 4, F(".015"))
        if not x or not y or not local_roles(row_a, row_b):
            actual["invalid_or_same_role"] += 1
        elif not at_edge(x, y, indices) or abs(overlapping_margin(x, y)) > F(".025"):
            actual["outside_boundary"] += 1
            outside.add((a, b))
            if at_edge(x, y, indices):
                counts["valid_endpoint_far"] += 1
            elif abs(overlapping_margin(x, y)) <= F(".025"):
                counts["valid_close_interior"] += 1
        else:
            counts["eligible_boundary"] += 1
            actual["eligible_boundary"] += 1

    roster = cases["roster"]
    assert sum(actual.values()) == roster["shared_pairs"]
    assert actual["invalid_or_same_role"] == roster["invalid_or_same_role"]
    assert actual["outside_boundary"] == roster["outside_boundary"]
    assert actual["eligible_boundary"] == roster.get("with_route", 0) + roster.get("without_route", 0)
    assert outside == {tuple(case["lines"]) for case in cases["excluded"]
                       if case["reason"] == "outside_boundary"}
    for group, masked in (("cases", flags), ("unmasked", set()), ("controls", flags)):
        for case in cases[group]:
            verify_witness(case, rows, marks, masked)

    keys = ("pairs", "raw_reconstructed", "raw_flagged", "raw_endpoint", "raw_close", "raw_endpoint_close",
            "valid_endpoint_far", "valid_close_interior", "eligible_boundary")
    print("Independent source recount: " + " ".join(f"{name}={value}" for name, value in sorted(actual.items())))
    for pair, counts in sorted(details.items()):
        print(pair + ": " + " ".join(f"{key}={counts[key]}" for key in keys))
    totals = sum(details.values(), Counter())
    print("total: " + " ".join(f"{key}={totals[key]}" for key in keys))
    print(f"Minimum absolute raw margins: any={float(min(distances)*1000):.3f} ms, "
          f"shared endpoint={float(min(endpoint_distances)*1000):.3f} ms")
    for a, b in sorted(close_raw):
        x, y = click_times(rows[a]), click_times(rows[b])
        print(f"Raw endpoint candidate on {rows[a]['Tag']}: "
              f"counts={len(x)}/{len(y)} short_gap={int(any(t - s < F('.015') for times in (x, y) for s, t in zip(times, times[1:])))} "
              f"local_role_scope={int(local_roles(rows[a], rows[b]))} flagged={int(bool(flags.intersection((a, b))))}")
    print("Independent source and opportunity checks passed")
    synthetic_checks()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--flags", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    recount(parser.parse_args())
