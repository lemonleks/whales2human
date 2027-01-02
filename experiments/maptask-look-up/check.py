"""Independently reconstruct match support and, where eligible, scores."""
import argparse
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from xml.dom import minidom
from zipfile import ZipFile


ARCHIVE = "maptaskv2-2/"
PIN = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
UNIT = 1_000_000
STEP = UNIT // 4
SHIFT = UNIT // 10
HORIZON = 6 * STEP
GROUPS = ((3, 7), (4, 8))
STATES = ("up", "down")


def tick(text):
    value = Decimal(text) * UNIT
    assert value.is_finite() and value == int(value), text
    return int(value)


def elements(z, name):
    root = minidom.parseString(z.read(ARCHIVE + "Data/" + name)).documentElement
    return [node for node in root.childNodes if node.nodeType == node.ELEMENT_NODE]


def span(node, gaze=False):
    start, end = [tick(node.getAttribute(attribute)) for attribute in ("start", "end")]
    assert 0 <= min(start, end) and (gaze or start <= end)
    return start, end


def get_speech(z, session, role):
    records = []
    for node in elements(z, f"timed-units/{session}.{role}.timed-units.xml"):
        if node.tagName not in ("tu", "sil", "noi"):
            continue
        start, end = span(node)
        if start == end:
            continue
        text = "".join(child.data for child in node.childNodes if child.nodeType == child.TEXT_NODE)
        word = node.tagName == "tu" and any(letter.isalpha() for letter in text)
        records.append((start, end, "word" if word else node.tagName))
    return sorted(records)


def get_gaze(z, session, role, offset):
    result = []
    for node in elements(z, f"gaze/{session}.{role}.gaze.xml"):
        if node.tagName != "look":
            continue
        start, end = span(node, gaze=True)
        if start > end:
            if start + offset > 0:
                result.append((max(0, end + offset), start + offset, None))
            continue
        if start == end or end + offset <= 0:
            continue
        links = [
            child.getAttribute("href") for child in node.childNodes
            if child.nodeType == child.ELEMENT_NODE and child.getAttribute("role") == "type"
        ]
        alternatives = {f"gaze-types.xml#id(gtype_{name})": name for name in ("up", "down", "off")}
        state = alternatives.get(links[0]) if len(links) == 1 else None
        result.append((max(0, start + offset), end + offset, state))
    return sorted(result, key=lambda row: row[:2])


def covered(records, start, end):
    reachable = None
    for a, b, _ in records:
        if a > end:
            break
        if reachable is None or a > reachable + SHIFT:
            reachable = b if a <= start else None
        else:
            reachable = max(reachable, b)
        if reachable is not None and reachable >= end:
            return True
    return False


def runs(track, begin, end):
    relevant = [row for row in track if row[0] <= end and begin < row[1]]
    boundaries = {begin, end}
    boundaries.update(value for a, b, _ in relevant for value in (a, b) if begin < value < end)
    changes = []
    for time in sorted(boundaries):
        active = [state for a, b, state in relevant if a <= time < b]
        state = active[0] if len(active) == 1 else None
        if not changes or changes[-1][1] != state:
            changes.append((time, state))
    return changes


def opportunities(speech, gaze):
    # Enumerate only the grids reachable after a giver word, then independently identify the last speaker.
    word = [[(a, b) for a, b, kind in records if kind == "word"] for records in speech]
    times = {time for _, end in word[0] for time in range((end + 2 * STEP - 1) // STEP * STEP, end + 8 * STEP + 1, STEP)}
    ends = [sorted(b for _, b in track) for track in word]
    audible = [[(a, b) for a, b, kind in records if kind in ("word", "noi")] for records in speech]
    rows = []
    for t in sorted(times):
        recent = [bisect_right(stream, t) for stream in ends]
        last = [stream[i - 1] if i else -1 for stream, i in zip(ends, recent)]
        gap = t - last[0]
        if t < 4 * UNIT or not STEP <= gap <= 2 * UNIT or last[1] >= last[0]:
            continue
        if any(a <= t and b > last[0] for stream in audible for a, b in stream):
            continue
        if not all(covered(stream, t - 4 * UNIT, t + HORIZON) for stream in speech):
            continue
        giver = runs(gaze[0], t - 2 * STEP, t)
        if len(giver) != 1 or giver[0][1] not in STATES:
            continue
        follower = runs(gaze[1], t - 2 * STEP, t)
        if follower[0][1] != "down":
            continue
        cue = len(follower) == 2 and follower[1][1] == "up" and follower[1][0] > t - STEP
        if len(follower) != 1 and not cue:
            continue
        old_run = runs(gaze[1], t - STEP - 4 * UNIT, t - STEP)
        assert old_run[-1][1] == "down"
        age = t - STEP - old_run[-1][0]
        history = tuple(sum(t - 4 * UNIT < a <= t - STEP for a, _ in stream) for stream in word)
        rows.append((t, giver[0][1], cue, gap, history, age))
    return rows, word


def pair(rows):
    used = []
    pairs = []
    for t, state, cue, gap, history, age in rows:
        if not cue or any(abs(t - other) < 2 * UNIT for other in used):
            continue
        choices = []
        for c, control_state, control_cue, control_gap, control_history, control_age in rows:
            if control_cue or control_state != state or not 2 * UNIT <= abs(c - t) <= 60 * UNIT:
                continue
            if abs(gap - control_gap) > STEP or any(abs(c - other) < 2 * UNIT for other in used):
                continue
            choices.append((
                abs(gap - control_gap),
                sum(abs(a - b) for a, b in zip(history, control_history)),
                abs(age - control_age),
                abs(t - c),
                c,
            ))
        if choices:
            control = min(choices)[-1]
            pairs.append((state, t, control))
            used.extend((t, control))
    return pairs


def response(t, word):
    starts = [next((a for a, _ in track if t < a <= t + HORIZON), None) for track in word]
    g, f = starts
    if g is None:
        return "neither" if f is None else "follower"
    if f is None:
        return "giver"
    if abs(g - f) <= SHIFT:
        return "tie"
    return "giver" if g < f else "follower"


def recount(z, offset, expected):
    all_pairs = []
    inventory = {(eye, group): Counter() for eye in ("yes", "no") for group in GROUPS}
    groups = {(eye, group): {} for eye in ("yes", "no") for group in GROUPS}
    files = set(z.namelist())
    for dialog in elements(z, "corpus-resources/maptask-corpus.xml"):
        key = dialog.getAttribute("id")
        if not all(ARCHIVE + f"Data/gaze/{key}.{role}.gaze.xml" in files for role in "gf"):
            continue
        group = next(group for group in GROUPS if int(dialog.getAttribute("quad")) in group)
        eye = dialog.getAttribute("eyecontact")
        speech = [get_speech(z, key, role) for role in "gf"]
        gaze = [get_gaze(z, key, role, shift) for role, shift in (("g", 0), ("f", offset))]
        rows, word = opportunities(speech, gaze)
        inventory[eye, group]["dialogues"] += 1
        inventory[eye, group].update(f"{state} {'cue' if cue else 'control'}" for _, state, cue, *_ in rows)
        pairs = pair(rows)
        all_pairs.extend((offset, key, *row) for row in pairs)
        if {row[0] for row in pairs} == set(STATES):
            groups[eye, group][key] = pairs, word

    summary = {}
    for eye, minimum in (("yes", (5, 10, 10)), ("no", (3, 5, 5))):
        support = {}
        for group in GROUPS:
            dialogues = groups[eye, group]
            support[group] = [len(dialogues), *(sum(
                state == gaze for pairs, _ in dialogues.values() for state, _, _ in pairs
            ) for gaze in STATES)]
        str_groups = {f"{group[0]}/{group[1]}": row for group, row in support.items()}
        enough = all(all(actual >= bound for actual, bound in zip(row, minimum)) for row in support.values())
        totals = {f"{group[0]}/{group[1]}": dict(inventory[eye, group]) for group in GROUPS}
        result = {"support": str_groups, "structural_gate": enough, "eligible": totals}
        summary[eye] = result
        if expected:
            assert expected[eye]["support"] == str_groups and expected[eye]["structural_gate"] == enough
            assert expected[eye]["eligible"] == totals
        if not enough:
            continue
        labels = {}
        per_group = {}
        gate = True
        for group in GROUPS:
            counters = {(state, arm): Counter() for state in STATES for arm in ("cue", "control")}
            contrast = {state: [] for state in STATES}
            tag = f"{group[0]}/{group[1]}"
            for key, (pairs, word) in groups[eye, group].items():
                deltas = {state: [] for state in STATES}
                for state, a, b in pairs:
                    a_label, b_label = response(a, word), response(b, word)
                    all_pairs.append((offset, key, state, a, b, a_label, b_label))
                    counters[state, "cue"][a_label] += 1
                    counters[state, "control"][b_label] += 1
                    value = {"giver": 2, "tie": 1, "follower": 0, "neither": 0}
                    deltas[state].append(value[a_label] - value[b_label])
                for state in STATES:
                    contrast[state].append(Fraction(sum(deltas[state]), 2 * len(deltas[state])))
            for state in STATES:
                outcome = counters[state, "cue"] + counters[state, "control"]
                gate &= outcome["giver"] >= 5 and outcome["follower"] + outcome["neither"] >= 5
            labels.update({f"{tag} {state} {arm}": counts for (state, arm), counts in counters.items()})
            up, down = [sum(contrast[state]) / len(contrast[state]) for state in STATES]
            per_group[tag] = [float(up), float(down), float(up - down)]
        result.update(labels=labels, class_gate=gate)
        if eye == "no" or gate:
            result["components"] = per_group
        if expected:
            assert expected[eye]["class_gate"] == gate
            assert {key: Counter(counts) for key, counts in expected[eye]["labels"].items()} == labels
            for group, scores in result.get("components", {}).items():
                observed = expected[eye]["gain"]["components"][group]
                assert all(abs(a - b) < 1e-12 for a, b in zip(scores, observed))
    return summary, all_pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--compare-audit", type=Path, help="Optional private pair list produced by score.py")
    parser.add_argument("--compare-summary", type=Path, help="Optional JSON summary produced by score.py")
    args = parser.parse_args()
    assert hashlib.sha256(args.input.read_bytes()).hexdigest() == PIN
    expected = json.loads(args.compare_summary.read_text(encoding="utf-8")) if args.compare_summary else None
    output = {}
    observed = []
    with ZipFile(args.input) as z:
        assert b"Attribution-ShareAlike 4.0 International" in z.read(ARCHIVE + "00LICENSE.txt")
        for label, offset in (("0.00", 0), ("-0.10", -SHIFT), ("0.10", SHIFT)):
            output[label], audit = recount(z, offset, expected["clocks"][label] if expected else None)
            observed.extend(audit)
    if args.compare_audit:
        saved = [
            (tick(offset), key, state, tick(a), tick(b), *labels)
            for offset, key, state, a, b, *labels in json.loads(args.compare_audit.read_text(encoding="utf-8"))
        ]
        assert Counter(saved) == Counter(observed), "Independent pair or outcome mismatch"
    print(json.dumps({"clocks": output, "pair_records": len(observed)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
