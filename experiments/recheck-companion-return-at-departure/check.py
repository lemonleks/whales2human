"""Recount the frozen score by sweeping known returns and onsets in time order."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import importlib.util
from pathlib import Path
import subprocess
import sys


PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"
EXPECTED = "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
WINDOWS = [
    ("close", "2007-03-27T21:50:00+00:00", "2007-03-30T00:00:00+00:00",
     {4400837, 4405841, 4405843, 4405963}),
    ("distant", "2007-04-03T01:41:00+00:00", "2007-04-10T06:00:00+00:00",
     {4400829, 4405883, 4405910, 4405922}),
]
YES, NO = "overlap", "disjoint"


def seconds(stamp):
    return int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())


def middle(values):
    ordered = sorted(values)
    half = len(ordered) // 2
    return (Fraction(ordered[half]) if len(ordered) % 2
            else Fraction(ordered[half - 1] + ordered[half], 2))


def read():
    content = subprocess.run(["git", "cat-file", "blob", PIN], check=True, capture_output=True).stdout
    assert sha256(content).hexdigest() == EXPECTED
    lines = iter(csv.reader(content.decode().splitlines()))
    assert next(lines) == ["whale", "leaves", "turns", "back", "deepest_m"]
    by_tag = defaultdict(list)
    for tag, start, _, end, _ in lines:
        by_tag[int(tag)].append((seconds(start), seconds(end)))
    assert sum(map(len, by_tag.values())) == 2106
    return {tag: sorted(rows) for tag, rows in by_tag.items()}


def events(data, tags, shift=None):
    outputs = []
    for tag in tags:
        delta = shift[1] if shift and shift[0] == tag else 0
        for index, (start, end) in enumerate(data[tag], 1):
            start, end = start + delta, end + delta
            outputs.append((end, 0, tag, index, start))
            outputs.append((start, 1, tag, index, end))
    return sorted(outputs)


def recount(data, panel, *, omit=None, banned=None, shift=None):
    _, lower, upper, tags = panel
    lower, upper = seconds(lower), seconds(upper)
    finished = defaultdict(list)
    active = {}
    counts = Counter()
    scores = []
    for tick, kind, tag, index, far in events(data, tags - {omit}, shift):
        if kind == 0:
            start, gap, previous = active.pop(tag)
            assert start == far
            finished[tag].append((start, tick, gap, previous))
            continue

        past = finished[tag]
        previous = past[-1][1] - past[-1][0] if past else None
        gap = tick - past[-1][1] if past else None
        if lower <= tick < upper:
            counts["indexed"] += 1
            compatible = [
                (peer, stamp, rest) for peer, (stamp, rest, _) in active.items()
                if stamp + 300 <= tick and {tag, peer} != banned
            ]
            if not compatible:
                counts["no_A"] += 1
            else:
                peer, onset, rest = max(compatible, key=lambda row: (row[1], -row[0]))
                status, row = issue(past, finished[peer], tag, index, tick, far, gap, previous,
                                    peer, onset, rest)
                counts[status] += 1
                if row is not None:
                    scores.append(row)
        active[tag] = (tick, gap, previous)
    return counts, scores


def issue(b_past, a_past, b, index, now, end, b_gap, previous, a, onset, a_gap):
    if b_gap is None or a_gap is None or min(a_gap, b_gap) <= 0:
        return "no_gap", None
    # A started earlier than B by at least 300 seconds, so its shifted
    # right endpoint lies left of B's endpoint for every admissible offset.
    first_b = now - b_gap
    if first_b < onset - 120:
        kind = YES
    elif first_b >= onset + 120:
        kind = NO
    else:
        return "ambiguous", None

    histories = [old for old in reversed(b_past) if old[0] >= now - 43200
                 and old[1] < now and old[2] is not None and old[2] > 0][:8]
    if len(histories) < 3:
        return "no_B_history", None
    histories.sort(key=lambda old: (abs(old[2] - b_gap) + abs(old[3] - previous), -old[0]))
    own = now + middle([old[1] - old[0] for old in histories[:3]])
    age = now - onset
    a_histories = [old for old in reversed(a_past) if old[0] >= onset - 43200 and old[1] < onset]
    recent = [last - start for start, last, _, _ in a_histories[:5] if last - start > age]
    earlier = [last - start for start, last, _, _ in a_histories[5:10] if last - start > age]
    if len(recent) < 2:
        return "no_A_history", None
    newer = (own + onset + middle(recent)) / 2
    older = (own + onset + middle(earlier)) / 2 if len(earlier) >= 2 else None
    a_index = len(a_past) + 1
    return "scored", (b, index, a, a_index, kind, age, own, newer, end, older)


def avg(values):
    return sum(values) / len(values) if values else None


def gain(rows):
    return avg([(abs(row[8] - row[6]) - abs(row[8] - row[7])) / 60 for row in rows])


def groups(rows):
    shared = [row for row in rows if row[4] == YES]
    separate = [row for row in rows if row[4] == NO]
    return shared, separate


def means(rows):
    cells = defaultdict(list)
    for row in rows:
        age = row[5]
        cells[row[0], (age >= 600) + (age >= 1200)].append(row)
    contrasts = []
    for cell in cells.values():
        yes, no = groups(cell)
        if yes and no:
            contrasts.append(gain(yes) - gain(no))
    shared, separate = groups(rows)
    first, second = gain(shared), gain(separate)
    return first, first - second if shared and separate else None, avg(contrasts)


def digest(rows):
    encoded = sorted(
        f"{b}:{bi},{a}:{ai},{kind},{age},{float(own):.2f},{float(peer):.2f},{end}"
        for b, bi, a, ai, kind, age, own, peer, end, _ in rows
    )
    return sha256("\n".join(encoded).encode()).hexdigest()


def synthetic_and_prefix(data):
    # Load the published scorer only to test its issue-time invariants.
    path = Path(__file__).with_name("score.py")
    spec = importlib.util.spec_from_file_location("project_scorer", path)
    scorer = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = scorer
    spec.loader.exec_module(scorer)

    b, a = 2, 1
    b_rows = [(1400, 2600), (3300, 4500), (5200, 6400),
              (7100, 8300), (8400, 9600), (10800, 11700)]
    for duration, starts, peer_forecast in (
        (1200, [1000, 2700, 4400, 6100, 7800], 11700),
        (1800, [0, 2050, 4100, 6150, 7900], 12000),
    ):
        raw = {b: b_rows, a: [(t, t + duration) for t in starts] + [(10200, 13000)]}
        records = {
            tag: [scorer.Dive(tag, i, *row) for i, row in enumerate(rows, 1)]
            for tag, rows in raw.items()
        }
        ticks = {tag: [d.start for d in rows] for tag, rows in records.items()}
        status, projected = scorer.build_issue(records, ticks, records[b][-1], raw)
        assert status == "scored" and projected.stratum == YES
        assert projected.own == 12000 and projected.with_peer == peer_forecast
        if peer_forecast != 12000:
            assert projected.gain(peer_forecast) > 0
    assert scorer.gap_stratum(9000, 9620, 9600, 10800) == "ambiguous"

    verified = 0
    for label, _, _, tags in WINDOWS:
        panel = next(panel for panel in scorer.PANELS if panel[0] == label)
        records = {
            tag: [scorer.Dive(tag, i, *row) for i, row in enumerate(data[tag], 1)]
            for tag in tags
        }
        _, issues = scorer.collect(records, panel)
        for issued in issues:
            t = issued.receiver.start
            truncated = {
                tag: [scorer.Dive(tag, row.index, row.start, min(row.end, t + 1))
                      for row in rows if row.start <= t]
                for tag, rows in records.items()
            }
            starts = {tag: [row.start for row in rows] for tag, rows in truncated.items()}
            subject = truncated[issued.receiver.tag][-1]
            status, changed = scorer.build_issue(truncated, starts, subject, tags)
            assert status == "scored"
            assert (changed.companion.key, changed.stratum, changed.own, changed.with_peer, changed.older_peer) == (
                issued.companion.key, issued.stratum, issued.own, issued.with_peer, issued.older_peer
            )
            verified += 1
    print(f"Prefix invariance n={verified}; three planted checks passed")


def main():
    data = read()
    for panel in WINDOWS:
        label, _, _, tags = panel
        counts, rows = recount(data, panel)
        print(label, " ".join(f"{key}={counts[key]}" for key in (
            "indexed", "no_A", "no_gap", "ambiguous", "no_B_history", "no_A_history", "scored"
        )))
        for group in groups(rows):
            own = avg([abs(row[8] - row[6]) / 60 for row in group])
            peer = avg([abs(row[8] - row[7]) / 60 for row in group])
            print(f"{label} {group[0][4]} n={len(group)} own={float(own):.6f} peer={float(peer):.6f}")
        settings = [(label, rows)]
        settings.extend((f"{label} omit_B={tag}", [row for row in rows if row[0] != tag])
                        for tag in sorted(tags))
        if label == "close":
            for name, options in (
                ("omit_both_roles=4405963", {"omit": 4405963}),
                ("omit_pair=4405841:4405963", {"banned": {4405841, 4405963}}),
            ):
                settings.append((f"{label} {name}", recount(data, panel, **options)[1]))
        for tag in sorted(tags):
            for shift in (-120, 120):
                _, perturbed = recount(data, panel, shift=(tag, shift))
                settings.append((f"{label} shift={tag}:{shift:+d}", perturbed))
        for name, cases in settings:
            numbers = ["undefined" if number is None else f"{float(number):.6f}"
                       for number in means(cases)]
            print(f"{name} overlap={numbers[0]} raw={numbers[1]} standardized={numbers[2]} "
                  f"sha256={digest(cases)}")
    synthetic_and_prefix(data)


if __name__ == "__main__":
    main()
