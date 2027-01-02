"""Rebuild the frozen triples with direct row and mark scans."""

from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

GROUP_TAGS = (
    ("2014-04-16", "sw106a"), ("2014-04-24", "sw114b"), ("2014-04-29", "sw119a"),
    ("2015-03-02", "sw061b"), ("2015-03-19", "sw078a"), ("2015-03-26", "sw085a"),
    ("2015-03-31", "sw090a sw091a"), ("2015-04-07", "sw097a"), ("2015-04-10", "sw100a"),
    ("2016-04-24", "sw115b"), ("2016-05-12", "sw133a"), ("2016-05-13", "sw134a"),
)
GROUP = {tag: label for label, tags in GROUP_TAGS for tag in tags.split()}
GRID = Decimal("0.0000001")


def records(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest, path.name
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(DictReader(handle))


def seconds(raw):
    try:
        return Decimal(raw).quantize(GRID, rounding=ROUND_HALF_EVEN)
    except InvalidOperation:
        return Decimal("NaN")


def role(row):
    try:
        return int(row["Whale"])
    except ValueError:
        return -1


def count(row):
    try:
        return int(row["nClicks"])
    except ValueError:
        return 0


def reconstruct(dialogues):
    links = Path("tools/coda-pairs.csv")
    raw = dict(enumerate(records(
        dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    ), 2))
    flagged = {52, 129, 3514}
    for link in records(links, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if link["table"] != "dialogues":
            continue
        a, b = int(link["line"]), int(link["other_line"])
        assert (raw[a]["REC"][:6], raw[b]["REC"][:6]) == (link["tag"], link["other_tag"])
        assert (count(raw[a]), count(raw[b])) == (int(link["clicks"]), int(link["other_clicks"]))
        if link["part"] == "1" or role(raw[a]) == role(raw[b]) == 1:
            flagged |= {a, b}
        if link["click_twice"]:
            flagged.add(int(link["click_twice"]))

    sections = defaultdict(dict)
    for line, raw_row in raw.items():
        rec = raw_row["REC"]
        if rec[:6] not in GROUP:
            continue
        size = count(raw_row)
        start = seconds(raw_row["TsTo"])
        marks = [start]
        gaps = []
        if start.is_finite():
            for i in range(1, size):
                gap = seconds(raw_row.get(f"ICI{i}", ""))
                if not gap.is_finite() or gap <= 0:
                    break
                gaps.append(gap)
                marks.append(marks[-1] + gap)
        label = None
        if (line not in flagged and role(raw_row) > 0 and 3 <= size <= 10
                and len(gaps) == size - 1 and min(gaps) >= Decimal(".015")):
            span_ratio = Fraction(max(gaps)) / Fraction(min(gaps))
            edge_ratio = Fraction(gaps[-1]) / Fraction(gaps[0])
            label = "irregular"
            if span_ratio <= Fraction(3, 2):
                label = "regular"
            elif edge_ratio < Fraction(2, 3):
                label = "shortening"
            elif edge_ratio > Fraction(3, 2):
                label = "lengthening"
        sections[rec][line] = (role(raw_row), size, label, marks)
    return sections


def compare(sections, tolerance, omit=False):
    verified, rejected = {}, Counter()
    for rec, data in sections.items():
        tag = rec[:6]
        if omit and tag == "sw133a":
            continue
        focal = [line for line, (who, _, _, _) in data.items() if who == 1]
        starts = {line: marks[0] for line, (_, _, _, marks) in data.items()}
        ends = {line: marks[-1] for line, (_, _, _, marks) in data.items()}
        if not all(t.is_finite() for t in starts.values()):
            rejected["invalid_onset_sections"] += 1
            rejected["invalid_onset_targets"] += len(focal)
            continue
        start_counts = Counter(starts.values())

        def collision(line):
            return any(
                abs(click - other) <= tolerance
                for other_line, (_, _, _, marks) in data.items()
                if other_line != line
                for click in data[line][3]
                for other in marks
            )

        for b in focal:
            key = starts[b], b
            left = [line for line, t in starts.items() if (t, line) < key]
            right = [line for line, t in starts.items() if (t, line) > key]
            if not left or not right:
                rejected["missing_neighbor"] += 1
                continue
            a = max(left, key=lambda line: (starts[line], line))
            c = min(right, key=lambda line: (starts[line], line))
            triple = (a, b, c)
            roles, counts, shapes, _ = zip(*(data[line] for line in triple))
            if sum(start_counts[starts[line]] for line in triple) != 3:
                rejected["tied_onset"] += 1
            elif not roles[0] == roles[2] > 1:
                rejected["flank_role"] += 1
            elif counts[0] != counts[2] or None in shapes:
                rejected["untyped_or_count"] += 1
            elif (max(starts[b] - starts[a], starts[c] - starts[b]) > 10
                  or min(starts[b] - ends[a], starts[c] - ends[b]) <= Decimal(".1")
                  or abs((starts[b] - ends[a]) - (starts[c] - ends[b])) > 1):
                rejected["timing"] += 1
            elif any(collision(line) for line in triple):
                rejected["mark_conflict"] += 1
            else:
                prior = max((line for line in focal if starts[line] < starts[a]),
                            key=lambda line: (starts[line], line), default=None)
                if prior is not None:
                    _, prior_count, prior_shape, _ = data[prior]
                    prior_works = (
                        starts[a] - starts[prior] <= 60 and start_counts[starts[prior]] == 1
                        and prior_shape is not None and prior_count == counts[1]
                        and starts[a] - ends[prior] > Decimal(".1") and not collision(prior)
                    )
                    if not prior_works:
                        prior = None
                prior_shape = data[prior][2] if prior is not None else None
                verified[triple] = GROUP[tag], shapes, prior, prior_shape, rec
    return verified, rejected


def score_agreement(entries, use_prior=False):
    by_group = defaultdict(Counter)
    for group, (older, current, later), _, past, _ in entries:
        target = past if use_prior else current
        if older == later:
            label = "both" if target == older else "same_flank_neither"
        else:
            label = {older: "earlier", later: "later"}.get(target, "neither")
        by_group[group][label] += 1

    difference = {}
    for group, counts in by_group.items():
        denominator = sum(counts[key] for key in ("earlier", "later", "neither"))
        if denominator:
            difference[group] = Fraction(counts["earlier"] - counts["later"], denominator)

    if not difference:
        return by_group, None, None, {}
    total = sum(difference.values())
    population = Counter({Fraction(0): 1})
    for change in difference.values():
        next_population = Counter()
        for value, n in population.items():
            next_population[value + change] += n
            next_population[value - change] += n
        population = next_population
    tail = Fraction(sum(n for x, n in population.items() if x >= total), sum(population.values()))
    average = total / len(difference)
    deletions = (
        {group: (total - value) / (len(difference) - 1) for group, value in difference.items()}
        if len(difference) > 1 else {}
    )
    return by_group, average, tail, deletions


def verify_summary(expected, rows, use_prior=False):
    groups, average, tail, deletions = score_agreement(rows, use_prior)
    assert dict(groups) == expected["by_group"]
    assert (average, tail, deletions) == (expected["difference"], expected["tail"], expected["deletion"])


def main(dialogues):
    scorer = run_path(str(Path(__file__).with_name("score.py")))
    sections = reconstruct(dialogues)
    stats, ledgers = scorer["evaluate"](scorer["read_rows"](dialogues, Path("tools/coda-pairs.csv")))
    checked = {}
    for panel, tolerance, omit in (("primary", ".002", False), ("5ms", ".005", False),
                                  ("omit_133a", ".002", True)):
        rows, exclusions = compare(sections, Decimal(tolerance), omit)
        details = ledgers[panel]
        assert len(rows) == len(details), panel
        for case in details:
            prior_line = case.previous.line if case.previous is not None else None
            prior_shape = case.previous.shape if case.previous is not None else None
            classes = (case.before.shape, case.target.shape, case.after.shape)
            assert rows[case.locator] == (case.group, classes, prior_line, prior_shape, case.rec)
            # Switch the retrospective class before reading the forecaster's one-cue input.
            changed_after = scorer["Row"](case.after.line, case.after.role, case.after.count,
                                          case.after.start, case.after.marks, "replaced")
            changed_case = scorer["Case"](case.group, case.rec, case.before, case.target,
                                          changed_after, case.previous)
            assert scorer["predict"](changed_case.before) == classes[0]
        assert dict(exclusions) == stats[panel]["exclusions"], panel
        verify_summary(stats[panel], list(rows.values()))
        checked[panel] = len(rows)
        if panel == "primary":
            history = [entry for entry in rows.values() if entry[1][0] != entry[1][2] and entry[2] is not None]
            verify_summary(stats["history"]["actual"], history)
            verify_summary(stats["history"]["preceding"], history, use_prior=True)
            checked["prior"] = len(history)
    print("Independent check agrees: " + ", ".join(f"{label}={n}" for label, n in checked.items()))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
