"""Score the frozen S01 mirrored-shape comparison."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import file_digest
from itertools import accumulate, product
import json
from pathlib import Path

SECOND = 10_000_000
MS = SECOND // 1_000
TAGS = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091a sw097a sw100a sw115b sw133a sw134a".split(),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26",
     "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"),
))
DIALOGUES_HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
LINKS_HASH = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def check_hash(path, expected):
    with path.open("rb") as handle:
        if file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")


def tick(value):
    try:
        number = Decimal(value or "")
        if number.is_finite():
            return round(number * SECOND)
    except InvalidOperation:
        return None
    return None


def integer(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


def shape(gaps):
    if 2 * max(gaps) <= 3 * min(gaps):
        return "regular"
    if 3 * gaps[-1] < 2 * gaps[0]:
        return "shortening"
    if 2 * gaps[-1] > 3 * gaps[0]:
        return "lengthening"
    return "irregular"


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    count: int
    start: int | None
    marks: tuple[int, ...]
    shape: str | None


def read_rows(path, links):
    check_hash(path, DIALOGUES_HASH)
    check_hash(links, LINKS_HASH)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        raw = dict(enumerate(csv.DictReader(handle), 2))
    barred = {52, 129, 3514}
    with links.open(encoding="utf-8-sig", newline="") as handle:
        for link in csv.DictReader(handle):
            if link["table"] != "dialogues":
                continue
            first, other = int(link["line"]), int(link["other_line"])
            for number, tag, count in (
                (first, "tag", "clicks"), (other, "other_tag", "other_clicks"),
            ):
                if (raw[number]["REC"][:6] != link[tag]
                        or integer(raw[number]["nClicks"]) != int(link[count])):
                    raise ValueError(f"Cross-view pin mismatch at row {number}")
            if link["part"] == "1" or all(integer(raw[n]["Whale"]) == 1 for n in (first, other)):
                barred.update((first, other))
            if link["click_twice"]:
                barred.add(int(link["click_twice"]))

    sections = defaultdict(list)
    for line, raw_row in raw.items():
        rec = raw_row["REC"]
        if rec[:6] not in TAGS:
            continue
        role = integer(raw_row["Whale"])
        count = integer(raw_row["nClicks"])
        start = tick(raw_row["TsTo"])
        gaps = []
        for index in range(1, min(count, 29)):
            gap = tick(raw_row.get(f"ICI{index}"))
            if gap is None or gap <= 0:
                break
            gaps.append(gap)
        marks = () if start is None else (start, *(start + t for t in accumulate(gaps)))
        typed = (
            line not in barred and role > 0 and 3 <= count <= 10
            and len(gaps) == count - 1 and min(gaps) >= 15 * MS
        )
        sections[rec].append(Row(line, role, count, start, marks, shape(gaps) if typed else None))
    return sections


@dataclass(frozen=True)
class Case:
    group: str
    rec: str
    before: Row
    target: Row
    after: Row
    previous: Row | None

    @property
    def different(self):
        return self.before.shape != self.after.shape

    @property
    def locator(self):
        return self.before.line, self.target.line, self.after.line

    def outcome(self, target):
        if self.before.shape == self.after.shape:
            return "both" if target.shape == self.before.shape else "same_flank_neither"
        if target.shape == self.before.shape:
            return "earlier"
        if target.shape == self.after.shape:
            return "later"
        return "neither"


def predict(earlier):
    return earlier.shape


def select(sections, width=2 * MS, omit_133a=False):
    cases, rejected = [], Counter()
    for rec, records in sections.items():
        tag = rec[:6]
        if omit_133a and tag == "sw133a":
            continue
        if any(row.start is None for row in records):
            rejected["invalid_onset_sections"] += 1
            rejected["invalid_onset_targets"] += sum(row.role == 1 for row in records)
            continue
        date = TAGS[tag]
        group = "2015-03-31" if date == "2015-04-01" else date
        rows = sorted(records, key=lambda row: (row.start, row.line))
        onsets = Counter(row.start for row in rows)
        points = sorted((mark, row.line) for row in rows for mark in row.marks)
        ticks = [mark for mark, _ in points]

        def conflicts(row):
            for mark in row.marks:
                lo = bisect_left(ticks, mark - width)
                hi = bisect_right(ticks, mark + width)
                if any(other != row.line for _, other in points[lo:hi]):
                    return True
            return False

        previous_focal = None
        for position, target in enumerate(rows):
            if target.role != 1:
                continue
            if position == 0 or position == len(rows) - 1:
                rejected["missing_neighbor"] += 1
            else:
                before, after = rows[position - 1], rows[position + 1]
                triple = before, target, after
                if any(onsets[row.start] != 1 for row in triple):
                    rejected["tied_onset"] += 1
                elif before.role <= 1 or before.role != after.role:
                    rejected["flank_role"] += 1
                elif before.count != after.count or any(row.shape is None for row in triple):
                    rejected["untyped_or_count"] += 1
                else:
                    left = target.start - before.marks[-1]
                    right = after.start - target.marks[-1]
                    if (target.start - before.start > 10 * SECOND
                            or after.start - target.start > 10 * SECOND
                            or min(left, right) <= 100 * MS or abs(left - right) > SECOND):
                        rejected["timing"] += 1
                    elif any(conflicts(row) for row in triple):
                        rejected["mark_conflict"] += 1
                    else:
                        prior = previous_focal
                        if prior is not None and (
                            not 0 < before.start - prior.start <= 60 * SECOND
                            or onsets[prior.start] != 1 or prior.shape is None
                            or prior.count != target.count
                            or before.start - prior.marks[-1] <= 100 * MS or conflicts(prior)
                        ):
                            prior = None
                        cases.append(Case(group, rec, before, target, after, prior))
            previous_focal = target
    return cases, rejected


def summarize(cases, use_previous=False):
    by_group = defaultdict(Counter)
    for case in cases:
        target = case.previous if use_previous else case.target
        by_group[case.group][case.outcome(target)] += 1
    counts = Counter()
    factors, earlier, later, denominators = {}, [], [], {}
    for group, values in sorted(by_group.items()):
        counts.update(values)
        n = sum(values[k] for k in ("earlier", "later", "neither"))
        if n:
            denominators[group] = n
            earlier.append(Fraction(values["earlier"], n))
            later.append(Fraction(values["later"], n))
            factors[group] = earlier[-1] - later[-1]
    total = sum(factors.values())
    n_groups = len(factors)
    estimate = total / n_groups if n_groups else None
    tail = (
        Fraction(sum(sum(sign * value for sign, value in zip(signs, factors.values())) >= total
                     for signs in product((-1, 1), repeat=n_groups)), 2 ** n_groups)
        if n_groups else None
    )
    deletion = (
        {group: (total - value) / (n_groups - 1) for group, value in factors.items()}
        if n_groups > 1 else {}
    )
    largest = min(denominators, key=lambda group: (-denominators[group], group), default=None)
    n_difference = sum(denominators.values())
    return {
        "cases": len(cases), "different": n_difference, "counts": dict(counts),
        "excerpts": len({case.rec for case in cases if case.different}),
        "groups": n_groups, "by_group": dict(by_group),
        "earlier_rate": sum(earlier) / n_groups if n_groups else None,
        "later_rate": sum(later) / n_groups if n_groups else None,
        "difference": estimate, "tail": tail, "largest": largest, "deletion": deletion,
    }


def evaluate(sections):
    panels = {}
    ledgers = {}
    for label, width, omit in (("primary", 2, False), ("5ms", 5, False), ("omit_133a", 2, True)):
        cases, rejected = select(sections, width * MS, omit)
        ledgers[label] = cases
        panels[label] = summarize(cases) | {
            "exclusions": dict(rejected), "selected_targets": len(cases) + sum(
                n for reason, n in rejected.items() if reason != "invalid_onset_sections"
            ),
        }
    primary = panels["primary"]
    supported = primary["different"] >= 30 and primary["groups"] >= 6
    passes = (
        supported and primary["difference"] >= Fraction(1, 10)
        and primary["tail"] <= Fraction(1, 20) and min(primary["deletion"].values()) > 0
    )
    panels["verdict"] = "supported" if passes else "not_supported" if supported else "inconclusive"
    history = [case for case in ledgers["primary"] if case.different and case.previous is not None]
    panels["history"] = {
        "missing": primary["different"] - len(history),
        "actual": summarize(history),
        "preceding": summarize(history, use_previous=True),
    }
    return panels, ledgers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--details", type=Path, help="private path for row-level diagnostics")
    args = parser.parse_args()
    stats, ledgers = evaluate(read_rows(args.dialogues, Path("tools/coda-pairs.csv")))
    print(json.dumps(stats, indent=2, sort_keys=True, default=str))
    if args.details:
        details = {
            label: [
                {"lines": case.locator, "group": case.group, "earlier_prediction": predict(case.before),
                 "later_prediction": case.after.shape, "target": case.target.shape,
                 "agreement": case.outcome(case.target),
                 "previous": case.previous.line if case.previous else None}
                for case in cases
            ] for label, cases in ledgers.items()
        }
        args.details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
