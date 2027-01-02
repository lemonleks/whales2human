"""Frozen S01 within-overlap comparison. Uses only Python's standard library."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from statistics import mean

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "114b 119b 061b 078a 085a 090b".split()
MS = 1_000_000


@dataclass(frozen=True)
class Mark:
    line: int
    role: int | None
    start: int
    gaps: tuple | None

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def eligible(self):
        return self.gaps is not None and len(self.gaps) >= 3 and min(self.gaps) >= 15 * MS


def ns(value):
    return int(Decimal(value) * 10**9)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected pinned S01 dialogues")
    records, bad = defaultdict(list), set()
    days = {tag[:3] for tag in TAGS}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            rec = row["REC"]
            if rec[2:5] not in days:
                continue
            try:
                start = ns(row["TsTo"])
            except (ValueError, InvalidOperation, OverflowError):
                bad.add(rec)
                continue
            try:
                gaps = tuple(ns(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                if not gaps or min(gaps) <= 0:
                    gaps = None
            except (KeyError, ValueError, InvalidOperation, OverflowError):
                gaps = None
            try:
                role = int(row["Whale"])
            except ValueError:
                role = None
            records[rec].append(Mark(line, role, start, gaps))
    return records, bad


def gap_match(a, b, limit):
    return len(a) == len(b) and all(abs(x - y) < limit for x, y in zip(a, b))


def repeats(a, b):
    return len(a) == len(b) and all(100 * max(x, y) <= 115 * min(x, y) for x, y in zip(a, b))


def proximity(focal, other, bandwidth):
    if sum(abs(x - y) <= 2 * MS for x in focal for y in other) >= 2:
        return None
    hits = [x for x in focal if other[0] <= x <= other[-1]]
    if len(hits) < 2:
        return None
    return len(hits), sum(max(0, bandwidth - min(abs(x - y) for y in other)) for x in hits)


def classes(b, a):
    if len(b.gaps) == len(a.gaps) and all(abs(x - y) <= 2 * MS for x, y in zip(b.gaps, a.gaps)):
        return "copy", None
    focal, other = b.clicks, a.clicks
    actual = [proximity(focal, other, width * MS) for width in (20, 10)]
    if actual[0] is None:
        close = sum(abs(x - y) <= 2 * MS for x in focal for y in other)
        return ("copy" if close >= 2 else "few_clicks"), None
    span = focal[-1] - b.start
    decile = (10 * (a.start - b.start)) // span
    placements = []
    for position in range(1, 100):
        if position // 10 != decile:
            continue
        delta = b.start + position * span // 100 - a.start
        clicks = tuple(mark + delta for mark in other)
        trial = [proximity(focal, clicks, width * MS) for width in (20, 10)]
        if trial[0] is not None and trial[0][0] == actual[0][0]:
            placements.append(trial)
    if len(placements) < 3:
        return "few_placements", None
    return "eligible", tuple(
        sum(2 * (ranks[i][1] < value[1]) + (ranks[i][1] == value[1]) for ranks in placements)
        > len(placements)
        for i, value in enumerate(actual)
    )


def cases(records, bad):
    views = defaultdict(list)
    for rec, rows in records.items():
        for mark in rows:
            if mark.role == 1 and mark.gaps and len(mark.gaps) >= 3:
                views[rec[2:5]].append((rec[2:6], mark))
    disputed = {
        mark.line for views_of_day in views.values() for tag, mark in views_of_day
        if tag in TAGS and any(
            tag != alt and gap_match(mark.gaps, other.gaps, 2 * MS)
            for alt, other in views_of_day
        )
    }
    counts, output = Counter(), []
    for rec, rows in sorted(records.items()):
        if rec[2:6] not in TAGS:
            continue
        if rec in bad:
            counts["bad_record"] += 1
            continue
        rows = sorted(rows, key=lambda mark: mark.start)
        focal = [mark for mark in rows if mark.role == 1]
        counts["no_neighbour"] += min(2, len(focal))
        ties = Counter(mark.start for mark in rows)
        used = set()
        for prior, center, next_mark in zip(focal, focal[1:], focal[2:]):
            triple = (prior, center, next_mark)
            if not all(mark.eligible for mark in triple):
                counts["invalid_triple"] += 1
                continue
            if any(mark.line in disputed for mark in triple):
                counts["disputed"] += 1
                continue
            center_end = center.clicks[-1]
            if (max(center.start - prior.start, next_mark.start - center.start) > 8000 * MS
                    or prior.clicks[-1] >= center.start or center_end >= next_mark.start):
                counts["followup_or_self_overlap"] += 1
                continue
            partner = next((mark for mark in rows if mark.role not in (None, 1)
                            and center.start < mark.start < center_end), None)
            if partner is None:
                counts["no_overlap"] += 1
                continue
            if not partner.eligible or partner.clicks[-1] >= next_mark.start:
                counts["partner_or_cutoff"] += 1
                continue
            quartet = (*triple, partner)
            if any(ties[mark.start] > 1 for mark in quartet) or any(
                mark.role is None and prior.start <= mark.start <= next_mark.start for mark in rows
            ):
                counts["ambiguous_role_or_onset"] += 1
                continue
            if any(
                mark not in quartet and mark.start <= center_end
                and (mark.gaps is None or mark.clicks[-1] >= center.start)
                for mark in rows
            ):
                counts["extra_overlap"] += 1
                continue
            result, bands = classes(center, partner)
            counts[result] += 1
            if bands is None:
                continue
            lines = {mark.line for mark in quartet}
            disjoint = used.isdisjoint(lines)
            if disjoint:
                used.update(lines)
            output.append((rec, center.line, *bands, repeats(center.gaps, next_mark.gaps),
                           repeats(center.gaps, prior.gaps), disjoint))
    return counts, output


def summary(cases, band, min_per_class, only_disjoint=False):
    counts = {tag: [[0, 0, 0], [0, 0, 0]] for tag in TAGS}
    for rec, _, high_20, high_10, forward, prior, disjoint in cases:
        if only_disjoint and not disjoint:
            continue
        cell = counts[rec[2:6]][high_20 if band == 20 else high_10]
        cell[0] += 1
        cell[1] += forward
        cell[2] += prior
    net, forward = [], []
    for low, high in counts.values():
        if min(low[0], high[0]) < min_per_class:
            continue
        fwd = Fraction(high[1], high[0]) - Fraction(low[1], low[0])
        back = Fraction(high[2], high[0]) - Fraction(low[2], low[0])
        forward.append(fwd)
        net.append(fwd - back)
    return {
        "counts_low_high": counts,
        "dates": len(net),
        "net": float(mean(net)) if net else None,
        "forward": float(mean(forward)) if forward else None,
        "without_one": [float(mean(net[:i] + net[i+1:])) for i in range(len(net))] if len(net) > 1 else [],
    }


def main(path):
    filters, eligible = cases(*load(path))
    modes = {
        "primary": summary(eligible, 20, 5),
        "disjoint": summary(eligible, 20, 1, only_disjoint=True),
        "ten_ms": summary(eligible, 10, 5),
    }
    primary = modes["primary"]
    verdict = "unresolved"
    if primary["dates"] >= 3:
        if primary["net"] <= 0:
            verdict = "miss"
        elif (primary["net"] >= .05 and primary["forward"] > 0
              and min(primary["without_one"]) > 0
              and all((modes[key]["net"] or 0) > 0 for key in ("disjoint", "ten_ms"))):
            verdict = "candidate"
    print(json.dumps({"filters": filters, "modes": modes, "verdict": verdict}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
