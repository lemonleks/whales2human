"""Compare dive-end forecasts from completed histories on the pinned S-GOC manifest."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
import subprocess


SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"
DIGEST = "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
PANELS = (
    ("close", "2007-03-27T21:50:00Z", "2007-03-30T00:00:00Z",
     (4400837, 4405841, 4405843, 4405963)),
    ("distant", "2007-04-03T01:41:00Z", "2007-04-10T06:00:00Z",
     (4400829, 4405883, 4405910, 4405922)),
)
STRATA = ("overlap", "disjoint")
HISTORY = 12 * 3600
CLOCK = 120
GATES = ("indexed", "no_A", "no_gap", "ambiguous", "no_B_history", "no_A_history", "scored")


@dataclass(frozen=True)
class Dive:
    tag: int
    index: int
    start: int
    end: int

    @property
    def duration(self):
        return self.end - self.start

    @property
    def key(self):
        return f"{self.tag}:{self.index}"


@dataclass(frozen=True)
class Issue:
    receiver: Dive
    companion: Dive
    age: int
    stratum: str
    own: float
    with_peer: float
    older_peer: float | None
    b_history: tuple
    a_history: tuple
    older_history: tuple

    @property
    def cell(self):
        return self.receiver.tag, bisect_right((600, 1200), self.age)

    def errors(self, actual):
        return abs(actual - self.own) / 60, abs(actual - self.with_peer) / 60

    def gain(self, actual):
        first, second = self.errors(actual)
        return first - second


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    if int(stamp) != stamp:
        raise ValueError(f"noninteger timestamp: {value}")
    return int(stamp)


def read():
    data = subprocess.check_output(["git", "show", SOURCE])
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("pinned manifest checksum mismatch")
    reader = csv.DictReader(data.decode("utf-8").splitlines())
    if reader.fieldnames != ["whale", "leaves", "turns", "back", "deepest_m"]:
        raise ValueError("unexpected header")
    spans = defaultdict(list)
    for row in reader:
        spans[int(row["whale"])].append((utc(row["leaves"]), utc(row["back"])))
    if sum(map(len, spans.values())) != 2106:
        raise ValueError("unexpected row count")
    dives = {}
    for tag, rows in spans.items():
        rows.sort()
        if any(start >= end for start, end in rows) or any(
            earlier[1] > later[0] for earlier, later in zip(rows, rows[1:])
        ):
            raise ValueError(f"invalid chronology: {tag}")
        dives[tag] = tuple(Dive(tag, index, *span) for index, span in enumerate(rows, 1))
    return dives


def gap_stratum(a_start, a_end, b_start, b_end):
    if all(
        max(a_start + shift, b_start) < min(a_end + shift, b_end)
        for shift in (-CLOCK, CLOCK)
    ):
        return "overlap"
    if a_end + CLOCK <= b_start or b_end <= a_start - CLOCK:
        return "disjoint"
    return "ambiguous"


def peer_estimate(history, start, age):
    kept = tuple(dive for dive in history if dive.duration > age)
    if len(kept) < 2:
        return None, kept
    return start + median([dive.duration for dive in kept]), kept


def build_issue(records, starts, b, tags, blocked=frozenset()):
    t = b.start
    peers = []
    for tag in tags:
        if tag == b.tag or frozenset((tag, b.tag)) == blocked:
            continue
        pos = bisect_right(starts[tag], t) - 1
        if pos >= 0:
            candidate = records[tag][pos]
            if candidate.start <= t - 300 and candidate.end > t:
                peers.append(candidate)
    if not peers:
        return "no_A", None
    a = min(peers, key=lambda dive: (-dive.start, dive.tag))
    b_rows, a_rows = records[b.tag], records[a.tag]
    if b.index < 2 or a.index < 2:
        return "no_gap", None
    previous_b, previous_a = b_rows[b.index - 2], a_rows[a.index - 2]
    if previous_b.end >= t or previous_a.end >= a.start:
        return "no_gap", None
    stratum = gap_stratum(previous_a.end, a.start, previous_b.end, t)
    if stratum == "ambiguous":
        return stratum, None
    first = max(1, bisect_left(starts[b.tag], t - HISTORY))
    b_candidates = [
        (dive, past) for past, dive in zip(b_rows[first - 1:b.index - 2], b_rows[first:b.index - 1])
        if past.end < dive.start and dive.end < t
    ][-8:]
    if len(b_candidates) < 3:
        return "no_B_history", None
    gap_b, previous_duration = t - previous_b.end, previous_b.duration
    nearest = sorted(b_candidates, key=lambda pair: (
        abs(pair[0].start - pair[1].end - gap_b) + abs(pair[1].duration - previous_duration),
        -pair[0].start,
    ))[:3]
    b_history = tuple(dive for dive, _ in nearest)
    own = t + median([dive.duration for dive in b_history])

    earliest = bisect_left(starts[a.tag], a.start - HISTORY)
    recent = [dive for dive in a_rows[earliest:a.index - 1] if dive.end < a.start][-10:]
    age = t - a.start
    expected, a_history = peer_estimate(recent[-5:], a.start, age)
    if expected is None:
        return "no_A_history", None
    older, older_history = peer_estimate(recent[:-5], a.start, age)
    return "scored", Issue(
        b, a, age, stratum, own, (own + expected) / 2,
        None if older is None else (own + older) / 2,
        b_history, a_history, older_history,
    )


def collect(dives, panel, omit=None, blocked=frozenset(), shift=None):
    _, start, end, tags = panel
    tags = tuple(tag for tag in tags if tag != omit)
    bounds = utc(start), utc(end)
    records = dict(dives)
    if shift is not None:
        tag, seconds = shift
        records[tag] = tuple(
            Dive(tag, dive.index, dive.start + seconds, dive.end + seconds) for dive in records[tag]
        )
    starts = {tag: [dive.start for dive in records[tag]] for tag in tags}
    counts = Counter()
    issues = []
    for tag in tags:
        for b in records[tag]:
            if bounds[0] <= b.start < bounds[1]:
                counts["indexed"] += 1
                status, issue = build_issue(records, starts, b, tags, blocked)
                counts[status] += 1
                if issue:
                    issues.append(issue)
    return counts, issues


def subset(issues, stratum):
    return [issue for issue in issues if issue.stratum == stratum]


def average_gain(issues):
    return mean([issue.gain(issue.receiver.end) for issue in issues]) if issues else None


def contrast(issues):
    cells = defaultdict(list)
    for issue in issues:
        cells[issue.cell].append(issue)
    matched = {}
    for key, selected in sorted(cells.items()):
        overlap, disjoint = (subset(selected, kind) for kind in STRATA)
        if overlap and disjoint:
            matched[key] = (
                len(overlap), len(disjoint), average_gain(overlap) - average_gain(disjoint)
            )
    overlap, disjoint = (average_gain(subset(issues, kind)) for kind in STRATA)
    return overlap, None if None in (overlap, disjoint) else overlap - disjoint, matched


def standardized(cells):
    return mean([row[2] for row in cells.values()]) if cells else None


def fmt(number):
    return "undefined" if number is None else f"{number:.6f}"


def print_stratum(label, issues):
    if not issues:
        print(f"{label} n=0 errors=undefined")
        return
    own, peer = zip(*(issue.errors(issue.receiver.end) for issue in issues))
    gains = [issue.gain(issue.receiver.end) for issue in issues]
    older = [issue for issue in issues if issue.older_peer is not None]
    n_a = len({issue.companion.tag for issue in issues})
    n_b = len({issue.receiver.tag for issue in issues})
    n_a_history = len({d.key for i in issues for d in i.a_history})
    n_b_history = len({d.key for i in issues for d in i.b_history})
    print(f"{label} n={len(issues)} own={fmt(mean(own))} peer={fmt(mean(peer))} "
          f"gain={fmt(mean(gains))} median={fmt(median(gains))} "
          f"A={n_a} B={n_b} history_A={n_a_history} history_B={n_b_history}")
    if older:
        elder_error = mean([abs(i.receiver.end - i.older_peer) / 60 for i in older])
        newer_error = mean([i.errors(i.receiver.end)[1] for i in older])
        history_count = len({d.key for i in older for d in i.older_history})
        print(f"{label} older_n={len(older)} recent={fmt(newer_error)} "
              f"older={fmt(elder_error)} older_history_A={history_count}")
    else:
        print(f"{label} older_n=0")


def signature(issues):
    rows = [
        f"{i.receiver.key},{i.companion.key},{i.stratum},{i.age},"
        f"{i.own:.2f},{i.with_peer:.2f},{i.receiver.end}"
        for i in issues
    ]
    return sha256("\n".join(sorted(rows)).encode("utf-8")).hexdigest()


def print_contrast(label, issues):
    overlap, raw, cells = contrast(issues)
    counts = "/".join(str(len(subset(issues, kind))) for kind in STRATA)
    adjusted = standardized(cells)
    print(f"{label} n={counts} overlap={fmt(overlap)} raw={fmt(raw)} "
          f"standardized={fmt(adjusted)} sha256={signature(issues)}")
    return overlap, raw, adjusted, cells


def report(dives):
    panels = {}
    for panel in PANELS:
        label, _, _, tags = panel
        counts, issues = collect(dives, panel)
        panels[label] = issues
        print(label, " ".join(f"{gate}={counts[gate]}" for gate in GATES),
              f"issues={counts['indexed'] - counts['no_A']}")
        for kind in STRATA:
            relevant = subset(issues, kind)
            print_stratum(f"{label} {kind}", relevant)
            for tag in tags:
                selected = [i for i in relevant if i.receiver.tag == tag]
                print(f"{label} {kind} B={tag} n={len(selected)} gain={fmt(average_gain(selected))}")
        overlap, raw, adjusted, cells = print_contrast(label, issues)
        for key, (yes, no, difference) in cells.items():
            print(f"{label} cell B={key[0]} phase={key[1]} n={yes}/{no} "
                  f"weight=1/{len(cells)} gain_difference={fmt(difference)}")
        omissions = [
            print_contrast(f"{label} omit_B={tag}", [i for i in issues if i.receiver.tag != tag])
            for tag in tags
        ]
        if label == "close":
            supported = all(len(subset(issues, kind)) >= 6 for kind in STRATA)
            supported = supported and len({tag for tag, _ in cells}) >= 2
            omissions_positive = all(v is None or v > 0 for row in omissions for v in row[:3])
            target = (
                supported and overlap >= 1 and raw > 0 and adjusted > 0 and omissions_positive
            )
            verdict = "INSUFFICIENT_SUPPORT" if not supported else (
                "MEETS_TARGET" if target else "MISSES_TARGET"
            )
            print(f"verdict={verdict}")
            for name, options in (
                ("omit_both_roles=4405963", {"omit": 4405963}),
                ("omit_pair=4405841:4405963", {"blocked": frozenset((4405841, 4405963))}),
            ):
                _, selected = collect(dives, panel, **options)
                print_contrast(f"{label} {name}", selected)
        for tag in tags:
            for seconds in (-CLOCK, CLOCK):
                _, selected = collect(dives, panel, shift=(tag, seconds))
                print_contrast(f"{label} shift={tag}:{seconds:+d}", selected)
    return panels


def save_cases(path, panels):
    fields = (
        "panel", "B", "A", "stratum", "A_age_s", "observed_return_utc_s",
        "own_utc_s", "with_peer_utc_s", "older_peer_utc_s", "gain_min", "B_history",
        "A_history", "older_A_history",
    )
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        for panel, issues in panels.items():
            for issue in issues:
                writer.writerow((
                    panel, issue.receiver.key, issue.companion.key, issue.stratum, issue.age,
                    issue.receiver.end, issue.own, issue.with_peer, issue.older_peer,
                    issue.gain(issue.receiver.end),
                    ";".join(dive.key for dive in issue.b_history),
                    ";".join(dive.key for dive in issue.a_history),
                    ";".join(dive.key for dive in issue.older_history),
                ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="write a private case-level audit table")
    args = parser.parse_args()
    panels = report(read())
    if args.cases:
        save_cases(args.cases, panels)


if __name__ == "__main__":
    main()
