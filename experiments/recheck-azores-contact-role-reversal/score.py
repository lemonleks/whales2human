"""Replay the predeclared post-impact action and acoustic-order audit."""

import argparse
import csv
import hashlib
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


INPUTS = {
    "Case1/Vis_audit_case1.csv": "fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6",
    "Case2/Vis_audit_case2.xlsx": "8bc5aeed55b96a9df8c4cb46800a4d3e896a6e3a1dcaa46281a29b39920591b3",
    "Case3/Vis_audit_case3.xlsx": "7258265c32fbe14df70592e6ac39894d51797c942da47c8be6e029e9d261fc1f",
    "Case1/Aco_audit_case1.csv": "a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604",
}


@dataclass(frozen=True)
class Mark:
    case: int
    clip: str
    row: int
    second: int
    kind: str
    actor: str
    target: str

    @property
    def key(self):
        return self.case, self.clip

    @property
    def pair(self):
        return self.actor, self.target

    @property
    def label(self):
        return f"{self.case}/{self.row}@{self.second}"


def pinned(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUTS[name]:
        raise ValueError(f"Unexpected release: {name}")
    return path


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(enumerate(csv.reader(source), 1))


def worksheet(path):
    with ZipFile(path) as source:
        strings = ElementTree.fromstring(source.read("xl/sharedStrings.xml"))
        shared = ["".join(item.itertext()) for item in strings]
        xml = ElementTree.fromstring(source.read("xl/worksheets/sheet1.xml"))
    for row in xml.findall(".//{*}row"):
        values = [""] * 6
        for cell in row.findall("{*}c"):
            column = cell.attrib["r"].rstrip("0123456789")
            value = cell.findtext("{*}v")
            if len(column) == 1 and column in "ABCDEF" and value is not None:
                values[ord(column) - ord("A")] = shared[int(value)] if cell.attrib.get("t") == "s" else value
        yield int(row.attrib["r"]), values


def seconds(value):
    if ":" not in value:
        stamp = float(value) * 86400
        if not 0 <= stamp < 86400 or abs(stamp - round(stamp)) > 0.001:
            raise ValueError(value)
        return round(stamp)
    parts = [int(x) for x in value.split(":")]
    if len(parts) not in (2, 3) or any(not 0 <= x < 60 for x in parts[1:]):
        raise ValueError(value)
    result = 0
    for part in parts:
        result = 60 * result + part
    return result


def locators(root):
    result = {}
    skipped = []
    for case, name in enumerate(list(INPUTS)[:3], 1):
        path = pinned(root, name)
        rows = csv_rows(path) if case == 1 else worksheet(path)
        clip = None
        segment = 0
        previous = None
        for index, row in rows:
            if index == 1 or not row or not row[2].strip():
                continue
            label = "Case1" if case == 1 else row[5]
            if not row[0] or not row[3] or not label:
                skipped.append((case, index))
                continue
            start = seconds(row[0])
            if abs(float(row[3]) - start) > 0.001:
                skipped.append((case, index))
                continue
            if label != clip or (previous is not None and start < previous):
                segment += 1
            clip, previous = label, start
            result[case, index] = f"{label}/{segment}", start
    return result, skipped


def read_coding(root):
    times, skipped = locators(root)
    marks = []
    seen = set()
    by_row = set()
    with Path(__file__).with_name("visual-coding.tsv").open(encoding="utf-8", newline="") as file:
        for line in csv.DictReader(file, delimiter="\t"):
            case, row = int(line["case"]), int(line["row"])
            if (case, row) not in times:
                raise ValueError(f"Coded invalid locator {case}/{row}")
            clip, start = times[case, row]
            actor = "" if line["actor"] == "-" else line["actor"]
            target = "" if line["target"] == "-" else line["target"]
            mark = Mark(case, clip, row, start, line["kind"], actor, target)
            if mark.kind not in {"strike", "contact", "new", "ongoing", "break", "barrier", "ambiguous", "other"}:
                raise ValueError(mark)
            if mark.kind in {"strike", "new", "ongoing"} and (
                not mark.actor or not mark.target or mark.actor == mark.target
            ):
                raise ValueError(mark)
            if mark in seen:
                raise ValueError(f"Repeated code: {mark}")
            seen.add(mark)
            by_row.add((case, row))
            if mark.kind != "other":
                marks.append(mark)
    if by_row != set(times):
        raise ValueError(f"Uncoded rows: {sorted(set(times) - by_row)}")
    return marks, skipped


def applies(mark, actor, target):
    return (not mark.actor or mark.actor == actor) and (not mark.target or mark.target == target)


def state_at(marks, anchor, actor, target):
    most_recent = -1
    states = set()
    for mark in marks:
        if mark.key != anchor.key or not anchor.second - 60 <= mark.second < anchor.second:
            continue
        if mark.kind == "barrier":
            state = "unknown"
        elif not applies(mark, actor, target):
            continue
        elif mark.kind in {"new", "ongoing", "strike"}:
            state = "approaching"
        elif mark.kind == "break":
            state = "interrupted"
        elif mark.kind == "ambiguous":
            state = "unknown"
        else:
            continue
        if mark.second > most_recent:
            most_recent = mark.second
            states.clear()
        if mark.second == most_recent:
            states.add(state)
    return next(iter(states)) if len(states) == 1 else "unknown"


def trial_anchors(marks):
    by_pair = {}
    excluded = []
    strikes = []
    for mark in sorted(marks, key=lambda m: (m.key, m.second, m.row)):
        if mark.kind != "strike":
            continue
        key = mark.key, frozenset(mark.pair)
        last = by_pair.get(key)
        if last and not any(
            last.second < item.second < mark.second and item.key == mark.key
            and (item.kind == "new" and item.pair == mark.pair
                 or item.kind == "break" and (applies(item, *mark.pair) or applies(item, *mark.pair[::-1])))
            for item in marks
        ):
            excluded.append(mark)
            continue
        strikes.append(mark)
        by_pair[key] = mark
    return strikes, excluded


def mates(marks, strikes):
    used = set()
    pairs = {}
    for strike in strikes:
        state = state_at(marks, strike, *strike.pair[::-1])
        if state == "unknown":
            continue
        eligible = [
            m for m in marks
            if m.kind == "new" and m.key == strike.key and m.pair == strike.pair and m not in used
            and 61 <= strike.second - m.second <= 180
            and state_at(marks, m, *m.pair[::-1]) == state
            and not any(
                n.key == m.key and n.second == m.second
                and (n.kind in {"strike", "contact", "barrier"}
                     or n.kind in {"new", "ambiguous"} and n.pair != m.pair)
                for n in marks
            )
        ]
        if eligible:
            control = max(eligible, key=lambda m: (m.second, -m.row))
            pairs[strike] = control
            used.add(control)
    return pairs


def assess(marks, anchor):
    future = [m for m in marks if m.key == anchor.key and 0 < m.second - anchor.second <= 60]
    continuing = []
    for mark in sorted(future, key=lambda m: (m.second, m.row)):
        directed = mark.pair in (anchor.pair, anchor.pair[::-1])
        if mark.kind == "barrier" or (
            mark.kind == "ambiguous" and (applies(mark, *anchor.pair) or applies(mark, *anchor.pair[::-1]))
        ):
            return "unresolved", mark
        if mark.kind == "ongoing" and directed:
            continuing.append(mark)
        if mark.kind not in {"new", "strike"} or not directed:
            continue
        if mark.kind == "strike" and state_at(marks, mark, *mark.pair) != "interrupted":
            continuing.append(mark)
            continue
        if mark.actor == anchor.target and state_at(marks, anchor, *mark.pair) == "approaching":
            if not any(
                item.kind == "break" and applies(item, *mark.pair)
                and anchor.second < item.second < mark.second for item in future
            ):
                continuing.append(mark)
                continue
        if mark.second - anchor.second <= 1 or any(
            item != mark and abs(item.second - mark.second) <= 1
            and (item.kind == "barrier"
                 or item.kind in {"new", "strike", "ambiguous"}
                 and applies(item, *mark.pair[::-1])) for item in future
        ):
            return "unresolved", mark
        return ("A-first" if mark.actor == anchor.actor else "B-first"), mark
    return ("continued", continuing[0]) if continuing else ("unresolved", None)


def continuing_recipient(marks, anchor):
    for mark in sorted(marks, key=lambda m: (m.second, m.row)):
        if (
            mark.key == anchor.key and anchor.second < mark.second <= anchor.second + 60
            and mark.kind in {"ongoing", "new"} and mark.pair == anchor.pair[::-1]
            and state_at(marks, anchor, *mark.pair) == "approaching"
            and not any(
                item.key == anchor.key and anchor.second <= item.second <= mark.second
                and (item.kind == "barrier" or item.kind in {"break", "ambiguous"} and applies(item, *mark.pair))
                for item in marks
            )
            and any(
                item.key == anchor.key and item.pair == mark.pair and item.kind == "new"
                and anchor.second - 60 <= item.second < anchor.second for item in marks
            )
        ):
            return mark
    return None


def audio_order(root, comparisons):
    rows = csv_rows(pinned(root, list(INPUTS)[3]))[1:]
    print(f"Case 1 acoustic audit rows: {len(rows)}")
    for anchor, action in comparisons:
        print(f"Acoustic order: {anchor.label} to {action.label}")
        for row, values in rows:
            start, end = seconds(values[0]), seconds(values[1])
            if not (anchor.second - 10 <= start <= action.second or start <= anchor.second <= end):
                continue
            code = values[2].split()
            kind = {"CODA": "CODA(S)", "CODAS": "CODA(S)", "RC": "RC", "BUZZ": "BUZZ", "RASP": "Rasp"}.get(
                code[0].upper() if code else "", "ambiguous"
            )
            sender = "conditionally distinct" if action.actor in {"1", "2"} and code[1:] == ["f"] else "actor not excluded"
            margin = min(start - anchor.second, action.second - end)
            adverse = margin - 2.25
            order = ("survives" if adverse > 0 else "clock ambiguous") if margin > 0 else (
                "active at anchor" if start < anchor.second < end else "not a fresh completed block"
            )
            print(row, kind, sender, order, f"nominal={margin}s adverse={adverse:.2f}s")


def present(marks, skipped, root):
    print("Invalid or missing visual clocks:", skipped)
    print("Visual marks by case:", dict(sorted(Counter(m.case for m in marks).items())))
    for case in (1, 2, 3):
        contacts = sorted((m.label for m in marks if m.case == case and m.kind == "contact"))
        print(f"Case {case} other contact locators:", ", ".join(contacts) or "none")
    for mode in ("audit", "manuscript"):
        events = marks if mode == "audit" else [
            replace(m, second=559) if m.case == 1 and m.second == 557 and m.kind == "contact" else m for m in marks
        ]
        strikes, excluded = trial_anchors(events)
        pairs = mates(events, strikes)
        print(f"{mode}: directed strike anchors={len(strikes)} matched approaches={len(pairs)}")
        print("Repeated directed strike marks:", ", ".join(m.label for m in excluded) or "none")
        resolved_pairs = []
        comparisons = []
        for strike in strikes:
            outcome, witness = assess(events, strike)
            continuation = continuing_recipient(events, strike)
            control = pairs.get(strike)
            print(
                strike.label, f"{strike.actor}->{strike.target}",
                "prior", state_at(events, strike, *strike.pair), state_at(events, strike, *strike.pair[::-1]),
                outcome, witness.label if witness else "-", "prior-recipient-witness",
                continuation.label if continuation else "-", "control", control.label if control else "-"
            )
            if control:
                rival, rival_mark = assess(events, control)
                print("  Control:", rival, rival_mark.label if rival_mark else "-")
                if outcome in {"A-first", "B-first"} and rival in {"A-first", "B-first"}:
                    resolved_pairs.append((strike.case, outcome, rival))
            if strike.case == 1 and outcome == "B-first":
                comparisons.append((strike, witness))
        print("Resolved pairs:", len(resolved_pairs), "B-first only at strike / only at control:",
              sum(s == "B-first" and c == "A-first" for _, s, c in resolved_pairs),
              sum(s == "A-first" and c == "B-first" for _, s, c in resolved_pairs))
        print("Resolved pairs after omitting each case:", [
            sum(case != leave for case, _, _ in resolved_pairs) for leave in (1, 2, 3)
        ])
        print("Case 1 fresh recipient actions eligible for acoustic order:", len(comparisons))
        audio_order(root, comparisons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    options = parser.parse_args()
    marks, skipped = read_coding(options.root)
    present(marks, skipped, options.root)


if __name__ == "__main__":
    main()
