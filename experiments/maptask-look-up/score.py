"""Forecast the giver's next word from a silent follower's gaze."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = "maptaskv2-2/"
DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
GROUP = {"3": "3/7", "7": "3/7", "4": "4/8", "8": "4/8"}
STATES = ("up", "down")
COMPONENTS = ("3/7", "4/8")
STEP = Decimal("0.25")
HALF = Decimal("0.50")
HORIZON = Decimal("1.50")
MARGIN = Decimal("0.10")
CENSOR = Decimal("0.000001")


def read(archive, name):
    return ET.fromstring(archive.read(ROOT + "Data/" + name))


def source_span(node, allow_reversed=False):
    start, end = Decimal(node.attrib["start"]), Decimal(node.attrib["end"])
    if not all(time.is_finite() for time in (start, end)) or min(start, end) < 0 or (start > end and not allow_reversed):
        raise ValueError(f"Invalid source interval in {node.attrib['id']}")
    return start, end


def merge(spans, gap):
    merged = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1] + gap:
            merged[-1] = merged[-1][0], max(merged[-1][1], end)
        else:
            merged.append((start, end))
    return merged


@dataclass
class Speech:
    records: list

    def __post_init__(self):
        self.words = sorted(start for start, _, kind in self.records if kind == "word")
        self.ends = sorted(end for _, end, kind in self.records if kind == "word")
        self.audible = merge([(a, b) for a, b, kind in self.records if kind != "quiet"], 0)
        self.coverage = merge([(a, b) for a, b, _ in self.records], MARGIN)

    def covers(self, start, end):
        index = bisect_right(self.coverage, (start, Decimal("Infinity"))) - 1
        return index >= 0 and self.coverage[index][1] >= end

    def prefix(self, time):
        return Speech([(a, min(b, time + CENSOR), kind) for a, b, kind in self.records if a <= time])


def load_speech(archive, dialogue, role, counts):
    records = []
    for node in read(archive, f"timed-units/{dialogue}.{role}.timed-units.xml"):
        if node.tag not in ("tu", "sil", "noi"):
            continue
        start, end = source_span(node)
        if start == end:
            counts["zero speech"] += 1
            continue
        word = node.tag == "tu" and any(c.isalpha() for c in "".join(node.itertext()))
        kind = "word" if word else "noise" if node.tag == "noi" else "quiet"
        records.append((start, end, kind))
    return Speech(records)


@dataclass
class Gaze:
    records: list

    def __post_init__(self):
        marks = defaultdict(Counter)
        for start, end, kind in self.records:
            marks[start][kind] += 1
            marks[end][kind] -= 1
        active = Counter()
        segments = []
        bounds = sorted(marks)
        for start, end in zip(bounds, bounds[1:]):
            active.update(marks[start])
            active = +active
            kind = next(iter(active)) if active.total() == 1 else None
            if segments and segments[-1][1:] == (start, kind):
                segments[-1] = segments[-1][0], end, kind
            else:
                segments.append((start, end, kind))
        self.segments = segments
        self.starts = [start for start, _, _ in segments]

    def profile(self, start, end):
        left = bisect_right(self.starts, start) - 1
        right = bisect_right(self.starts, end)
        if left < 0 or right <= left:
            return []
        parts = self.segments[left:right]
        return parts if end < parts[-1][1] else []

    def shift(self, shift):
        return Gaze([(max(0, a + shift), b + shift, kind) for a, b, kind in self.records if b + shift > 0])

    def prefix(self, time):
        return Gaze([(a, min(b, time + CENSOR), kind) for a, b, kind in self.records if a <= time])


def load_gaze(archive, dialogue, role, types, counts):
    records = []
    for node in read(archive, f"gaze/{dialogue}.{role}.gaze.xml"):
        if node.tag != "look":
            continue
        start, end = source_span(node, allow_reversed=True)
        if start > end:
            counts["reversed gaze"] += 1
            records.append((end, start, None))
            continue
        if start == end:
            counts["zero gaze"] += 1
            continue
        pointers = [ch.get("href") for ch in node if ch.get("role") == "type"]
        kind = types.get(pointers[0]) if len(pointers) == 1 else None
        if kind is None:
            counts["unknown gaze"] += 1
        records.append((start, end, kind))
    return Gaze(records)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Map Task ZIP checksum mismatch")
    data = []
    counts = Counter()
    participants = defaultdict(set)
    maps = defaultdict(set)
    with ZipFile(path) as archive:
        if not archive.read(ROOT + "00LICENSE.txt").startswith(b"Attribution-ShareAlike 4.0 International"):
            raise ValueError("Expected CC BY-SA 4.0")
        names = set(archive.namelist())
        people = {node.attrib["id"] for node in read(archive, "corpus-resources/maptask-participants.xml")}
        types = {
            f"gaze-types.xml#id({node.attrib['id']})": node.attrib["name"]
            for node in read(archive, "ontologies/gaze-types.xml")
        }
        for node in read(archive, "corpus-resources/maptask-corpus.xml"):
            key = node.attrib["id"]
            if not all(ROOT + f"Data/gaze/{key}.{role}.gaze.xml" in names for role in "gf"):
                continue
            if node.attrib["eyecontact"] not in ("yes", "no"):
                raise ValueError(f"Unknown eye-contact condition in {key}")
            group = GROUP[node.attrib["quad"]]
            pointers = {ch.attrib["role"]: ch.attrib["href"] for ch in node}
            if len(node) != 2 or set(pointers) != {"g", "f"} or len(set(pointers.values())) != 2:
                raise ValueError(f"Invalid participant roles in {key}")
            for role, pointer in pointers.items():
                prefix = "maptask-participants.xml#id("
                if not pointer.startswith(prefix) or not pointer.endswith(")"):
                    raise ValueError(f"Invalid {role} participant pointer in {key}")
                person = pointer[len(prefix):-1]
                if person not in people:
                    raise ValueError(f"Missing {role} participant in {key}")
                participants[group].add(person)
            maps[group].add(node.attrib["map"])
            speech = [load_speech(archive, key, role, counts) for role in "gf"]
            gaze = [load_gaze(archive, key, role, types, counts) for role in "gf"]
            data.append((key, group, node.attrib["eyecontact"], speech, gaze))
    if len(data) != 46 or any(len(members[COMPONENTS[0]] & members[COMPONENTS[1]]) for members in (participants, maps)):
        raise ValueError("Unexpected paired gaze inventory or overlapping components")
    return sorted(data), counts


@dataclass(frozen=True)
class Issue:
    time: Decimal
    state: str
    cue: bool
    pause: Decimal
    word_counts: tuple
    down_age: Decimal


def recent_end(speech, time):
    index = bisect_right(speech.ends, time)
    return speech.ends[index - 1] if index else Decimal("-Infinity")


def silent(speech, start, end):
    index = bisect_right(speech.audible, (end, Decimal("Infinity"))) - 1
    return index < 0 or speech.audible[index][1] <= start


def predict(time, speech, gaze):
    last_giver = recent_end(speech[0], time)
    pause = time - last_giver
    if not STEP <= pause <= 2 or recent_end(speech[1], time) >= last_giver:
        return "previous speaker"
    if not all(silent(track, last_giver, time) for track in speech):
        return "audio in pause"
    giver, follower = [track.profile(time - HALF, time) for track in gaze]
    if len(giver) != 1 or giver[0][2] not in STATES:
        return "giver gaze"
    if not follower or follower[0][2] != "down":
        return "follower starting gaze"
    cue = len(follower) == 2 and follower[1][2] == "up" and follower[1][0] > time - STEP
    if len(follower) != 1 and not cue:
        return "follower transition"
    counts = tuple(
        bisect_right(track.words, time - STEP) - bisect_right(track.words, time - 4)
        for track in speech
    )
    return Issue(time, giver[0][2], cue, pause, counts, min(4, time - STEP - follower[0][0]))


def issues(speech, gaze, counts):
    final = min(track.coverage[-1][1] for track in speech)
    found = []
    for index in range(16, int(final / STEP) + 1):
        time = index * STEP
        if not all(track.covers(time - 4, time) for track in speech):
            counts["missing history"] += 1
            continue
        row = predict(time, speech, gaze)
        if isinstance(row, str):
            counts[row] += 1
        elif not all(track.covers(time, time + HORIZON) for track in speech):
            counts["missing follow-up"] += 1
        else:
            found.append(row)
    return found


def balance(a, b):
    return (
        abs(a.pause - b.pause),
        sum(abs(x - y) for x, y in zip(a.word_counts, b.word_counts)),
        abs(a.down_age - b.down_age),
        abs(a.time - b.time),
    )


def match(rows):
    # Chronological order across both strata maintains chronological order within each stratum.
    occupied = []
    pairs = []
    controls = {state: [row for row in rows if not row.cue and row.state == state] for state in STATES}
    times = {state: [row.time for row in controls[state]] for state in STATES}

    def free(time):
        index = bisect_left(occupied, time)
        return (
            (index == 0 or time - occupied[index - 1] >= 2)
            and (index == len(occupied) or occupied[index] - time >= 2)
        )

    for row in rows:
        if not row.cue or not free(row.time):
            continue
        left = bisect_left(times[row.state], row.time - 60)
        right = bisect_right(times[row.state], row.time + 60)
        eligible = [
            control for control in controls[row.state][left:right]
            if abs(control.time - row.time) >= 2 and abs(control.pause - row.pause) <= STEP and free(control.time)
        ]
        if eligible:
            control = min(eligible, key=lambda candidate: (*balance(row, candidate), candidate.time))
            pairs.append((row, control))
            occupied.extend((row.time, control.time))
            occupied.sort()
    return pairs


def label(time, speech):
    onsets = []
    for track in speech:
        at = bisect_right(track.words, time)
        onsets.append(track.words[at] if at < len(track.words) and track.words[at] <= time + HORIZON else None)
    giver, follower = onsets
    if giver is None and follower is None:
        return "neither"
    if giver is None:
        return "follower"
    if follower is None:
        return "giver"
    if abs(giver - follower) <= MARGIN:
        return "tie"
    return "giver" if giver < follower else "follower"


def support(selected, floor):
    result = {}
    for group in COMPONENTS:
        members = [rows for (dialogue, component), rows in selected.items() if component == group]
        result[group] = [len(members), *(sum(a.state == state for rows in members for a, _ in rows) for state in STATES)]
    return result, all(all(n >= m for n, m in zip(row, floor)) for row in result.values())


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def difference(pairs, tie_a, tie_b):
    value = {"neither": 0, "follower": 0, "giver": 1}
    return mean(value.get(a, tie_a) - value.get(b, tie_b) for a, b in pairs)


def summaries(outcomes):
    def components(omit=None, worst=False):
        result = {}
        for group in COMPONENTS:
            strata = {state: [] for state in STATES}
            for (dialogue, component), rows in outcomes.items():
                if component != group or dialogue == omit:
                    continue
                for state in STATES:
                    ties = (0.5, 0.5)
                    if worst:
                        ties = (1, 0) if state == "up" else (0, 1)
                    strata[state].append(difference(rows[state], *ties))
            up, down = (mean(strata[state]) for state in STATES)
            result[group] = [up, down, up - down]
        return result

    nominal = components()
    upper = components(worst=True)
    means = [mean(values) for values in zip(*nominal.values())]
    upper_means = [mean(values) for values in zip(*upper.values())]
    leave = []
    for omit, group in outcomes:
        if sum(component == group for _, component in outcomes) > 1:
            leave.append(components(omit))
    range_ = [
        [min(values), max(values)]
        for values in zip(*[[mean(values) for values in zip(*trial.values())] for trial in leave])
    ]
    if not leave:
        range_ = None
    return {"components": nominal, "mean": means, "worst": upper, "worst_mean": upper_means,
            "leave_range": range_, "leave_groups_negative": all(
                row[0] < 0 and row[2] < 0 for trial in leave for row in trial.values())}


def analyze(data, shift, audit):
    counts = Counter()
    inventory = {}
    picked = {"yes": {}, "no": {}}
    pooled = defaultdict(Counter)
    all_pairs = defaultdict(Counter)
    speech_by = {}
    for key, group, eye, speech, gaze in data:
        speech_by[key] = speech
        current_gaze = gaze[0], gaze[1].shift(shift)
        rows = issues(speech, current_gaze, counts)
        if rows:
            for row in (rows[0], rows[-1]):
                timed = [track.prefix(row.time) for track in speech]
                visual = [track.prefix(row.time) for track in current_gaze]
                assert predict(row.time, timed, visual) == row
                counts["prefix checks"] += 1
        flag = f"{eye} {group}"
        pooled[flag]["dialogues"] += 1
        pooled[flag].update(f"{row.state} {'cue' if row.cue else 'control'}" for row in rows)
        pairs = match(rows)
        all_pairs[flag].update(a.state for a, _ in pairs)
        if {a.state for a, _ in pairs} == set(STATES):
            picked[eye][key, group] = pairs
        for a, b in pairs:
            if audit is not None:
                audit.append([str(shift), key, a.state, str(a.time), str(b.time)])
    for eye, floors in (("yes", (5, 10, 10)), ("no", (3, 5, 5))):
        selected = picked[eye]
        size, enough = support(selected, floors)
        result = {"support": size, "structural_gate": enough}
        result["all_pairs"] = {group: dict(all_pairs[f"{eye} {group}"]) for group in COMPONENTS}
        result["eligible"] = {group: dict(pooled[f"{eye} {group}"]) for group in COMPONENTS}
        inventory[eye] = result
        if not enough:
            continue
        labels = defaultdict(Counter)
        deltas = defaultdict(list)
        outcomes = {}
        for (key, group), pairs in selected.items():
            strata = {state: [] for state in STATES}
            for a, b in pairs:
                a_label, b_label = [label(row.time, speech_by[key]) for row in (a, b)]
                strata[a.state].append((a_label, b_label))
                labels[f"{group} {a.state} cue"][a_label] += 1
                labels[f"{group} {a.state} control"][b_label] += 1
                deltas[f"{group} {a.state}"].append(balance(a, b))
                if audit is not None:
                    audit.append([str(shift), key, a.state, str(a.time), str(b.time), a_label, b_label])
            outcomes[key, group] = strata
        result["labels"] = labels
        result["balance"] = {key: [float(mean(values)) for values in zip(*rows)] for key, rows in deltas.items()}
        class_gate = all(
            sum(labels[f"{group} {state} {arm}"]["giver"] for arm in ("cue", "control")) >= 5
            and sum(labels[f"{group} {state} {arm}"][label] for arm in ("cue", "control") for label in ("follower", "neither")) >= 5
            for group in COMPONENTS for state in STATES
        )
        result["class_gate"] = class_gate
        if eye == "no" or class_gate:
            result["gain"] = summaries(outcomes)
    return {"counts": counts, **inventory}


def verdict(clocks):
    results = [clock["yes"] for clock in clocks.values()]
    if any("gain" not in result for result in results):
        return "insufficient support at one or more clocks"
    comparisons = [result["gain"] for result in results]
    valid = all(
        all(gain["mean"][index] <= limit if index == 0 else gain["mean"][index] < limit
            for index, limit in ((0, -0.05), (2, 0)))
        and all(row[0] < 0 and row[2] < 0 for row in gain["worst"].values())
        and gain["worst_mean"][0] <= -0.05
        and gain["leave_groups_negative"]
        and gain["leave_range"][0][1] <= -0.05 and gain["leave_range"][2][1] < 0
        for gain in comparisons
    )
    if not valid:
        return "registered positive-control rule failed"
    visual = clocks["0.00"]["no"].get("gain")
    if visual and visual["mean"][2] <= comparisons[0]["mean"][2]:
        return "forecast passed, visual-access check failed"
    if visual:
        return "forecast and visual-access check passed"
    return "forecast passed, visual access unresolved"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--audit", type=Path, help="Private output only: matched timestamps and available outcomes")
    args = parser.parse_args()
    data, counts = load(args.input)
    audit = [] if args.audit else None
    clocks = {str(shift): analyze(data, shift, audit) for shift in map(Decimal, ("0.00", "-0.10", "0.10"))}
    if args.audit:
        args.audit.write_text(json.dumps(audit), encoding="utf-8")
    print(json.dumps({"source_counts": counts, "clocks": clocks, "verdict": verdict(clocks)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
