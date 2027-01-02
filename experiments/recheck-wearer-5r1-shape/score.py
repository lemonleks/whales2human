"""Frozen T-4206 local comparison. Run from the repository root."""
import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import random
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

REV = "34c5f5b107269ce2d2b4ea72fefae4b7247a8393"
DIGEST = {
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "tools/shared-clicks.csv": "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2",
    "experiments/s19a-rows/rows.csv": "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
}
DRAWS = 9999
BOOT = 10000


def records(name, data):
    if hashlib.sha256(data).hexdigest() != DIGEST[name]:
        raise ValueError(f"SHA-256 mismatch: {name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def read_inputs(path):
    rows = dict(enumerate(records("retag.csv", path.read_bytes()), 2))
    copies, shared, damaged = (
        records(name, subprocess.check_output(["git", "show", REV + ":" + name]))
        for name in list(DIGEST)[1:]
    )
    return rows, copies, shared, damaged


def number(value):
    return float(value) if value and value.strip() else math.nan


def calendar_date(value):
    return datetime.strptime(value.replace("מרץ", "03").replace("מאי", "05"),
                             "%d-%m-%Y").date().isoformat()


def wearer(row):
    return number(row["Focal"]) == 1 and number(row["Whale"]) == 1


def form(row):
    return row["guy_coda_type"] == "5R1" and number(row["nClicks"]) == 5


def disputed_copies(rows, copies):
    neighbors = defaultdict(set)
    disputed = set()
    for link in copies:
        if link["table"] != "S19A":
            continue
        a, b = int(link["line"]), int(link["other_line"])
        if rows[a]["Tag"] != link["tag"] or rows[b]["Tag"] != link["other_tag"]:
            raise ValueError("Copy locator tag mismatch")
        neighbors[a].add(b)
        neighbors[b].add(a)
        if wearer(rows[a]) and wearer(rows[b]):
            disputed.update((a, b))

    unvisited = set(neighbors)
    while unvisited:
        component = set()
        stack = [unvisited.pop()]
        while stack:
            node = stack.pop()
            component.add(node)
            unseen = neighbors[node] & unvisited
            unvisited.difference_update(unseen)
            stack.extend(unseen)
        counts = Counter(rows[node]["Tag"] for node in component)
        disputed.update(node for node in component if counts[rows[node]["Tag"]] > 1)
    return disputed


def screens(row, line, start, disputed, shared, damaged):
    if not form(row):
        return ["other_form"], None, None
    gaps = [number(row[f"ICI{k}"]) for k in range(1, 5)]
    reasons = []
    if not all(math.isfinite(x) and x >= 0.015 for x in gaps):
        reasons.append("gap")
    if any(number(row[f"ICI{k}"]) > 0 for k in range(5, 41)):
        reasons.append("extra_gap")
    end = start + sum(gaps)
    if row["Tag"] == "sw106a" and end >= 30625:
        reasons.append("tag_off")
    if line in disputed:
        reasons.append("disputed_copy")
    if line in shared:
        reasons.append("shared_click")
    if line in damaged:
        reasons.append("joined_or_doubled")
    if reasons:
        return reasons, None, None
    return [], end, math.log(gaps[3] / gaps[0])


def layout(rows, copies, shared_rows, damaged_rows, *, lift_shared=False):
    disputed = disputed_copies(rows, copies)
    shared = {int(row[key]) for row in shared_rows if row["table"] == "S19A"
              for key in ("line", "other_line")}
    damaged = {int(row["line"]) for row in damaged_rows}
    if lift_shared:
        shared = set()
    counts = defaultdict(Counter)
    for row in rows.values():
        date = calendar_date(row["Date"])
        if wearer(row) and form(row) and row["Tag"] not in ("", "sw133b"):
            counts[date][row["Tag"]] += 1
    tags = {d: min(c, key=lambda tag: (-c[tag], tag)) for d, c in counts.items()}

    by_group = defaultdict(list)
    days = sorted({calendar_date(row["Date"]) for row in rows.values()})
    row_cases = []
    for line, row in rows.items():
        date = calendar_date(row["Date"])
        tag, rec, bout = (row[field] for field in ("Tag", "REC", "Bout"))
        if not wearer(row):
            continue
        if tags.get(date) != tag or not rec.strip() or not bout.strip():
            if form(row):
                why = "other_tag" if tags.get(date) != tag else "no_rec_or_bout"
                row_cases.append((line, date, tag, [why]))
            continue
        start = number(row["TsTo"])
        if not math.isfinite(start):
            raise ValueError("Cannot order wearer row with invalid onset")
        reasons, end, shape = screens(row, line, start, disputed, shared, damaged)
        if form(row):
            row_cases.append((line, date, tag, reasons))
        by_group[date, tag, rec, bout].append((start, line, end, shape))

    blocks = {}
    edge_cases = []
    for group, sequence in sorted(by_group.items()):
        sequence.sort()
        ties = Counter(row[0] for row in sequence)
        anchor = sequence[0][0]
        slots = defaultdict(dict)
        for start, line, _, shape in sequence:
            block = math.floor((start - anchor) / 60)
            if shape is not None:
                slots[block][line] = shape
        for prev, cur in itertools.pairwise(sequence):
            a_start, a, a_end, a_shape = prev
            b_start, b, _, b_shape = cur
            left = math.floor((a_start - anchor) / 60)
            right = math.floor((b_start - anchor) / 60)
            reasons = []
            if a_shape is None or b_shape is None:
                reasons.append("ineligible_endpoint")
            if ties[a_start] > 1 or ties[b_start] > 1:
                reasons.append("tied_onset")
            if b_start - a_start > 30:
                reasons.append("over_30s")
            if a_end is not None and a_end >= b_start:
                reasons.append("overlap")
            if left != right or len(slots[left]) < 3:
                reasons.append("unmatched_block")
            edge_cases.append((group[0], a, b, reasons))
            if not reasons:
                _, edges = blocks.setdefault((*group, left), (slots[left], []))
                edges.append((a, b))
    return days, tags, row_cases, edge_cases, blocks


def expect(values):
    return mean(abs(a - b) for a, b in itertools.combinations(values, 2))


def distances(values, edges):
    return sum(abs(values[a] - values[b]) for a, b in edges)


def quantile(values, p):
    ordered = sorted(values)
    lo, fraction = divmod((len(ordered) - 1) * p, 1)
    i = int(lo)
    return ordered[i] + fraction * (ordered[i + 1] - ordered[i])


def analyze(days, tags, row_cases, edge_cases, blocks):
    counts = Counter()
    sums = defaultdict(lambda: [0.0, 0.0])
    case_ids = set()
    for (date, *_), (values, edges) in blocks.items():
        counts[date] += len(edges)
        sums[date][0] += distances(values, edges)
        sums[date][1] += len(edges) * expect(values.values())
        case_ids.update(edges)
    dates = [d for d in days if counts[d] >= 2]
    daily = {d: tuple(x / counts[d] for x in sums[d]) for d in days if counts[d]}
    n = len(dates)
    edges_scored = sum(counts[d] for d in dates)
    rng = random.Random(420631)
    if n:
        actual = mean(daily[d][0] for d in dates)
        rival = mean(daily[d][1] for d in dates)
        improvement = rival - actual
        active_blocks = []
        for (date, *_), (values, edges) in blocks.items():
            if date in dates:
                ids = {line: i for i, line in enumerate(values)}
                pairs = [(ids[a], ids[b]) for a, b in edges]
                active_blocks.append((list(values.values()), pairs, 1 / (n * counts[date])))
        tail = 0
        for _ in range(DRAWS):
            total = 0.0
            for values, pairs, weight in active_blocks:
                rng.shuffle(values)
                total += weight * distances(values, pairs)
            tail += total <= actual + 1e-12
        p = (tail + 1) / (DRAWS + 1)
        rng = random.Random(420632)
        draws = [[], [], []]
        for _ in range(BOOT):
            sample = [daily[d] for d in rng.choices(dates, k=n)]
            seen, null = map(mean, zip(*sample))
            for bag, measure in zip(draws, (seen, null, null - seen)):
                bag.append(measure)
        intervals = [(quantile(bag, 0.025), quantile(bag, 0.975)) for bag in draws]
        omissions = {d: mean(daily[e][1] - daily[e][0] for e in dates if e != d)
                     for d in dates} if n > 1 else {}
    else:
        actual = rival = improvement = p = intervals = None
        omissions = {}
    enough = n >= 6 and edges_scored >= 24
    if enough and improvement >= 0.02 and p <= 0.05 and min(omissions.values()) > 0:
        verdict = "CANDIDATE"
    elif enough and intervals[2][1] < 0.02:
        verdict = "FAILED_TARGET"
    else:
        verdict = "UNRESOLVED"

    scored = []
    for (date, tag, rec, bout, block), (values, edges) in blocks.items():
        null = expect(values.values())
        for a, b in edges:
            d = abs(values[a] - values[b])
            weight = 1 / (n * counts[date]) if date in dates else 0
            scored.append((date, tag, rec, bout, block, a, b, len(values), d, null,
                           weight, null - d))
    edge_cases = [(date, a, b, reasons or ([] if date in dates else ["date_below_two"]))
                  for date, a, b, reasons in edge_cases]
    return dict(verdict=verdict, dates=dates, edge_count=edges_scored, actual=actual,
                rival=rival, gain=improvement, p=p, intervals=intervals, omissions=omissions,
                days={d: (tags.get(d), counts[d], daily.get(d)) for d in days},
                row_cases=sorted(row_cases), edge_cases=edge_cases, cases=scored,
                annotated_edges=len(case_ids), selection_days=len(days))


def self_test():
    edges = [(0, 1), (1, 2), (2, 3)]
    planted = [0.0, 0.0, 1.0, 1.0]
    agreement = [0.0, 2.0, 1.0, 3.0]
    assert expect(planted) > distances(planted, edges) / len(edges)
    assert math.isclose(expect(agreement), distances(agreement, edges) / len(edges))
    empirical_null = mean(distances(x, edges) / len(edges)
                          for x in itertools.permutations(agreement))
    assert math.isclose(empirical_null, expect(agreement))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--audit", help="Write private JSON at this path, or - for stdout")
    args = parser.parse_args()
    self_test()
    data = read_inputs(args.retag)
    main = analyze(*layout(*data))
    restored = analyze(*layout(*data, lift_shared=True))
    if args.audit:
        payload = json.dumps({"primary": main, "restored": restored}, indent=2) + "\n"
        if args.audit == "-":
            print(payload, end="")
            return
        Path(args.audit).write_text(payload, encoding="utf-8", newline="\n")
    print("SYNTHETIC_PASS both contrast and agreement")
    for label, m in (("PRIMARY", main), ("RESTORED_SHARED", restored)):
        print(f"{label} {m['verdict']} dates={len(m['dates'])} edges={m['edge_count']}")
        if m["dates"]:
            print(f"actual={m['actual']:.6f} local_null={m['rival']:.6f} "
                  f"gain={m['gain']:+.6f} p={m['p']:.4f}")
            for name, limits in zip(("actual", "local_null", "gain"), m["intervals"]):
                print(f"{name}_CI [{limits[0]:+.6f}, {limits[1]:+.6f}]")
            if m["omissions"]:
                print("omission_range "
                      f"[{min(m['omissions'].values()):+.6f}, {max(m['omissions'].values()):+.6f}]")
        for date, (tag, n, means) in m["days"].items():
            suffix = f" gain={means[1] - means[0]:+.6f}" if means else ""
            print(f"{date} {tag or '-'} edges={n}{suffix}")
        row_exclusions = Counter(reason for *_, reasons in m["row_cases"] for reason in reasons)
        print(f"row_exclusions {dict(sorted(row_exclusions.items()))}")


if __name__ == "__main__":
    main()
