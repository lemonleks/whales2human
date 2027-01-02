import argparse
import bisect
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import product
from pathlib import Path

NS = 1_000_000_000
MS = NS // 1000
PAIRS = (("sw119a", "sw119b", 2014), ("sw078a", "sw078c", 2015),
         ("sw090a", "sw090b", 2015), ("sw091a", "sw091b", 2015))
GROUP = {"sw119a": "2014-04-29", "sw078a": "2015-03-19",
         "sw090a": "2015-03-31/2015-04-01", "sw091a": "2015-03-31/2015-04-01"}
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"unexpected input version: {path}")


def number(raw, scale=1):
    try:
        value = Decimal(raw) * scale
        if value.is_finite():
            if scale != 1 or value == value.to_integral_value():
                return round(value)
    except InvalidOperation:
        return None


@dataclass(frozen=True, slots=True)
class Mark:
    line: int
    start: int
    count: int | None
    gaps: tuple
    clicks: tuple
    scope: tuple
    role: int | None

    @property
    def end(self):
        return self.clicks[-1]

    @property
    def usable(self):
        return self.count is not None and 4 <= self.count <= 41 and len(self.clicks) == self.count


class Stream:
    def __init__(self, rows, cutoff=None):
        self.rows = sorted((row for row in rows if cutoff is None or row.start <= cutoff),
                           key=lambda row: (row.start, row.line))
        self.starts = [row.start for row in self.rows]
        self.ties = Counter(self.starts)
        points = sorted((time, row.line) for row in self.rows for time in row.clicks
                        if cutoff is None or time <= cutoff)
        self.clicks = points
        self.times = [time for time, _ in points]

    def clear(self, row, through):
        if self.ties[row.start] != 1:
            return False
        for time in row.clicks:
            lo = bisect.bisect_left(self.times, time - 2 * MS)
            hi = bisect.bisect_right(self.times, min(time + 2 * MS, through))
            if any(line != row.line for _, line in self.clicks[lo:hi]):
                return False
        return True

    def preceding(self, cue):
        i = bisect.bisect_left(self.starts, cue.start)
        return tuple(reversed(self.rows[max(0, i - 2):i]))

    def within(self, lo, hi):
        left = bisect.bisect_left(self.starts, lo)
        right = bisect.bisect_right(self.starts, hi)
        return self.rows[left:right]


def read_rows(path):
    tags = {tag for a, b, _ in PAIRS for tag in (a, b)}
    marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as data:
        for line, item in enumerate(csv.DictReader(data), 2):
            tag = item["Tag"]
            if tag not in tags:
                continue
            start = number(item["TsTo"], NS)
            if start is None:
                raise ValueError(f"bad onset at source line {line}")
            count = number(item["nClicks"])
            clicks = [start]
            gaps = []
            for i in range(1, min(count or 0, 41)):
                gap = number(item[f"ICI{i}"], NS)
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
                clicks.append(clicks[-1] + gap)
            marks[tag].append(Mark(line, start, count, tuple(gaps), tuple(clicks),
                                   (item["REC"].strip(), number(item["Bout"])), number(item["Whale"])))
    if set(marks) != tags:
        raise ValueError(f"missing tag(s): {tags - set(marks)}")
    return {tag: Stream(rows) for tag, rows in marks.items()}


def read_bounds(path):
    with path.open(encoding="utf-8-sig", newline="") as data:
        return {row["tag"]: (number(row["on_whale_s"], NS), number(row["off_whale_s"], NS))
                for row in csv.DictReader(data)}


def attachment(bounds, tags, year, older, through):
    statuses = []
    for tag, lower, upper in zip(tags, older, through):
        start, end = bounds.get(f"sw{year % 100:02d}_{tag[2:]}", (None, None))
        if (start is not None and lower < start) or (end is not None and upper > end):
            statuses.append("outside")
        elif start is None or end is None:
            statuses.append("unresolved")
        else:
            statuses.append("inside")
    return next((kind for kind in ("outside", "unresolved") if kind in statuses), "inside")


def valid_scope(row):
    return bool(row.scope[0]) and row.scope[1] is not None


def same_shape(a, b, tolerance):
    return a.count == b.count and all(abs(x - y) <= tolerance for x, y in zip(a.gaps, b.gaps))


def graph(left, right, offset, time_tol, shape_tol):
    return [(a.line, b.line) for a, b in product(left, right)
            if abs(b.start - a.start - offset) <= time_tol and same_shape(a, b, shape_tol)]


def mutual(edges):
    a_degree = Counter(a for a, _ in edges)
    b_degree = Counter(b for _, b in edges)
    return {(a, b) for a, b in edges if a_degree[a] == b_degree[b] == 1}


def prepare(stream, cue):
    history = stream.preceding(cue)
    prior = [row for row in stream.within(cue.start - 60 * NS, cue.start)
             if row.scope == cue.scope and row.usable and row.end < cue.start and stream.clear(row, cue.end)]
    return history, prior


def history_reason(stream, cue, slots):
    if len(slots) < 2:
        return "missing_history"
    recent, old = slots
    if old.start < cue.start - 8 * NS:
        return "old_history"
    if any(row.scope != cue.scope for row in slots):
        return "history_scope"
    if any(not row.usable for row in slots):
        return "bad_history"
    if any(stream.ties[row.start] != 1 for row in slots):
        return "tied_history"
    if old.end >= recent.start or recent.end >= cue.start:
        return "overlap_history"
    if any(not stream.clear(row, cue.end) for row in slots):
        return "competing_history"
    return "ok"


def credits(cue, marks):
    if any(row.role is None or row.role <= 0 for row in (cue, *marks)):
        return None
    return tuple(row.role != cue.role for row in marks)


def choose(bits):
    if bits is None:
        return None
    return next((i for i, diff in enumerate(bits) if diff), None)


def pattern(roles, counts):
    slots = [choose(bits) for bits in roles]
    if slots == [None, None]:
        return "neither"
    if None in slots:
        return "one"
    if slots[0] == slots[1]:
        return "same_slot"
    if counts[0] == counts[1]:
        return "different_slot_same_count"
    return "different_count"


def cue_pairs(a, b, time_tol, shape_tol, tally):
    pa = {row: prepare(a, row) for row in a.rows if row.usable and valid_scope(row) and a.clear(row, row.end)}
    pb = {row: prepare(b, row) for row in b.rows if row.usable and valid_scope(row) and b.clear(row, row.end)}
    tally["raw_a"], tally["raw_b"] = len(a.rows), len(b.rows)
    tally["usable_clean_scoped_a"], tally["usable_clean_scoped_b"] = len(pa), len(pb)
    by_count = defaultdict(list)
    for row in pb:
        by_count[row.count].append(row)
    edges = {}
    for x, (hx, px) in pa.items():
        for y in by_count[x.count]:
            if not same_shape(x, y, shape_tol):
                continue
            tally["clean_shape_pairs"] += 1
            hy, py = pb[y]
            links = mutual(graph(px, py, y.start - x.start, time_tol, shape_tol))
            exclude_a = {r.line for r in hx}
            exclude_b = {r.line for r in hy}
            if sum(i not in exclude_a and j not in exclude_b for i, j in links) >= 2:
                edges[x.line, y.line] = (x, y, hx, hy, links, px, py)
    tally["clock_supported_pairs"] = len(edges)
    kept = mutual(edges)
    tally["unique_pairs"] = len(kept)
    return [edges[key] for key in sorted(kept)]


def next_mark(stream, cue):
    horizon = cue.end + 8 * NS
    i = bisect.bisect_right(stream.starts, cue.start)
    if i == len(stream.rows):
        return "missing_target", None
    row = stream.rows[i]
    if row.start <= cue.end:
        return "early_target", row
    if row.scope != cue.scope:
        return "target_scope", row
    if row.start > horizon:
        return "late_target", row
    if stream.ties[row.start] != 1:
        return "tied_target", row
    if not row.usable:
        return "bad_target", row
    if row.end > horizon:
        return "late_target", row
    if not stream.clear(row, horizon):
        return "competing_target", row
    return "ok", row


def possible_targets(stream, cue):
    horizon = cue.end + 8 * NS
    return [row for row in stream.within(cue.end + 1, horizon)
            if row.scope == cue.scope and row.usable and row.end <= horizon and stream.clear(row, horizon)]


def shifted_check(a, b, x, y, px, py, tx, ty, time_tol, shape_tol):
    result = []
    for shift in (-NS, NS):
        offset = y.start - x.start + shift
        history_edges = graph(px, py, offset, time_tol, shape_tol)
        first_edges = []
        if tx is not None and ty is not None:
            first_edges = [(i, j) for i, j in graph(possible_targets(a, x), possible_targets(b, y),
                                                    offset, time_tol, shape_tol)
                           if i == tx.line or j == ty.line]
        result.append((history_edges, first_edges))
    return result


def check_prefix(stream, cue, base_slots):
    cropped = Stream(stream.rows, cue.end)
    perturbed = Stream([*cropped.rows, Mark(-1, cue.end + 1, 1, (), (cue.end + 1,), cue.scope, 1)])
    for variant in (cropped, perturbed):
        slots, past = prepare(variant, cue)
        if not (slots == base_slots and past == prepare(stream, cue)[1]
                and history_reason(variant, cue, slots) == "ok"
                and variant.clear(cue, cue.end) and credits(cue, slots) == credits(cue, base_slots)):
            raise AssertionError("issue changes when later marks are removed or perturbed")
    exact = Stream([*cropped.rows, Mark(-1, cue.end, 1, (), (cue.end,), cue.scope, 1)])
    slots, past = prepare(exact, cue)
    if slots != base_slots or past != prepare(stream, cue)[1] or exact.clear(cue, cue.end):
        raise AssertionError("a mark at issue should only veto this cue")


def run_pair(a, b, tags, year, bounds, time_tol, shape_tol):
    tally = Counter()
    cases = []
    for x, y, hx, hy, links, px, py in cue_pairs(a, b, time_tol, shape_tol, tally):
        record = {"cue": (x.line, y.line), "history": [[r.line for r in hx], [r.line for r in hy]],
                  "scope": (x.scope, y.scope)}
        hstatus = (history_reason(a, x, hx), history_reason(b, y, hy))
        hlinks = [(left.line, right.line) for left, right in zip(hx, hy)]
        tally.update(f"history_{side}_{reason}" for side, reason in zip("ab", hstatus))
        record["history_status"] = hstatus
        cases.append(record)
        if hstatus != ("ok", "ok"):
            continue
        if not all(link in links for link in hlinks):
            tally["unlinked_history"] += 1
            record["history_status"] = ("unlinked", "unlinked")
            continue
        check_prefix(a, x, hx)
        check_prefix(b, y, hy)
        roles, counts = (credits(x, hx), credits(y, hy)), (hx[0].count, hx[1].count)
        state = pattern(roles, counts)
        tally["common_prefix"] += 1
        ix = [choose(bits) for bits in roles]
        record.update(state=state, roles=roles, counts=counts, onset=x.start, prediction=[
            None if k is None else counts[k] for k in ix
        ], attachment=attachment(bounds, tags, year, [hx[1].start, hy[1].start], [x.end, y.end]))
        ra, tx = next_mark(a, x)
        rb, ty = next_mark(b, y)
        record["target_status"] = (ra, rb)
        tally.update(f"target_{side}_{reason}" for side, reason in zip("ab", (ra, rb)))
        record["next"] = [None if target is None else target.line for target in (tx, ty)]
        shifted = shifted_check(a, b, x, y, px, py, tx, ty, time_tol, shape_tol)
        record["shifts"] = [
            {"history_edges": len(h), "focal_history_edges": len(set(hlinks).intersection(h)),
             "target_edges": len(t)} for h, t in shifted
        ]
        if (ra, rb) != ("ok", "ok"):
            continue
        target_edges = graph(possible_targets(a, x), possible_targets(b, y), y.start - x.start, time_tol, shape_tol)
        if (tx.line, ty.line) not in mutual(target_edges):
            record["target_status"] = ("unlinked", "unlinked")
            tally["unlinked_target"] += 1
            continue
        tally["linked_target"] += 1
        record["target_count"] = tx.count
        record["target_attachment"] = attachment(bounds, tags, year, [hx[1].start, hy[1].start], [tx.end, ty.end])
    return dict(tally), cases


def summarize(cases):
    prefixes = [case for case in cases if "state" in case]
    linked = [case for case in prefixes if "target_count" in case]
    both = [case for case in linked if None not in case["prediction"]]
    inside = [case for case in both if case["target_attachment"] == "inside"]
    tally = Counter()
    for case in prefixes:
        tally[f"prefix_{case['state']}"] += 1
        tally[f"prefix_attachment_{case['attachment']}"] += 1
        tally[f"role_missing_{sum(bits is None for bits in case['roles'])}"] += 1
        for side, bits in zip("ab", case["roles"]):
            if bits == (False, False):
                tally[f"no_other_role_{side}"] += 1
        for shift, state in zip(("minus", "plus"), case["shifts"]):
            for kind, count in state.items():
                tally[f"shift_{shift}_{kind}"] += count
    tally["common_prefix"] = len(prefixes)
    tally["linked_target"] = len(linked)
    tally["both_issued_scored"] = len(both)
    tally["h1_errors_all_linked"] = sum(case["counts"][0] != case["target_count"] for case in linked)
    for case in linked:
        tally[f"linked_{case['state']}"] += 1
        tally[f"linked_attachment_{case['target_attachment']}"] += 1
    for name, panel in (("all", both), ("inside", inside)):
        tally[f"{name}_n"] = len(panel)
        for case in panel:
            a, b = (p != case["target_count"] for p in case["prediction"])
            tally[f"{name}_a_bad"] += a
            tally[f"{name}_b_bad"] += b
            tally[f"{name}_h1_bad"] += case["counts"][0] != case["target_count"]
            tally[f"{name}_{int(a) + int(b)}_wrong"] += 1
    scopes = defaultdict(list)
    for case in prefixes:
        if None not in case["roles"]:
            scopes[(case["tags"], *map(tuple, case["scope"]))].append(case)
    observed = Counter()
    expected = defaultdict(Fraction)
    for rows in scopes.values():
        n = len(rows)
        if n == 1:
            tally["rotation_singletons"] += 1
            continue
        tally["rotatable"] += n
        rows.sort(key=lambda row: (row["onset"], row["cue"][0]))
        for i, row in enumerate(rows):
            observed[row["state"]] += 1
            for j in range(n):
                bits = (row["roles"][0], rows[(i + j) % n]["roles"][1])
                expected[pattern(bits, row["counts"])] += Fraction(1, n)
    return {"n": dict(tally), "rotation_observed": dict(observed),
            "rotation_expected": {key: str(value) for key, value in expected.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("deployments", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    checked(args.retag, RETAG)
    checked(args.deployments, DEPLOY)
    streams = read_rows(args.retag)
    bounds = read_bounds(args.deployments)
    result = {}
    by_setting = {}
    for name, time_tol, shape_tol in (("primary", 100 * MS, 2 * MS), ("tight", 50 * MS, MS)):
        groups = defaultdict(list)
        pair_tallies = {}
        all_cases = []
        for a, b, year in PAIRS:
            tally, cases = run_pair(streams[a], streams[b], (a, b), year, bounds, time_tol, shape_tol)
            for case in cases:
                case["tags"] = (a, b)
                case["group"] = GROUP[a]
            pair_tallies[f"{a}/{b}"] = tally
            groups[GROUP[a]].extend(cases)
            all_cases.extend(cases)
        result[name] = {"pairs": pair_tallies, "all": summarize(all_cases),
                        "groups": {g: summarize(cases) for g, cases in groups.items()},
                        "drop": {g: summarize([r for r in all_cases if r["group"] != g]) for g in groups}}
        by_setting[name] = all_cases
    key = lambda r: (r["tags"], tuple(r["cue"]), tuple(map(tuple, r["history"])))
    robust = {key(r) for r in by_setting["tight"] if r.get("state") == "different_count"
              and not any(s["focal_history_edges"] for s in r["shifts"])}
    result["robust_flips"] = sum(
        r.get("state") == "different_count" and key(r) in robust
        and not any(s["focal_history_edges"] for s in r["shifts"]) for r in by_setting["primary"]
    )
    if args.cases:
        args.cases.write_text(json.dumps(by_setting, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
