"""Replay the T-42 candidate graph and bound one-use control assignments."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

BLOB = "e325cfd019d4cf9d34087abb77ee57c7d9791593"
RECORDERS = {
    "2014-04-16": "sw106a", "2014-04-29": "sw119a", "2015-03-02": "sw061b",
    "2015-03-19": "sw078a", "2015-03-26": "sw085a", "2015-03-31": "sw090a",
}
KNOWN_MISSING = {52, 129}


@dataclass(frozen=True)
class Target:
    day: str
    recording: str
    focal: int
    entering: int
    position: int
    ending: int
    edges: dict
    expected: Fraction


def load():
    data = subprocess.check_output(["git", "cat-file", "blob", BLOB])
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data).hexdigest() != BLOB:
        raise ValueError("T-42 source blob differs from the plan")

    targets = {}
    locations = {}
    outcomes = {}
    reader = csv.DictReader(io.StringIO(data.decode("utf-8")))
    for row in reader:
        day, rec = row["date"], row["recording"]
        focal, entering, position, ending = (
            int(row[key]) for key in ("focal_row", "entering_row", "k", "early_ending")
        )
        options = [int(value) for value in row["control_rows"].split(";")]
        results = [int(value) for value in row["control_outcomes"].split(";")]
        expected = Fraction(int(row["expected_numerator"]), int(row["expected_denominator"]))
        if row["source"] != "dominica" or rec[:6] != RECORDERS.get(day):
            raise ValueError(f"unexpected source, date or recorder at focal row {focal}")
        if not (1 <= len(options) <= 3 and len(options) == len(results)):
            raise ValueError(f"invalid control count at focal row {focal}")
        if focal in targets or focal in options or len(set(options)) != len(options):
            raise ValueError(f"repeated or self-control row at focal row {focal}")
        if position <= 0 or not {ending, *results} <= {0, 1}:
            raise ValueError(f"invalid outcome or click position at focal row {focal}")
        if expected != Fraction(sum(results), len(results)):
            raise ValueError(f"published expectation inconsistent at focal row {focal}")
        for source_row in (focal, entering, *options):
            if locations.setdefault(source_row, (day, rec)) != (day, rec):
                raise ValueError(f"inconsistent recording for source row {source_row}")
        for source_row, value in [(focal, ending), *zip(options, results)]:
            if outcomes.setdefault((source_row, position), value) != value:
                raise ValueError(f"inconsistent outcome for row {source_row}, k={position}")
        targets[focal] = Target(day, rec, focal, entering, position, ending,
                                dict(zip(options, results)), expected)
    if len(targets) != 132 or {target.day for target in targets.values()} != set(RECORDERS):
        raise ValueError("unexpected T-42 manifest coverage")
    return targets


def blind_assignment(graph):
    chosen = {}
    occupied = {}
    for start in sorted(graph):
        frontier = deque([start])
        seen = {start}
        previous = {}
        free = None
        while frontier and free is None:
            focal = frontier.popleft()
            for control in graph[focal]:
                if control in previous:
                    continue
                previous[control] = focal
                if control not in occupied:
                    free = control
                    break
                held_by = occupied[control]
                if held_by not in seen:
                    seen.add(held_by)
                    frontier.append(held_by)
        while free is not None:
            focal = previous[free]
            old = chosen.get(focal)
            chosen[focal] = free
            occupied[free] = focal
            free = old
    return chosen


@dataclass
class Arc:
    node: tuple
    reverse: int
    cost: int
    open: bool = True


def connect(network, tail, head, cost):
    forward = Arc(head, len(network[head]), cost)
    backward = Arc(tail, len(network[tail]), -cost, False)
    network[tail].append(forward)
    network[head].append(backward)
    return forward


def extremum(graph, targets, cardinality, sign):
    """Send a fixed maximum flow along shortest residual paths."""
    network = defaultdict(list)
    source, sink = ("source", 0), ("sink", 0)
    references = {control for options in graph.values() for control in options}
    for control in sorted(references):
        connect(network, ("control", control), sink, 0)
    edge_arcs = {}
    for focal, options in sorted(graph.items()):
        node = ("focal", focal)
        connect(network, source, node, 0)
        for control, outcome in options.items():
            cost = sign * (targets[focal].ending - outcome)
            edge_arcs[focal, control] = connect(network, node, ("control", control), cost)

    for _ in range(cardinality):
        distance = {source: 0}
        predecessor = {}
        frontier = deque([source])
        queued = {source}
        while frontier:
            node = frontier.popleft()
            queued.remove(node)
            for index, arc in enumerate(network[node]):
                proposal = distance[node] + arc.cost
                if not arc.open or (arc.node in distance and proposal >= distance[arc.node]):
                    continue
                distance[arc.node] = proposal
                predecessor[arc.node] = node, index
                if arc.node not in queued:
                    frontier.append(arc.node)
                    queued.add(arc.node)
        if sink not in predecessor:
            raise ValueError("claimed maximum cardinality cannot be reached")
        node = sink
        while node != source:
            before, index = predecessor[node]
            arc = network[before][index]
            arc.open = False
            network[node][arc.reverse].open = True
            node = before
    chosen = {focal: control for (focal, control), arc in edge_arcs.items() if not arc.open}
    if len(chosen) != cardinality or len(set(chosen.values())) != cardinality:
        raise ValueError("infeasible extremal witness")
    return chosen


def edge_score(targets, assignments):
    hits = sum(targets[focal].ending for focal in assignments)
    controls = sum(targets[focal].edges[control] for focal, control in assignments.items())
    return hits, controls


def signed_sum(targets, assignment):
    hits, controls = edge_score(targets, assignment)
    return hits - controls


def percentage(value, count):
    return f"{float(Fraction(value, count) * 100):+.2f} pp" if count else "undefined"


def witness(targets, assignment):
    rows = []
    for focal, control in sorted(assignment.items()):
        target = targets[focal]
        rows.append([target.day, target.recording, focal, control, target.position,
                     target.ending, target.edges[control]])
    return rows


def bound(targets, drop_target_as_control=False, remove_known=False):
    blocks = defaultdict(dict)
    for focal, target in sorted(targets.items()):
        if remove_known and {focal, target.entering} & KNOWN_MISSING:
            continue
        options = dict(target.edges)
        if drop_target_as_control:
            options = {control: value for control, value in options.items() if control not in targets}
        if remove_known:
            options = {control: value for control, value in options.items() if control not in KNOWN_MISSING}
        if not remove_known or options:
            blocks[target.day, target.recording][focal] = options

    assignments = {name: {} for name in ("blind", "minimum", "maximum")}
    coverage = Counter()
    for (day, _), graph in sorted(blocks.items()):
        coverage[day] += len(graph)
        blind = blind_assignment(graph)
        assignments["blind"].update(blind)
        assignments["minimum"].update(extremum(graph, targets, len(blind), +1))
        assignments["maximum"].update(extremum(graph, targets, len(blind), -1))
    return assignments, coverage


def display(targets, label, assignments, coverage, show_days=False):
    blind = assignments["blind"]
    n = len(blind)
    lo, hi = (signed_sum(targets, assignments[name]) for name in ("minimum", "maximum"))
    hits, controls = edge_score(targets, blind)
    replay = sum(targets[focal].ending - targets[focal].expected for focal in blind)
    print(f"{label}: {n}/{sum(coverage.values())} assigned, blind {hits}/{n} vs {controls}/{n}, "
          f"{percentage(hits - controls, n)}, same targets published {percentage(replay, n)}")
    print(f"{label} bounds: {lo} to {hi} over {n} pairs ({percentage(lo, n)} to {percentage(hi, n)})")
    for name in ("minimum", "maximum"):
        hits, controls = edge_score(targets, assignments[name])
        print(f"{label} {name} witness: {hits}/{n} vs {controls}/{n}")
    if show_days:
        for day in sorted(coverage):
            daily = {name: {focal: control for focal, control in use.items()
                            if targets[focal].day == day} for name, use in assignments.items()}
            size = len(daily["blind"])
            daily_lo = signed_sum(targets, daily["minimum"])
            daily_hi = signed_sum(targets, daily["maximum"])
            print(f"{day}: {size}/{coverage[day]} assigned, sums {daily_lo} to {daily_hi}, "
                  f"omit bounds {percentage(lo - daily_lo, n - size)} to {percentage(hi - daily_hi, n - size)}")
    return hi, n


def sanity():
    graph = {2: {101: 0}, 3: {101: 0}}
    assert len(blind_assignment(graph)) == 1
    graph[2][102] = 1
    assert blind_assignment(graph) == {2: 102, 3: 101}
    targets = {focal: Target("", "", focal, 0, 3, 0, options, Fraction())
               for focal, options in graph.items()}
    assert signed_sum(targets, extremum(graph, targets, 2, +1)) == -1
    assert signed_sum(targets, extremum(graph, targets, 2, -1)) == -1
    graph[2][102] = 0
    assert signed_sum(targets, extremum(graph, targets, 2, -1)) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witnesses", type=Path, help="optional private JSON path")
    args = parser.parse_args()
    sanity()
    targets = load()
    tally = Counter(control for target in targets.values() for control in target.edges)
    published = sum(target.expected for target in targets.values())
    hits = sum(target.ending for target in targets.values())
    print(f"Published: {hits}/{len(targets)} vs {float(published):.2f}/{len(targets)}, "
          f"{percentage(hits - published, len(targets))}")
    repeated = sum(count > 1 for count in tally.values())
    print(f"Published controls: {sum(tally.values())} edges, {len(tally)} reference codas, "
          f"{repeated} reused, {len(tally.keys() & targets.keys())} also targets")

    results = {"primary": bound(targets), "disjoint": bound(targets, drop_target_as_control=True),
               "missing-marks": bound(targets, remove_known=True)}
    for name, (assignments, coverage) in results.items():
        upper, n = display(targets, name, assignments, coverage, show_days=name == "primary")
        if name == "primary":
            if not n:
                verdict = "undefined without matched pairs"
            elif 10 * upper < n:
                verdict = "below +10 pp"
            else:
                verdict = "reaches +10 pp"
            print(f"Primary upper bound {verdict}")
    if args.witnesses:
        evidence = {}
        for name, (assignments, coverage) in results.items():
            evidence[name] = {"opportunities_by_date": dict(coverage)}
            for kind, assignment in assignments.items():
                evidence[name][kind] = {
                    "assignments": witness(targets, assignment),
                    "unmatched_focals": sorted(targets.keys() - assignment.keys()),
                }
        args.witnesses.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
