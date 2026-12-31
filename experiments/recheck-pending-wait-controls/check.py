"""Recompute fixed-case bounds on the published pending-click controls."""
import argparse
from collections import Counter, defaultdict, deque
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import io
from pathlib import Path
from statistics import mean
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
BLOBS = {
    "cases.tsv": "1654920f0f3a6ed530b84dca0e8c6c727bd1ddfb",
    "risk_sets.tsv": "d5e199c88a7bdcd58129aebfd65786c0478ce38e",
}
REPAIR_HASH = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
TOLERANCE = Fraction(1, 1_000_000)


def read_blob(name):
    path = f"{BASE}:experiments/coda-in-progress/results/{name}"
    blob = subprocess.check_output(["git", "rev-parse", path], text=True).strip()
    assert blob == BLOBS[name], name
    data = subprocess.check_output(["git", "cat-file", "blob", blob])
    return list(csv.DictReader(io.StringIO(data.decode()), delimiter="\t"))


@dataclass(frozen=True)
class Choice:
    rank: int
    value: Fraction


@dataclass(frozen=True)
class Case:
    recipient: int
    entry: int
    group: str
    value: Fraction
    choices: dict[int, Choice]


def wait_score(row):
    capped_wait = Fraction(row["through400_ms"])
    assert 0 <= capped_wait <= 400
    if row["listed"] == "0":
        assert capped_wait == 400 and row["by100"] == "0", row
    # A wait printed exactly at 100 ms can lie on either side before rounding.
    if capped_wait != 100:
        assert (capped_wait < 100) == (row["by100"] == "1"), row
    return max(Fraction(0), capped_wait - 100)


def load_cases():
    risk = defaultdict(list)
    for row in read_blob("risk_sets.tsv"):
        risk[int(row["case"])].append(row)
    groups = {}
    cases = {}
    unmatched = []
    for row in read_blob("cases.tsv"):
        if row["panel"] != "wearer":
            continue
        recipient = int(row["recipient"])
        assert recipient not in cases and recipient not in unmatched
        if not row["controls"]:
            unmatched.append(recipient)
            assert not row["difference"]
            continue
        head, *peers = risk.pop(recipient)
        ids = list(map(int, row["controls"].split(",")))
        assert int(head["row"]) == recipient and head["kind"] == "case"
        assert all(r["k"] == row["k"] for r in [head, *peers])
        assert 1 <= len(ids) <= 5 and len(set(ids)) == len(ids)
        assert [int(r["row"]) for r in peers] == ids
        assert all(r["kind"] == "control" for r in peers)
        for control in ids:
            assert control != recipient
            assert groups.setdefault(control, row["group"]) == row["group"]
        choices = {
            control: Choice(rank, wait_score(peer))
            for rank, (control, peer) in enumerate(zip(ids, peers), 1)
        }
        case = Case(recipient, int(row["entry"]), row["group"], wait_score(head), choices)
        assert abs(case.value - Fraction(row["measure"])) <= TOLERANCE
        assert abs(all_controls(case) - Fraction(row["difference"])) <= TOLERANCE
        cases[recipient] = case
    assert not risk
    assert len(unmatched) == 5 and len(cases) == 102
    assert sum(len(c.choices) for c in cases.values()) == 404
    return cases, unmatched


def all_controls(case):
    return case.value - mean(choice.value for choice in case.choices.values())


@dataclass
class Arc:
    to: tuple
    back: int
    capacity: int
    cost: Fraction


def assign(cases, cap, objective):
    """Successive shortest augmenting paths, with exact rational costs."""
    source, sink = ("source",), ("sink",)
    graph = defaultdict(list)

    def add(start, end, capacity, cost=0):
        graph[start].append(Arc(end, len(graph[end]), capacity, cost))
        graph[end].append(Arc(start, len(graph[start]) - 1, 0, -cost))

    controls = sorted({row for case in cases for row in case.choices})
    for case in sorted(cases, key=lambda c: c.recipient):
        node = ("case", case.recipient)
        add(source, node, 1)
        for row in sorted(case.choices):
            add(node, ("control", row), 1, objective(case.choices[row]))
    for row in controls:
        add(("control", row), sink, cap)
    while True:
        costs, parent = {source: 0}, {}
        active = deque([source])
        queued = {source}
        while active:
            node = active.popleft()
            queued.remove(node)
            for index, edge in enumerate(graph[node]):
                cost = costs[node] + edge.cost
                if not edge.capacity or (edge.to in costs and costs[edge.to] <= cost):
                    continue
                parent[edge.to] = (node, index)
                costs[edge.to] = cost
                if edge.to not in queued:
                    active.append(edge.to)
                    queued.add(edge.to)
        if sink not in parent:
            break
        end = sink
        while end != source:
            start, index = parent[end]
            edge = graph[start][index]
            edge.capacity -= 1
            graph[end][edge.back].capacity += 1
            end = start
    assignments = {}
    for case in cases:
        node = ("case", case.recipient)
        for edge in graph[node]:
            if edge.to[0] == "control" and edge.capacity == 0:
                assert case.recipient not in assignments
                assignments[case.recipient] = edge.to[1]
    return assignments


def zero(_):
    return 0


def minimum_contrast(choice):
    return -choice.value


def maximum_contrast(choice):
    return choice.value


def rank_cost(choice):
    return choice.rank


def verify_assignment(cases, pairs, cap, objective):
    """Verify with alternating control exchanges, without the solver graph."""
    occupied = defaultdict(list)
    for case in cases:
        chosen = pairs[case.recipient]
        assert chosen in case.choices
        occupied[chosen].append(case)
    assert max(map(len, occupied.values())) <= cap
    controls = {row for case in cases for row in case.choices}
    # Each case's alternate control is an exchange away from its current
    # control. Node 0 closes exchanges that transfer a unit into spare space.
    exchanges = []
    for row in sorted(controls):
        if occupied[row]:
            exchanges.append((0, row, 0))
        if len(occupied[row]) < cap:
            exchanges.append((row, 0, 0))
        for case in occupied[row]:
            selected_cost = objective(case.choices[row])
            for alternate, choice in case.choices.items():
                exchanges.append((row, alternate, objective(choice) - selected_cost))
    # A feasible potential for every edge proves that there is no
    # cost-decreasing cyclic exchange or transfer of occupancy.
    potential = dict.fromkeys(controls | {0}, 0)
    for _ in potential:
        changed = False
        for start, end, cost in exchanges:
            bound = potential[start] + cost
            if bound < potential[end]:
                potential[end] = bound
                changed = True
        if not changed:
            return
    raise ArithmeticError("Cost-decreasing exchange in proposed optimum")


def deficient_set(cases, assignments, cap):
    """Construct and check a Hall deficiency from a partial matching."""
    selected_by = defaultdict(set)
    for case, row in assignments.items():
        selected_by[row].add(case)
    by_id = {case.recipient: case for case in cases}
    reachable_cases = set(by_id) - assignments.keys()
    reachable_rows = set()
    active = deque(sorted(reachable_cases))
    while active:
        for row in by_id[active.popleft()].choices:
            if row in reachable_rows:
                continue
            reachable_rows.add(row)
            for case in selected_by[row] - reachable_cases:
                reachable_cases.add(case)
                active.append(case)
    assert len(reachable_cases) - cap * len(reachable_rows) == len(cases) - len(assignments)
    return sorted(reachable_cases), sorted(reachable_rows)


def bounds(cases, cap):
    scores = []
    pairs_by_objective = []
    for objective in (minimum_contrast, rank_cost, maximum_contrast):
        pairs = assign(cases, cap, objective)
        assert len(pairs) == len(cases)
        verify_assignment(cases, pairs, cap, objective)
        scores.append(mean(c.value - c.choices[pairs[c.recipient]].value for c in cases))
        pairs_by_objective.append(pairs)
    lower, ranked, upper = scores
    assert lower <= ranked <= upper
    return scores, pairs_by_objective


def group_cases(cases):
    groups = defaultdict(list)
    for case in cases.values():
        groups[case.group].append(case)
    return dict(sorted(groups.items()))


def span(lower, upper):
    return f"[{float(lower):+.6f}, {float(upper):+.6f}]"


def summarize(label, cases, witnesses, reference_cap=None):
    groups = group_cases(cases)
    if not groups:
        print(f"{label}: undefined, no cases")
        return None
    original = {group: mean(map(all_controls, members)) for group, members in groups.items()}
    single = {g: assign(members, 1, zero) for g, members in groups.items()}
    one_use = sum(map(len, single.values()))
    for group, members in groups.items():
        if len(single[group]) != len(members):
            left, right = deficient_set(members, single[group], 1)
            print(f"{label} single-use deficiency {group}: {len(left)} cases, {len(right)} controls")
            if witnesses:
                print(f"  cases {left}, controls {right}")
    cap = 1
    while any(len(assign(members, cap, zero)) != len(members) for members in groups.values()):
        cap += 1
    if cap > 1:
        for group, members in groups.items():
            previous = assign(members, cap - 1, zero)
            if len(previous) < len(members):
                left, right = deficient_set(members, previous, cap - 1)
                print(f"{label} cap={cap-1} deficiency {group}: {len(left)} cases, "
                      f"{len(right)} controls, {len(previous)}/{len(members)} assigned")
                if witnesses:
                    print(f"  cases {left}, controls {right}")
    print(f"{label}: {len(cases)} cases, {len(groups)} groups, one-use {one_use}/{len(cases)}, "
          f"minimum full-coverage cap {cap}")
    if label == "released":
        assert f"{float(mean(original.values())):.6f}" == "-0.516184"
    by_group = {}
    unrestricted = {}
    for group, members in groups.items():
        scores, assignments = bounds(members, cap)
        by_group[group] = scores
        unrestricted[group] = (
            mean(c.value - max(choice.value for choice in c.choices.values()) for c in members),
            mean(c.value - min(choice.value for choice in c.choices.values()) for c in members),
        )
        assert unrestricted[group][0] <= scores[0] <= scores[2] <= unrestricted[group][1]
        print(f"  {group}: n={len(members)}, original {float(original[group]):+.6f}, "
              f"rank {float(scores[1]):+.6f}, bounds {span(scores[0], scores[2])}")
        if witnesses:
            for name, assignment in zip(("lower", "rank", "upper"), assignments):
                print(f"  {name} assignment {sorted(assignment.items())}")
    lower, ranked, upper = [mean(column) for column in zip(*by_group.values())]
    print(f"{label} contrast ms: original {float(mean(original.values())):+.6f}, "
          f"rank {float(ranked):+.6f}, bounds {span(lower, upper)}")
    print(f"{label} unrestricted bounds ms: {span(*map(mean, zip(*unrestricted.values())))}")
    dominant = min(groups, key=lambda group: (-len(groups[group]), group))
    for omitted in groups:
        rest = [scores for group, scores in by_group.items() if group != omitted]
        if rest:
            below, _, above = [mean(column) for column in zip(*rest)]
            marker = " (largest group)" if omitted == dominant else ""
            print(f"  omit {omitted}{marker}: {span(below, above)}")
    if reference_cap is not None:
        reference = [bounds(members, reference_cap)[0] for members in groups.values()]
        print(f"{label} at released cap {reference_cap}: "
              f"{span(mean(row[0] for row in reference), mean(row[2] for row in reference))}")
    print(f"{label} threshold: +20 ms {'excluded' if upper < 20 - TOLERANCE else 'reachable' if upper > 20 + TOLERANCE else 'rounding boundary'}; "
          f"both signs {'attainable' if lower < -TOLERANCE and upper > TOLERANCE else 'not established'}")
    return cap


def repair_mask(cases, path, witnesses):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == REPAIR_HASH
    flagged = {int(row["line"]) for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))}
    assert len(flagged) == 76
    hits = Counter()
    mask = {}
    dropped = []
    for key, case in cases.items():
        kept = {row: choice for row, choice in case.choices.items() if row not in flagged}
        hits["incoming"] += case.entry in flagged
        hits["recipient"] += case.recipient in flagged
        hit_controls = len(case.choices) - len(kept)
        hits["control edges"] += hit_controls
        hits["sets with flagged controls"] += bool(hit_controls)
        if key in flagged or case.entry in flagged:
            dropped.append((key, "flagged entry or recipient"))
        elif not kept:
            hits["lost all controls"] += 1
            dropped.append((key, "no remaining controls"))
        else:
            mask[key] = Case(case.recipient, case.entry, case.group, case.value, kept)
    for label in ("incoming", "recipient", "control edges", "sets with flagged controls", "lost all controls"):
        print(f"repair flags {label}: {hits[label]}")
    print(f"repair mask cases excluded: {len(dropped)}")
    if witnesses:
        print(f"  repair exclusions {sorted(dropped)}")
    return mask


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repair-rows", type=Path)
    parser.add_argument("--witnesses", action="store_true", help="print row locators for each assignment")
    args = parser.parse_args()
    cases, unmatched = load_cases()
    print(f"input check: {len(cases)} matched, {len(unmatched)} unmatched, 404 published control edges")
    if args.witnesses:
        print(f"unmatched case locators {sorted(unmatched)}")
    cap = summarize("released", cases, args.witnesses)
    if args.repair_rows:
        masked = repair_mask(cases, args.repair_rows, args.witnesses)
        summarize("repair mask", masked, args.witnesses, cap)
        same_cases = {case: cases[case] for case in masked}
        if same_cases:
            paired = group_cases(same_cases)
            scores = [bounds(members, cap)[0] for members in paired.values()]
            original = mean(mean(map(all_controls, members)) for members in paired.values())
            print(f"same cases, released edges at cap {cap}: original {float(original):+.6f}, "
                  f"bounds {span(mean(row[0] for row in scores), mean(row[2] for row in scores))}")
    print("verified: feasible assignments, Hall deficiencies and no improving exchanges")


if __name__ == "__main__":
    main()
