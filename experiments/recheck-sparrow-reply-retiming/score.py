"""Frozen paired risk sets for two cumulative Java sparrow call horizons."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import accumulate
from math import prod
from pathlib import Path

FILES = {
    "labelled_vocalization_data.csv": "e1eb57d11f3228fe4f7f8d478d9edd61e08d95f5fa4cb385f4e0c5c3200f9648",
    "experimental_conditions.csv": "1666c028d45c3227299cbeb5141b4d2f4e221e7dcfd19b26f5a34d30828cd649",
}
HZ = 1_000_000
HORIZONS = (300_000, 5_000_000)
BOUND = 25_000


@dataclass(frozen=True, order=True)
class Mark:
    start: int
    end: int
    kind: str
    line: int


class Stream:
    def __init__(self, marks, offset=0):
        self.marks = tuple(Mark(m.start + offset, m.end + offset, m.kind, m.line) for m in marks)
        self.starts = tuple(m.start for m in self.marks)
        self.prefix_end = tuple(accumulate((m.end for m in self.marks), max))
        self.calls = tuple(m for m in self.marks if m.kind == "call")
        self.call_starts = tuple(m.start for m in self.calls)

    def busy(self, start, stop, excluded=None):
        """Intervals that intersect [start, stop), plus any onset at stop."""
        index = bisect_right(self.starts, stop)
        if excluded is None:
            return bool(index and self.prefix_end[index - 1] > start)
        while index and self.prefix_end[index - 1] > start:
            mark = self.marks[index - 1]
            if mark.line != excluded and mark.end > start:
                return True
            index -= 1
        return False

    def before(self, start):
        return bisect_left(self.starts, start) - bisect_left(self.starts, start - 5 * HZ)

    def history(self, end):
        index = bisect_left(self.call_starts, end)
        if index < 3:
            return None
        b0, b1, b2 = self.call_starts[index - 3:index]
        return end - b2, b2 - b1, b1 - b0

    def count(self, start, horizon, calls_only=True):
        starts = self.call_starts if calls_only else self.starts
        return bisect_right(starts, start + horizon) - bisect_right(starts, start)


def read_sources(folder):
    tables = {}
    for name, expected in FILES.items():
        path = folder / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"{name}: SHA-256 mismatch")
        print(f"SHA256 {name} {actual}")
        with path.open(encoding="utf-8-sig", newline="") as source:
            tables[name] = list(csv.DictReader(source))
    keys = {}
    for row in tables["experimental_conditions.csv"]:
        session = int(row["session"])
        for phase in ("pre", "exp", "post"):
            part = row[f"partname_{phase}"].strip()
            if not part or part in keys or (session, phase) in keys.values():
                raise ValueError(f"metadata part key: {session} {phase}")
            keys[part] = session, phase
    parts = {key: defaultdict(list) for key in keys.values()}
    duplicates, invalid = set(), defaultdict(set)
    for line, row in enumerate(tables["labelled_vocalization_data.csv"], 2):
        part = row["part"].strip()
        if part not in keys:
            raise ValueError(f"annotation row {line}: part is missing from metadata")
        key = keys[part]
        bird = row["id"]
        try:
            times = [Decimal(row[field]) for field in ("onset", "offset")]
            if not all(value.is_finite() for value in times) or not 0 <= times[0] < times[1] <= 900:
                raise ValueError("bad interval")
            if not bird.strip() or (key[1] == "exp" and row["phase"] != "F2F"):
                raise ValueError("invalid ID or F2F phase")
            ticks = [int(value * HZ) for value in times]
            if [Decimal(value) / HZ for value in ticks] != times:
                raise ValueError("precision beyond microsecond input")
        except (ArithmeticError, ValueError) as error:
            invalid[key].add(str(error))
            continue
        dedup = (key, bird, row["type"], *ticks)
        if dedup not in duplicates:
            parts[key][bird].append(Mark(*ticks, row["type"], line))
        duplicates.add(dedup)
    duplicate_count = len(tables["labelled_vocalization_data.csv"]) - sum(
        len(marks) for part in parts.values() for marks in part.values()
    )
    if invalid:
        duplicate_count = Counter(
            (keys[row["part"].strip()], row["id"], row["type"], row["onset"], row["offset"])
            for row in tables["labelled_vocalization_data.csv"]
            if keys[row["part"].strip()] not in invalid
        )
        duplicate_count = sum(count - 1 for count in duplicate_count.values())
    print(f"BLOCKS total={len(parts)} invalid={len(invalid)} duplicates={duplicate_count}")
    for key, reasons in sorted(invalid.items()):
        print("INVALID", *key, ", ".join(sorted(reasons)))
        del parts[key]
    return {key: {bird: sorted(marks) for bird, marks in part.items()} for key, part in parts.items()}


def choose_matches(a, b, cue, history):
    duration = cue.end - cue.start
    tolerances = [max(500_000, value) for value in history[:3]]
    denominators = (*tolerances, 1, 1)
    scale = prod(denominators)
    multipliers = [scale // denominator for denominator in denominators]
    matches = []
    for direction in (-1, 1):
        best = None
        for distance in range(5 * HZ, 30 * HZ + 1, 50_000):
            end = cue.end + direction * distance
            start = end - duration
            if start < 5 * HZ or end > 895 * HZ:
                continue
            serial = b.history(end)
            if serial is None:
                continue
            differences = [abs(value - peer) * 5 for value, peer in zip(history, serial)]
            if any(delta > allowed for delta, allowed in zip(differences, tolerances)):
                continue
            if a.busy(start - 300_000, end) or b.busy(start - 10_000, end):
                continue
            activity = a.before(start), b.before(start)
            differences.extend(abs(value - peer) for value, peer in zip(history[3:], activity))
            if max(differences[3:]) > 1:
                continue
            rank = sum(delta * factor for delta, factor in zip(differences, multipliers)), distance, end
            if best is None or rank < best[0]:
                best = rank, (*serial, *activity)
        matches.append(None if best is None else (best[0][2], best[1]))
    return matches


def opportunities(session, a_id, b_id, phase, a, b, status, failures):
    for cue in a.calls:
        history = b.history(cue.end)
        status["candidates"] += 1
        if cue.start < 5 * HZ or cue.end > 895 * HZ:
            failed = "edge"
        elif a.busy(cue.start - 300_000, cue.end, cue.line):
            failed = "cue_competing_A"
        elif b.busy(cue.start - 10_000, cue.end):
            failed = "cue_already_B"
        elif history is None:
            failed = "cue_no_history"
        else:
            failed = None
        if failed is None:
            status["eligible"] += 1
            history = (*history, a.before(cue.start), b.before(cue.start))
            before, after = choose_matches(a, b, cue, history)
            if before is None or after is None:
                failed = (
                    "no_shams" if before is None and after is None
                    else "no_before" if before is None else "no_after"
                )
        if failed is not None:
            status[failed] += 1
            failures.append((session, a_id, b_id, phase, cue.line, cue.end, failed))
            continue
        ends = cue.end, before[0], after[0]
        counts = tuple(b.count(end, horizon) for horizon in HORIZONS for end in ends)
        follow_a = tuple(a.count(end, horizon, calls_only=False) for horizon in HORIZONS for end in ends)
        yield Case(session, a_id, b_id, phase, cue.line, ends, counts, follow_a, (history, before[1], after[1]))


@dataclass(frozen=True)
class Case:
    session: int
    a: str
    b: str
    phase: str
    line: int
    ends: tuple
    counts: tuple
    follow_a: tuple
    histories: tuple


def generate(parts, offset=0, solo=False):
    cases, failures = [], []
    status = Counter()
    status["eligible_middle_blocks"] = 0
    for (session, phase), birds in sorted(parts.items()):
        if phase != "exp":
            continue
        status["middle_blocks"] += 1
        if len(birds) != 2 or any(sum(m.kind == "call" for m in marks) < 10 for marks in birds.values()):
            status["middle_blocks_activity_fail"] += 1
            continue
        status["eligible_middle_blocks"] += 1
        first, second = sorted(birds)
        for a, b in ((first, second), (second, first)):
            stream_a = Stream(birds[a], offset)
            for target in ("pre", "post") if solo else ("exp",):
                actual = parts.get((session, target), {})
                if solo and set(actual) != {b}:
                    status["solo_blocks_wrong_roster"] += 1
                    continue
                status["direction_blocks"] += 1
                cases.extend(opportunities(session, a, b, target, stream_a, Stream(actual[b]), status, failures))
    return cases, status, failures


def mean(values):
    return sum(values, Fraction(0)) / len(values)


def summarize(cases):
    phase = defaultdict(list)
    for case in cases:
        phase[(case.session, case.a, case.b, case.phase)].append(case)
    direction, session, dyad = defaultdict(list), defaultdict(list), defaultdict(list)
    for (recording, sender, receiver, _), rows in phase.items():
        direction[(recording, sender, receiver)].append(rows)
    for (recording, sender, receiver), phases in direction.items():
        session[(recording, tuple(sorted((sender, receiver))))].append(phases)
    for (_, pair), directions in session.items():
        dyad[pair].append(directions)
    if not dyad:
        return len(cases), dyad, {}, (None, None)
    weights = {}
    for sessions in dyad.values():
        for directions in sessions:
            for phases in directions:
                for rows in phases:
                    weight = Fraction(1, len(dyad) * len(sessions) * len(directions) * len(phases) * len(rows))
                    for case in rows:
                        weights[case] = weight
    result = tuple(sum(weights[case] * Fraction(2 * case.counts[k] - sum(case.counts[k+1:k+3]), 2)
                       for case in cases) for k in (0, 3))
    return len(cases), dyad, weights, result


def names(cases):
    return {name for case in cases for name in (case.a, case.b)}


def form(score):
    return "NA" if score is None else f"{float(score):+.6f}"


def show_summary(name, summary):
    count, dyads, _, (early, late) = summary
    print(f"{name} anchors={count} dyads={len(dyads)} E={form(early)} L={form(late)}")


def power(summary, anchors, pairs, birds):
    return summary[0] >= anchors and len(summary[1]) >= pairs and len({
        bird for dyad in summary[1] for bird in dyad
    }) >= birds


def classification(rows):
    if not power(rows[0], 200, 8, 5) or not all(power(row, 100, 4, 4) for row in rows[1:]):
        return "support unresolved"
    limit = Fraction(1, 40)
    if any(early < limit for _, _, _, (early, _) in rows):
        return "early excess unresolved"
    if all(late >= limit and late >= early / 2 for _, _, _, (early, late) in rows):
        return "retained surplus"
    if all(abs(late) < limit and late < early / 2 for _, _, _, (early, late) in rows):
        return "catch-up"
    return "unresolved trajectory"


def report(label, cases, status, full=False):
    print(label, "coverage", " ".join(f"{key}={value}" for key, value in sorted(status.items())))
    summary = summarize(cases)
    show_summary(label, summary)
    if not cases:
        return summary
    if full:
        for s in sorted({c.session for c in cases}):
            for a, b in sorted({(c.a, c.b) for c in cases if c.session == s}):
                show_summary(f"{label} session={s} {a}>{b}", summarize([
                    c for c in cases if (c.session, c.a, c.b) == (s, a, b)
                ]))
        for dyad in sorted(summary[1]):
            paired = lambda case: tuple(sorted((case.a, case.b))) == dyad
            show_summary(f"{label} dyad={'/'.join(dyad)}", summarize([c for c in cases if paired(c)]))
            show_summary(f"{label} omit-dyad={'/'.join(dyad)}", summarize([c for c in cases if not paired(c)]))
        for phase in sorted({c.phase for c in cases}):
            show_summary(f"{label} phase={phase}", summarize([c for c in cases if c.phase == phase]))
        for index, variable in enumerate(("age", "gap1", "gap2", "A5", "B5")):
            scale = HZ if index < 3 else 1
            imbalance = mean([
                summary[2][case] * (Fraction(2 * case.histories[0][index] -
                                              case.histories[1][index] - case.histories[2][index], 2 * scale))
                for case in cases
            ]) * len(cases)
            print(f"{label} balance {variable} real-minus-sham={form(imbalance)}")
        reused = Counter((c.session, c.a, c.b, c.phase, end) for c in cases for end in c.ends[1:])
        print(f"{label} sham_repeated_uses={sum(n-1 for n in reused.values())}")
        print(f"{label} outcome_sums={' '.join(str(sum(c.counts[i] for c in cases)) for i in range(6))}")
        print(f"{label} future_A_nonzero={' '.join(str(sum(c.follow_a[i] != 0 for c in cases)) for i in range(6))}")
    return summary


def real_report(label, cases, status, full):
    summaries = [report(label, cases, status, full)]
    for bird in sorted(names(cases)):
        omitted = summarize([c for c in cases if bird not in (c.a, c.b)])
        summaries.append(omitted)
        show_summary(f"{label} omit-bird={bird}", omitted)
    result = classification(summaries)
    print(f"{label} class={result}")
    return summaries[0], result


def write_cases(path, labels):
    with path.open("w", encoding="utf-8", newline="") as dest:
        writer = csv.writer(dest, delimiter="\t", lineterminator="\n")
        writer.writerow(("variant", "session", "A", "B", "phase", "cue_csv_line",
                         "real_end_us", "before_end_us", "after_end_us", "early_real", "early_before",
                         "early_after", "late_real", "late_before", "late_after", "weight"))
        for variant, cases, weights in labels:
            for case in cases:
                writer.writerow((variant, case.session, case.a, case.b, case.phase, case.line,
                                 *case.ends, *case.counts, str(weights[case])))


def self_check():
    baseline = Stream([Mark(400_000, 420_000, "call", 5)])
    advanced = Stream([Mark(200_000, 220_000, "call", 6)])
    extra = Stream(sorted((*baseline.marks, *advanced.marks)))
    assert tuple(advanced.count(0, h) - baseline.count(0, h) for h in HORIZONS) == (1, 0)
    assert tuple(extra.count(0, h) - baseline.count(0, h) for h in HORIZONS) == (1, 1)
    assert tuple(baseline.count(0, h) - baseline.count(0, h) for h in HORIZONS) == (0, 0)
    previous = [Mark(start, start + 20_000, "call", line)
                for line, start in enumerate((1_500_000, 2_000_000, 3_000_000), 10)]
    a = Stream([Mark(9_980_000, 10_000_000, "call", 2)])
    b = Stream([*previous, Mark(10_200_000, 10_220_000, "call", 20)])
    assert not a.busy(9_680_000, 10_000_000, 2)
    assert not b.busy(9_970_000, 10_000_000)
    assert Stream([*previous, Mark(9_960_000, 9_980_000, "trill", 20)]).busy(9_970_000, 10_000_000)
    assert Stream([*previous, Mark(10_000_000, 10_020_000, "song", 20)]).busy(9_970_000, 10_000_000)
    assert b.history(10_000_000) == (7_000_000, 1_000_000, 500_000)
    assert Stream(previous).history(10_000_000) == b.history(10_000_000)
    print("SYNTHETIC advance=+1,0 extra=+1,+1 no-link=0,0 cutoff=PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--failures", type=Path)
    parser.add_argument("--synthetic-only", action="store_true")
    arguments = parser.parse_args()
    self_check()
    if arguments.synthetic_only:
        return
    if arguments.input_dir is None:
        parser.error("--input-dir is required")
    parts = read_sources(arguments.input_dir)
    labels, failures, classes = [], [], []
    for label, offset, solo in (("real", 0, False), ("solo", 0, True),
                                ("minus10ms", -10_000, False), ("plus10ms", 10_000, False)):
        cases, status, missed = generate(parts, offset, solo)
        if solo:
            summary = report(label, cases, status, True)
            early = summary[3][0]
            solo_pass = (summary[0] >= 60 and len(summary[1]) >= 4 and
                         len({case.b for case in cases}) >= 3 and early is not None and
                         abs(early) < Fraction(1, 40))
            print(f"SOLO gate={'PASS' if solo_pass else 'FAIL'}")
        else:
            summary, result = real_report(label, cases, status, offset == 0)
            classes.append(result)
        labels.append((label, cases, summary[2]))
        failures.extend((label, *row) for row in missed)
    verdict = classes[0]
    if not solo_pass and verdict in ("catch-up", "retained surplus"):
        verdict = "solo control unresolved"
    elif verdict in ("catch-up", "retained surplus") and len(set(classes)) != 1:
        verdict = "clock stress unresolved"
    print(f"VERDICT {verdict}")
    if arguments.cases is not None:
        write_cases(arguments.cases, labels)
    if arguments.failures is not None:
        with arguments.failures.open("w", encoding="utf-8", newline="") as dest:
            writer = csv.writer(dest, delimiter="\t", lineterminator="\n")
            writer.writerow(("variant", "session", "A", "B", "phase", "cue_csv_line", "end_us", "reason"))
            writer.writerows(failures)


if __name__ == "__main__":
    main()
