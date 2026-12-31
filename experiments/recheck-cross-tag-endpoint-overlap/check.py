"""Audit endpoint overlap under common and coda-specific tag shifts."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
TAGS = {
    "119": ("2014-04-29", "ab"),
    "078": ("2015-03-19", "abc"),
    "090": ("2015-03-31", "ab"),
    "091": ("2015-04-01", "ab"),
    "133": ("2016-05-12", "ab"),
}
DATES = {f"sw{pair}{tag}": date for pair, (date, tags) in TAGS.items() for tag in tags}
CONTACT, ANCHOR, WINDOW, MATCH = map(D, (".001", ".0015", ".025", ".005"))
HASHES = {
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "rows": "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
    "shared": "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2",
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "encounters": "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21",
}


@dataclass(frozen=True)
class Coda:
    line: int
    tag: str
    rec: str
    bout: str
    role: int
    times: tuple


@dataclass(frozen=True)
class Route:
    source: tuple
    witness: tuple
    links: tuple

    def order(self):
        return self.source[0].tag, self.witness[0].tag, self.source[0].line, self.source[1].line

    def lines(self):
        return tuple(coda.line for coda in self.source + self.witness)


def checked_rows(path, key, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != HASHES[key]:
        raise ValueError(f"Wrong SHA-256 for {key}")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def whole(value):
    number = D(value)
    if not number.is_finite() or number != number.to_integral_value():
        raise ValueError("Expected integral field")
    return int(number)


def coda(line, row):
    try:
        count, role, start = whole(row["nClicks"]), whole(row["Whale"]), D(row["TsTo"])
        if not 4 <= count <= 41 or role <= 0 or not start.is_finite():
            return None
        times = [start]
        for index in range(1, count):
            gap = D(row[f"ICI{index}"])
            if not gap.is_finite() or gap < D(".015"):
                return None
            times.append(times[-1] + gap)
    except (InvalidOperation, ValueError):
        return None
    rec, bout = row["REC"].strip(), row["Bout"].strip()
    if rec and bout:
        return Coda(line, row["Tag"], rec, bout, role, tuple(times))
    return None


def two_roles(left, right):
    return (left.tag, left.rec, left.bout) == (right.tag, right.rec, right.bout) and left.role != right.role


def maps(items):
    candidates = defaultdict(list)
    for row in items:
        tags = row["tag"], row["other_tag"]
        if row["table"] != "S19A" or not all(tag in DATES for tag in tags):
            continue
        if tags[0] == tags[1] or DATES[tags[0]] != DATES[tags[1]]:
            continue
        left, right = int(row["line"]), int(row["other_line"])
        clean = row["part"] == "0" and not row["click_twice"].strip()
        candidates[left, tags[1]].append((right, tags[0], clean))
        candidates[right, tags[0]].append((left, tags[1], clean))
    peer = defaultdict(dict)
    for (left, dest), matches in candidates.items():
        if len(matches) == 1:
            right, origin, clean = matches[0]
            if clean and candidates[right, origin] == [(left, dest, True)]:
                peer[left][dest] = right

    group = {}
    for line in tuple(peer):
        if line in group:
            continue
        pending = [line]
        members = {line}
        while pending:
            for other in peer[pending.pop()].values():
                if other not in members:
                    members.add(other)
                    pending.append(other)
        for member in members:
            group[member] = frozenset(members)
    return peer, group


def shared_marks(items):
    marks, pairs = defaultdict(set), defaultdict(list)
    for row in items:
        if row["table"] != "S19A":
            continue
        a, b = int(row["line"]), int(row["other_line"])
        i, j = int(row["click"]) - 1, int(row["other_click"]) - 1
        marks[a].add(i)
        marks[b].add(j)
        if a > b:
            a, b, i, j = b, a, j, i
        pairs[a, b].append((i, j))
    return marks, pairs


def span(pair, shift=D(0)):
    left, right = (row.times for row in pair)
    return min(left[-1], right[-1] + shift) - max(left[0], right[0] + shift)


def category(value):
    if value > CONTACT:
        return "overlap"
    if value < -CONTACT:
        return "gap"
    return "contact"


def boundary_marks(left, right, marks):
    return tuple(
        (i, j) for i, j in marks
        if i in (0, len(left.times) - 1) or j in (0, len(right.times) - 1)
    )


def route_options(source, clicks, valid, raw, peer, group):
    a, b = source
    if not two_roles(a, b) or group.get(a.line) == group.get(b.line):
        return []
    groups = (group.get(a.line, ()), group.get(b.line, ()))
    if any(len({raw[line]["Tag"] for line in members}) != len(members) for members in groups):
        return []
    options = []
    for tag in peer[a.line].keys() & peer[b.line].keys():
        x, y = valid.get(peer[a.line][tag]), valid.get(peer[b.line][tag])
        if x is None or y is None or not two_roles(x, y):
            continue
        if len(a.times) == len(x.times) and len(b.times) == len(y.times):
            options.append(Route(source, (x, y), clicks))
    return options


def pick_routes(routes, group):
    chosen = {}
    for route in sorted(routes, key=Route.order):
        left, right = route.source
        key = frozenset((group[left.line], group[right.line]))
        chosen.setdefault(key, route)
    return list(chosen.values())


def anchors(source, witness, marks):
    shifts = [
        source.times[i] - witness.times[i] for i in range(1, len(source.times) - 1)
        if i not in marks[source.line] and i not in marks[witness.line]
    ]
    if len(shifts) < 2:
        return None
    center = median(shifts)
    if any(abs(value - center) > ANCHOR for value in shifts):
        return None
    return center, min(shifts) - ANCHOR, max(shifts) + ANCHOR


def envelope(pair, first, second):
    center_a, low_a, high_a = first
    center_b, low_b, high_b = second
    lower, upper = low_b - high_a, high_b - low_a
    a, b = (item.times for item in pair)
    middle = (a[0] + a[-1] - b[0] - b[-1]) / 2
    best = min(upper, max(lower, middle))
    return span(pair, center_b - center_a), min(span(pair, lower), span(pair, upper)), span(pair, best)


def evaluate(route, flags, marks):
    source_margin = span(route.source)
    case = {
        "date": DATES[route.source[0].tag], "lines": route.lines(), "links": route.links,
        "source": str(source_margin),
    }
    if any(line in flags for line in case["lines"]):
        return dict(case, gate="flag")
    fitted = [anchors(a, b, marks) for a, b in zip(route.source, route.witness)]
    if any(item is None for item in fitted):
        return dict(case, gate="anchor")
    a, b = route.witness
    if any({0, len(item.times) - 1} & marks[item.line] for item in (a, b)):
        return dict(case, gate="witness-shared")
    if any(abs(a.times[i] - b.times[j]) <= CONTACT for i, j in route.links):
        return dict(case, gate="witness-close")
    point, low, high = envelope(route.witness, *fitted)
    return dict(case, gate="scored", witness=str(span(route.witness)),
                point=str(point), low=str(low), high=str(high))


def gate_counts(cases):
    return " ".join(f"{gate}={count}" for gate, count in sorted(Counter(c["gate"] for c in cases).items()))


def compare(cases):
    cross = Counter()
    totals = Counter()
    for case in cases:
        if case["gate"] != "scored":
            continue
        source, witness, point, low, high = (D(case[key]) for key in ("source", "witness", "point", "low", "high"))
        src, alt, mid, bottom, top = map(category, (source, witness, point, low, high))
        cross[src, alt, mid, bottom if bottom == top else "mixed"] += 1
        totals.update(["scored"])
        for name, value in zip(("source", "witness", "point"), (source, witness, point)):
            totals[f"{name}_strict"] += value > 0
        if src == "contact" and alt != "contact":
            totals["contact_definite_witness"] += 1
            totals["contact_definite_projection"] += bottom == top and bottom != "contact"
        if alt != "contact" and src != alt:
            totals["disagreements"] += 1
            admits = ((src == "gap" and low < -CONTACT) or
                      (src == "overlap" and high > CONTACT) or
                      (src == "contact" and low <= CONTACT and high >= -CONTACT))
            key = "compatible" if admits else "robust" if bottom == top else "mixed_exclusion"
            totals[key] += 1
    return totals, cross


def summarize(label, cases):
    data, cross = compare(cases)
    keys = ("scored", "source_strict", "witness_strict", "point_strict", "contact_definite_witness",
            "contact_definite_projection", "disagreements", "compatible", "robust", "mixed_exclusion")
    print(label + ": " + " ".join(f"{key}={data[key]}" for key in keys))
    for matrix, count in sorted(cross.items()):
        print(f"  {' -> '.join(matrix)}: {count}")


def control_candidates(valid, marks, peer, group, raw):
    by_scope = defaultdict(list)
    for row in valid.values():
        if row.line in group and not marks[row.line]:
            by_scope[row.tag, row.rec, row.bout].append(row)
    for local in by_scope.values():
        for left, right in combinations(local, 2):
            if abs(span((left, right))) > WINDOW:
                continue
            for route in route_options((left, right), (), valid, raw, peer, group):
                if not any(marks[coda.line] for coda in route.witness):
                    yield route


def match_controls(routes, controls, flags, marks, group):
    by_scope = defaultdict(list)
    for route in controls:
        case = evaluate(route, flags, marks)
        if case["gate"] == "scored":
            src, dst = route.source[0], route.witness[0]
            by_scope[src.tag, dst.tag, src.rec, src.bout].append((route, case))
    matched, used = [], set()
    for route in sorted(routes, key=lambda r: (DATES[r.source[0].tag], r.order())):
        src, dst = route.source[0], route.witness[0]
        target = span(route.source)
        choices = []
        for candidate, result in by_scope[src.tag, dst.tag, src.rec, src.bout]:
            key = frozenset(group[coda.line] for coda in candidate.source)
            diff = abs(D(result["source"]) - target)
            if key not in used and diff <= MATCH:
                choices.append((diff, candidate.lines(), key, result))
        if choices:
            _, _, key, result = min(choices, key=lambda item: item[:2])
            used.add(key)
            matched.append(dict(result, focal=route.lines()))
    return matched


def run(args):
    raw = dict(enumerate(checked_rows(args.retag, "retag"), 2))
    flags = {int(item["line"]) for item in checked_rows(args.flags, "rows")}
    if len(flags) != 76:
        raise ValueError("Expected 76 published exclusion locators")
    tools = ROOT / "tools"
    register = checked_rows(tools / "encounters.csv", "encounters", normalize=True)
    bound = {f"sw{view.split(':')[1]}": row["date"] for row in register
             for view in row["views"].split() if view.startswith("S19A:")}
    if any(bound.get(tag) != date for tag, date in DATES.items()):
        raise ValueError("Unexpected encounter register")
    marks, pairs = shared_marks(checked_rows(tools / "shared-clicks.csv", "shared", normalize=True))
    peer, group = maps(checked_rows(tools / "coda-pairs.csv", "pairs", normalize=True))
    valid = {line: parsed for line, item in raw.items() if item["Tag"] in DATES
             if (parsed := coda(line, item)) is not None}

    gates, options, excluded = Counter(), [], []
    for (i, j), indices in sorted(pairs.items()):
        if raw[i]["Tag"] not in DATES:
            continue
        gates["shared_pairs"] += 1
        left, right = valid.get(i), valid.get(j)
        reason = "invalid_or_same_role"
        if left and right and two_roles(left, right):
            reason = "outside_boundary"
            clicks = boundary_marks(left, right, indices)
            if clicks and abs(span((left, right))) <= WINDOW:
                routes = route_options((left, right), clicks, valid, raw, peer, group)
                if routes:
                    options.extend(routes)
                    reason = "with_route"
                else:
                    reason = "without_route"
        gates[reason] += 1
        if reason != "with_route":
            excluded.append(dict(lines=(i, j), reason=reason))
    chosen = pick_routes(options, group)
    skipped = [route.lines() for route in options if route not in chosen]
    cases = [evaluate(route, flags, marks) for route in chosen]
    unmasked = [evaluate(route, set(), marks) for route in chosen]
    hit_rows = {line for route in chosen for line in route.lines() if line in flags}
    controls = match_controls(
        [route for route, case in zip(chosen, cases) if case["gate"] != "flag"],
        control_candidates(valid, marks, peer, group, raw), flags, marks, group,
    )

    print("roster: " + " ".join(f"{key}={gates[key]}" for key in
          ("shared_pairs", "invalid_or_same_role", "outside_boundary", "without_route", "with_route"))
          + f" route_options={len(options)} unique_routes={len(chosen)}")
    print(f"masked gates: {gate_counts(cases)}; flagged_rows={len(hit_rows)}")
    print(f"unmasked gates: {gate_counts(unmasked)}")
    summarize("all shared", cases)
    summarize(f"matched controls ({len(controls)}/{len(chosen) - sum(c['gate'] == 'flag' for c in cases)})", controls)
    for date in sorted(set(DATES.values())):
        on_date = [c for c in cases if c["date"] == date]
        print(f"{date}: {len(on_date)} routes; {gate_counts(on_date)}")
        summarize(date, on_date)
    date_scores = Counter(c["date"] for c in cases if c["gate"] == "scored")
    if date_scores:
        dominant = min(date_scores, key=lambda date: (-date_scores[date], date))
        summarize(f"omit {dominant}", [c for c in cases if c["date"] != dominant])
    summarize("omit 090/091", [c for c in cases if c["date"] not in ("2015-03-31", "2015-04-01")])
    if args.cases:
        args.cases.write_text(json.dumps({
            "cases": cases, "unmasked": unmasked, "controls": controls, "excluded": excluded,
            "skipped": skipped, "roster": dict(gates),
        }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--flags", type=Path, required=True)
    parser.add_argument("--cases", type=Path, help="Optional private audit JSON with source locators")
    run(parser.parse_args())
