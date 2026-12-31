"""Independently check the endpoint substitutions and completion bounds."""
import argparse
import csv
import io
import runpy
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

TESTED = runpy.run_path(str(Path(__file__).with_name("check.py")), run_name="replay_helpers")
SLACK = F("0.401")
CLOSE = F("0.010")


def table(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def value(text):
    try:
        return F(text)
    except (ValueError, ZeroDivisionError):
        return None


def verify(folder):
    raw, edge_raw, shared_raw = TESTED["inputs"](folder)
    panel, census = TESTED["compare"](folder)
    counters = Counter()
    parsed = {n: row for n, row in enumerate(table(raw), 2)}
    local = defaultdict(list)
    start, gaps, focal = {}, {}, {}
    for n, row in parsed.items():
        start[n] = value(row["TsTo"])
        count = value(row["nClicks"])
        gaps[n] = [value(row[f"ICI{k}"]) for k in range(1, int(count))] if count in range(3, 42) else []
        focal[n] = value(row["Focal"])
        if start[n] is not None:
            local[row["Tag"], row["REC"]].append(n)
    risk = set()
    for row in table(shared_raw):
        if row["table"] == "S19A":
            risk.update(int(row[key]) for key in ("line", "other_line"))
    edges = defaultdict(list)
    for row in table(edge_raw):
        if row["table"] == "S19A":
            a, b = int(row["line"]), int(row["other_line"])
            shift = F(row["other_tag_later_s"])
            clean = row["part"] == "0" and row["click_twice"] in ("", "0")
            edges[a, row["other_tag"]].append((b, shift, clean))
            edges[b, row["tag"]].append((a, -shift, clean))

    def whole(n):
        return start[n] is not None and len(gaps[n]) >= 2 and all(
            x is not None and x > 0 for x in gaps[n]
        )

    def partner(a, tag):
        choices = edges.get((a, tag), [])
        if len(choices) != 1:
            return None
        b, shift, clean = choices[0]
        if clean and whole(a) and whole(b) and len(edges[b, parsed[a]["Tag"]]) == 1:
            tests = [start[b] - start[a] - shift, gaps[b][0] - gaps[a][0], gaps[b][1] - gaps[a][1]]
            if max(map(abs, tests)) <= CLOSE:
                return b
        return None

    def label_ok(n):
        return (whole(n) and focal[n] in (0, 1) and value(parsed[n]["Whale"]) is not None
                and n not in risk and min(gaps[n]) > F(".001"))

    def possible_credits(n, a, r, strict):
        b = partner(n, parsed[r]["Tag"])
        relation = "unmatched" if b is None else ("same" if b == r else "replacement")
        dual = b is not None and focal[n] == focal[b] == 1
        if not label_ok(n) or not parsed[n]["Bout"] or parsed[n]["Bout"] != parsed[a]["Bout"]:
            return [0, 1], relation, dual
        if b is not None:
            return ([0, 1] if dual or not label_ok(b) else [int(1 - focal[b])]), relation, dual
        if edges.get((n, parsed[r]["Tag"])):
            return [0, 1], "link-conflict", dual
        return ([1] if focal[n] == 1 and not strict else [0, 1]), relation, dual

    replacements = Counter()
    # Independently select each anchor across the entire scored denominator.
    actual_anchors = {c["line"]: c["alternate"] for c in panel}
    # The parent replay produced the original source-line IDs; this tally verifies
    # the selection key against each matched opener and all unmatched denominators.
    reference = TESTED["replay_parent"](folder)
    options = {"sw119a": ("sw119b",), "sw078a": ("sw078c", "sw078b"),
               "sw090a": ("sw090b",), "sw091b": ("sw091a",), "sw100b": ("sw100a",)}
    for case, row, y, p in reference:
        key = (case.date, case.cue)
        if y is None:
            counters[key + (row["status"],)] += 1
            continue
        selected = None
        for tag in options.get(case.tag, ()):
            b = partner(case.line, tag)
            if b is not None and all(focal[n] in (0, 1) for n in (case.line, b)):
                if not (focal[case.line] == 1 and focal[b] == 1):
                    selected = b
                    break
        if selected is None:
            counters[key + ("no-common-opener",)] += 1
            continue
        tag = parsed[selected]["Tag"]
        lo, hi = start[selected] - SLACK, start[selected] + 16 + SLACK
        if tag == "sw078c" and hi >= 16346 or tag == "sw091a" and lo <= 6432 <= hi:
            counters[key + ("clock-discontinuity",)] += 1
            continue
        counters[key + ("paired",)] += 1
        assert actual_anchors[case.line] == selected
    assert counters == census

    cells = defaultdict(Counter)
    for record in panel:
        a, r = record["alternate"], record["reference_next"]
        stream = local[parsed[a]["Tag"], parsed[a]["REC"]]
        for field, shift, strict in (("nominal", F(0), False), ("guarded", SLACK, False),
                                     ("corroborated", SLACK, True)):
            certain = {n for n in stream if 1 + shift < start[n] - start[a] <= 16 - shift}
            possible = [
                n for n in stream if 1 - shift < start[n] - start[a] <= 16 + shift
                and not any(start[k] + CLOSE < start[n] for k in certain)
            ]
            possible.sort(key=lambda n: (start[n], n))
            evidence = [(n, *possible_credits(n, a, r, strict)) for n in possible]
            choices = set() if certain else {0, 1}
            for _, values, _, _ in evidence:
                choices.update(values)
            actual = record[field]
            assert evidence == actual["evidence"], (record["line"], field, evidence, actual)
            assert sorted(choices) == actual["values"] and bool(certain) != actual["absent"]
            assert (max(start[n] for n in stream) - start[a] >= 16 + shift) == actual["bracket"]
            arm = cells[field, record["cue"]]
            arm.update(n=1, ref=record["y"], low=min(choices), high=max(choices))
            arm["p"] += F(record["p"])
            if field == "guarded" and len(evidence) == 1 and evidence[0][2] == "replacement":
                replacements.update((str(record["cue"]),))
    for field in ("nominal", "guarded", "corroborated"):
        plus, minus = cells[field, .5], cells[field, -.5]
        if plus["n"] and minus["n"]:
            def diff(a, b):
                return (plus[a] - plus["p"]) / plus["n"] - (minus[b] - minus["p"]) / minus["n"]
            observed = [diff("ref", "ref"), diff("low", "high"), diff("high", "low")]
            assert all(float(abs(want - F(got))) < 1e-15 for want, got in
                       zip(observed, TESTED["metrics"](panel, field)))
            lo, hi = map(float, observed[1:])
            print(f"VERIFY {field} n={plus['n'] + minus['n']} alternate=[{lo:+.6f},{hi:+.6f}]")
    print(f"VERIFIED endpoints={len(panel)} guarded_single_replacements={sum(replacements.values())}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    args = parser.parse_args()
    verify(args.inputs.resolve())
