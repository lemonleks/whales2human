"""Run the frozen named-focal rest-hoo risk-set comparison."""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, time
from hashlib import sha256
import json
from math import floor
from pathlib import Path
from random import Random
from statistics import mean

from openpyxl import load_workbook

PINS = {
    "R-bouts.xlsx": "2d0ff8d0fc67d6e24ab1e09d31e65d544af259424d8accb67b6e1b8593ae53b4",
    "RH-bouts.xlsx": "72ec702c81af4d23af2855f09028b378ec8048fa96619a36629358723d7f0494",
    "Rest-hoo.xlsx": "3eb287b13ead19fa612cbd2fa556cae5f712f6589c4cf3567850310cef0ab8f4",
}
PHASE_BOUNDARY = date(2019, 2, 26)


def read_rows(root, name):
    path = root / name
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Input digest differs: {name}")
    with path.open("rb") as source:
        book = load_workbook(source, read_only=True, data_only=True)
        rows = iter(book["Data"].values)
        fields = next(rows)
        result = [dict(zip(fields, row)) for row in rows]
        book.close()
    return result


def token(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    text = str(value).strip().casefold()
    return "" if text == "na" else text


def clock(value):
    if not isinstance(value, time):
        return None
    return value.hour * 3600 + value.minute * 60 + value.second + value.microsecond / 1e6


def day(value):
    return value.date() if isinstance(value, datetime) else value


def link(row):
    return day(row["Date"]), token(row["ID_focal"]), clock(row["Time_start"])


def mark(row, column="Call_time"):
    return clock(row[column]), token(row["ID_caller"]), token(row["Call_ID"])


def build(root):
    records = read_rows(root, "R-bouts.xlsx")
    archive = read_rows(root, "RH-bouts.xlsx")
    raw = read_rows(root, "Rest-hoo.xlsx")
    ids = Counter(row["R_bout"] for row in records)
    linked = defaultdict(list)
    for row in archive:
        linked[link(row)].append(mark(row))
    source = Counter((day(row["Date"]), mark(row, "Time")) for row in raw)
    bouts = []
    cues = []
    exclusions = Counter()
    counts = Counter()
    for row in records:
        identifier = row["R_bout"]
        observed, focal, start = link(row)
        stop = clock(row["Time_finish"])
        if not isinstance(identifier, int) or ids[identifier] != 1:
            exclusions["bout-id"] += 1
            continue
        if not isinstance(observed, date) or not focal or focal == "zd":
            exclusions["date-or-focal"] += 1
            continue
        if start is None or stop is None or stop - start < 15:
            exclusions["rest-boundary"] += 1
            continue
        length = row["Length_sec"]
        if isinstance(length, (float, int)) and abs(length - (stop - start)) > 1:
            exclusions["duration-disagreement"] += 1
            continue
        roster = [token(member) for member in token(row["ID_present"]).split(";")]
        party = frozenset(roster)
        if "" in party or focal not in party or len(roster) != len(party) or len(party) != row["Nb_ind"]:
            exclusions["roster"] += 1
            continue
        when, caller, call_id = mark(row)
        role = token(row["Caller_fo"])
        tagged = token(row["Call_yn"])
        if tagged == "yes":
            expected_role = "focal" if focal == caller else "other"
            if not caller or not call_id or role != expected_role or when is None or not start <= when <= stop:
                exclusions["malformed-marked-bout"] += 1
                continue
        elif tagged != "no" or caller or call_id or role or token(row["Call_time"]):
            exclusions["malformed-unmarked-bout"] += 1
            continue
        related = linked[observed, focal, start]
        valid_times = [other_time for other_time, _, _ in related if other_time is not None]
        unknown_time = any(other_time is None for other_time, _, _ in related)
        first = min(valid_times + ([when] if when is not None else []), default=None)
        bout = (identifier, observed, focal, start, stop, party, first, unknown_time)
        bouts.append(bout)
        if tagged == "no":
            counts["unmarked_with_rh_call"] += bool(related)
        if tagged != "yes" or role != "other":
            continue
        counts["valid_other_mark_before_cue_checks"] += 1
        if unknown_time or first != when or any(t == when and c != caller for t, c, _ in related):
            exclusions["cue-earlier-or-conflicting-rh"] += 1
            continue
        if not any(t == when and c == caller and i == call_id for t, c, i in related):
            counts["cue_missing_rh_counterpart"] += 1
        if caller not in party or source[observed, (when, caller, call_id)] != 1:
            exclusions["cue-caller-or-raw-confirmation"] += 1
            continue
        if when - start < 15 or stop <= when:
            exclusions["cue-not-at-risk"] += 1
            continue
        cues.append((bout, when, caller, call_id))
    print(f"Inputs verified: {len(records)} bout rows, {len(archive)} RH rows, {len(raw)} raw rows")
    print(f"Usable bouts: {len(bouts)}; exposed cues: {len(cues)}")
    print("Input audit:", dict(sorted(counts.items())))
    print("Exclusions:", dict(sorted(exclusions.items())))
    return bouts, cues


def match(bouts, cues, exact_roster=False):
    choices = []
    for cue in cues:
        exposed, when, caller, _ = cue
        identifier, observed, focal, start, _, party, _, _ = exposed
        age = when - start
        possible = []
        for candidate in bouts:
            other_id, other_day, other_focal, other_start, other_stop, other_party, first, unknown = candidate
            landmark = other_start + age
            if other_id == identifier or other_focal != focal or unknown:
                continue
            if (observed <= PHASE_BOUNDARY) != (other_day <= PHASE_BOUNDARY):
                continue
            if len(other_party) != len(party) or caller not in other_party:
                continue
            if exact_roster and other_party != party:
                continue
            if landmark >= other_stop or (first is not None and first <= landmark):
                continue
            distance = abs(when - landmark)
            if distance > 7200:
                continue
            key = (abs((observed - other_day).days), distance, other_day, other_start, other_id)
            possible.append((key, candidate, landmark))
        choices.append(((len(possible), observed, when, identifier), cue, possible))
    used = set()
    pairs = []
    for _, cue, possible in sorted(choices):
        for _, control, landmark in sorted(possible):
            if control[0] not in used:
                pairs.append((cue, control, landmark))
                used.add(control[0])
                break
    available = [cue for _, cue, possible in choices if possible]
    assigned = {cue[0][0] for cue, _, _ in pairs}
    case_audit = [
        {
            "cue_bout": cue[0][0],
            "cue_date": cue[0][1].isoformat(),
            "eligible_controls": len(possible),
            "assigned": cue[0][0] in assigned,
        }
        for _, cue, possible in sorted(choices)
    ]
    return pairs, available, case_audit


def components(pairs):
    parent = {}

    def find(observed):
        parent.setdefault(observed, observed)
        while parent[observed] != observed:
            observed = parent[observed]
        return observed

    for (cue, _, _, _), control, _ in pairs:
        low, high = sorted((find(cue[1]), find(control[1])))
        parent[high] = low
    grouped = defaultdict(list)
    for pair in pairs:
        grouped[find(pair[0][0][1])].append(pair)
    return dict(grouped)


def outcome(pair, horizon=60):
    (exposed, when, _, _), control, landmark = pair
    return int(exposed[4] > when + horizon), int(control[4] > landmark + horizon)


def arm_counts(pairs, horizon=60):
    cells = Counter(outcome(pair, horizon) for pair in pairs)
    return cells[1, 0] + cells[1, 1], cells[0, 1] + cells[1, 1], cells[1, 0], cells[0, 1]


def percentile(ordered, fraction):
    position = fraction * (len(ordered) - 1)
    index = floor(position)
    return ordered[index] + (position - index) * (ordered[index + 1] - ordered[index])


def bootstrap(grouped):
    totals = [(len(group), *arm_counts(group)[:2]) for _, group in sorted(grouped.items())]
    random = Random(57)
    samples = [[], [], []]
    for _ in range(10000):
        n, a, b = map(sum, zip(*random.choices(totals, k=len(totals))))
        for values, value in zip(samples, (a / n, b / n, (a - b) / n)):
            values.append(value * 100)
    return [(percentile(sorted(values), .025), percentile(sorted(values), .975)) for values in samples]


def contrast(pairs, horizon=60):
    cue, control, _, _ = arm_counts(pairs, horizon)
    return 100 * (cue - control) / len(pairs) if pairs else float("nan")


def report(label, pairs, available):
    a, b, cue_only, control_only = arm_counts(pairs)
    n = len(pairs)
    group = components(pairs)
    focals = {pair[0][0][2] for pair in pairs}
    largest_key, largest = max(group.items(), key=lambda item: (len(item[1]), -item[0].toordinal()), default=(None, []))
    print(f"{label}: {len(available)} candidate cues on {len({cue[0][1] for cue in available})} dates; {n} pairs")
    print(f"{label}: cue {a}/{n}; comparison {b}/{n}; discordant {cue_only} vs {control_only}; difference {contrast(pairs):+.2f} pp")
    print(f"{label}: {len(focals)} focals; {len(group)} date components; largest component {len(largest)}/{n}")
    print(f"{label}: date-component sizes {sorted(map(len, group.values()), reverse=True)}")
    if not n:
        print(f"{label}: insufficient support")
        return
    intervals = bootstrap(group)
    print(f"{label}: 95% intervals " + "; ".join(f"{label} [{lo:+.2f}, {hi:+.2f}] pp"
          for label, (lo, hi) in zip(("cue", "comparison", "difference"), intervals)))
    near = sum(abs(stop - anchor - 60) <= 1 for (cue, anchor_a, _, _), control, anchor_b in pairs
               for stop, anchor in ((cue[4], anchor_a), (control[4], anchor_b)))
    print(f"{label}: difference at 59 s {contrast(pairs, 59):+.2f} pp; at 61 s {contrast(pairs, 61):+.2f} pp; {near} endpoints within 1 s")
    remaining = [pair for key, block in group.items() if key != largest_key for pair in block]
    omit_focal = [contrast([pair for pair in pairs if pair[0][0][2] != focal]) for focal in sorted(focals)]
    print(f"{label}: without largest date component {contrast(remaining):+.2f} pp; focal omission range [{min(omit_focal):+.2f}, {max(omit_focal):+.2f}] pp")
    enough = n >= 24 and len(group) >= 12 and len(focals) >= 5 and 4 * len(largest) <= n
    if not enough:
        verdict = "support floor failed; inconclusive for a 15-point gain"
    elif intervals[2][0] > 0:
        strength = "point estimate reaches 15 points" if contrast(pairs) >= 15 else "point estimate below 15 points"
        reversal = contrast(remaining) < 0 or min(omit_focal) < 0
        verdict = f"positive association; {strength}" + ("; sign depends on subset" if reversal else "")
    elif intervals[2][1] < 15:
        verdict = "a 15-point gain is outside the interval"
    else:
        verdict = "inconclusive for a 15-point gain"
    print(f"{label}: {verdict}")


def private_rows(pairs):
    return [
        {
            "cue_bout": cue[0],
            "comparison_bout": control[0],
            "cue_date": cue[1].isoformat(),
            "comparison_date": control[1].isoformat(),
            "focal": cue[2],
            "caller": caller,
            "call_id": call_id,
            "cue_seconds_since_midnight": when,
            "comparison_seconds_since_midnight": landmark,
            "age_seconds": when - cue[3],
            "cue_residual_rest_seconds": cue[4] - when,
            "comparison_residual_rest_seconds": control[4] - landmark,
            "cue_continued": outcome(pair)[0],
            "comparison_continued": outcome(pair)[1],
            "weight": 1,
        }
        for pair in pairs
        for (cue, when, caller, call_id), control, landmark in [pair]
    ]


def synthetic_checks():
    observed = date(2018, 1, 1)
    party = frozenset(("f", "m"))
    cue = (1, observed, "f", 0, 120, party, 75, False)
    other = (2, observed, "f", 0, 120, party, None, False)
    short = (3, observed, "f", 0, 75, party, None, False)
    events = [(cue, 75, "m", "1")]
    pairs, _, _ = match([cue, other, short], events)
    assert len(pairs) == 1 and pairs[0][1][0] == 2 and outcome(pairs[0]) == (0, 0)
    assert int(other[4] > 60) == 1
    changed = (*other[:6], 76, False)
    later_pairs, _, _ = match([cue, changed, short], events)
    assert len(later_pairs) == 1 and later_pairs[0][2] == pairs[0][2]
    assert outcome(later_pairs[0]) == (0, 0)
    moved = (*other[:6], 75, False)
    assert not match([cue, moved, short], events)[0]
    print("Synthetic checks passed: age alignment, strict risk tie and later-call invariance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=Path("../private"))
    parser.add_argument("--pairs", type=Path, help="Optional private case-audit JSON")
    arguments = parser.parse_args()
    synthetic_checks()
    bouts, cues = build(arguments.inputs)
    pairs, available, audit = match(bouts, cues)
    report("Primary", pairs, available)
    exact, exact_available, exact_audit = match(bouts, cues, exact_roster=True)
    report("Identical roster", exact, exact_available)
    if arguments.pairs:
        data = {"primary": private_rows(pairs), "identical_roster": private_rows(exact),
                "primary_cues": audit, "identical_roster_cues": exact_audit}
        arguments.pairs.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
