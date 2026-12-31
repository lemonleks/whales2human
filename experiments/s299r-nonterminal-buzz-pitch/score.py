import csv
import hashlib
import itertools
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from statistics import mean

PIN = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
TAGS = set("""
sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a
sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split())


def number(text):
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


@dataclass(frozen=True)
class Train:
    start: Decimal
    label: str
    next_label: str
    exposure: str
    duration: Decimal
    start_depth: Decimal
    end_depth: Decimal
    opening: Decimal
    average: Decimal
    vertical: Decimal
    clicks: Decimal

    @property
    def end(self):
        return self.start + self.duration

    @property
    def shift(self):
        return self.average - self.opening

    @property
    def search(self):
        return (self.label == "RC" and self.clicks is not None
                and 5 <= self.clicks <= 5 * self.duration)

    def deep(self, cutoff):
        return (self.exposure == "BP" and self.duration is not None
                and self.duration > 0 and self.end < cutoff
                and all(depth is not None and depth >= 200
                        for depth in (self.start_depth, self.end_depth)))

    def leads_to(self, next_train):
        return (self.next_label == next_train.label
                and 0 <= next_train.start - self.end <= 60)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S299R input hash differs from the plan")
    groups = defaultdict(lambda: defaultdict(set))
    cuts = defaultdict(lambda: Decimal("Infinity"))
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            tag = row["ind"].strip()
            if tag not in TAGS:
                continue
            start = number(row["sfromtot"])
            if start is None:
                raise ValueError("Missing start on an included tag")
            label, next_label, exposure = (row[field].strip() for field in
                                           ("label", "nextLabel", "ExposureType"))
            if exposure in {"CAS", "HPS", "MPS"}:
                cuts[tag] = min(cuts[tag], start)
            train = Train(start, label, next_label, exposure, *(number(row[field]) for field in
                          ("duration", "depth_first", "depth_last", "pitch_first",
                           "pitch_mean", "vspeed_mean", "ClickN")))
            groups[tag][start].add(train)
    if set(groups) != TAGS:
        raise ValueError("Pinned deployment list differs from the plan")
    return {
        tag: [next(iter(rows)) if len(rows) == 1 else None for _, rows in sorted(starts.items())]
        for tag, starts in groups.items()
    }, cuts


def opportunities(trains, cutoff):
    eligible = [train if train and train.deep(cutoff) else None for train in trains]
    for index, (a, b) in enumerate(itertools.pairwise(eligible)):
        if not (a and b and a.search and a.leads_to(b) and (b.search or b.label == "BUZZ")):
            continue
        if any(value is None for value in (a.opening, a.average, a.vertical, b.opening, b.average)):
            continue
        c = eligible[index + 2] if index + 2 < len(eligible) else None
        resumed = c and c.search and b.leads_to(c) and c.end - b.end >= 30
        yield a, b, c if resumed else None


def comparable(case, control, resumed):
    a, b, c = case
    x, y, z = control
    starts_case = {a.start, b.start, c.start} if resumed else {a.start, b.start}
    starts_control = {x.start, y.start, z.start} if resumed else {x.start, y.start}
    return (starts_case.isdisjoint(starts_control)
            and abs(b.opening - y.opening) <= Decimal("0.1")
            and abs(b.start_depth - y.start_depth) <= 150
            and abs(a.shift - x.shift) <= Decimal("0.1")
            and abs(a.vertical - x.vertical) <= Decimal("0.2")
            and y.duration * 2 >= b.duration and y.duration <= 2 * b.duration)


def block_of(day):
    return "sw16_134–136" if day in {"sw16_134", "sw16_135", "sw16_136"} else day


def format_result(groups, counts, graph, reuse):
    days = defaultdict(list)
    for tag, pairs in groups.items():
        if len(pairs) >= 5:
            days[tag[:-1]].append(tuple(mean(values) for values in zip(*pairs)))
    blocks = defaultdict(list)
    for day, estimates in days.items():
        blocks[block_of(day)].append(tuple(mean(values) for values in zip(*estimates)))
    block_means = {key: tuple(mean(values) for values in zip(*rows))
                   for key, rows in sorted(blocks.items())}
    w = [row[0] for row in block_means.values()]
    p = [row[1] for row in block_means.values()]
    residual = [a - b for a, b in zip(w, p)]
    observed = abs(sum(residual))
    tail = sum(abs(sum(value * sign for value, sign in zip(residual, signs))) >= observed
               for signs in itertools.product((-1, 1), repeat=len(residual)))
    lead = (len(residual) >= 6 and mean(residual) >= Fraction("0.035") and mean(w) > 0
            and all(sum(residual) - value > 0 for value in residual)
            and Fraction(tail, 2**len(residual)) <= Fraction("0.05"))
    return {
        **counts,
        "retained_cases": sum(len(pairs) for pairs in groups.values() if len(pairs) >= 5),
        "tags": sum(len(pairs) >= 5 for pairs in groups.values()),
        "days": len(days),
        "blocks": {key: [float(a), float(b), float(a-b)] for key, (a, b) in block_means.items()},
        "w": float(mean(w)) if w else None,
        "p": float(mean(p)) if p else None,
        "residual": float(mean(residual)) if residual else None,
        "omit_range": [float(fn((sum(residual) - value) / (len(residual) - 1)
                                for value in residual)) for fn in (min, max)]
                      if len(residual) > 1 else [],
        "tail": [tail, 2**len(residual)],
        "lead": lead,
        "unique_controls": len(reuse),
        "max_reuse": max(reuse.values(), default=0),
        "match_digest": hashlib.sha256("\n".join(sorted(graph)).encode()).hexdigest(),
    }


def evaluate(all_rows, resumed, slow):
    groups, reuse, graph = defaultdict(list), Counter(), []
    counts = dict(candidates=0, controls=0, matched=0, matches=0, positive=0, zero=0, negative=0)
    for tag, rows in all_rows.items():
        filtered = [row for row in rows if (not resumed or row[2])
                    and (not slow or abs(row[0].vertical) <= Decimal("0.2"))]
        cases = [row for row in filtered if row[1].label == "BUZZ"]
        controls = [row for row in filtered if row[1].label == "RC"]
        counts["candidates"] += len(cases)
        counts["controls"] += len(controls)
        for case in cases:
            matched = [control for control in controls if comparable(case, control, resumed)]
            if not matched:
                continue
            a, b, _ = case
            w = Fraction(b.shift) - mean(Fraction(y.shift) for _, y, _ in matched)
            p = Fraction(a.shift) - mean(Fraction(x.shift) for x, _, _ in matched)
            counts["matched"] += 1
            counts["matches"] += len(matched)
            counts["positive" if w > p else "negative" if w < p else "zero"] += 1
            groups[tag].append((w, p))
            for _, y, _ in matched:
                reuse[tag, y.start] += 1
                graph.append(f"{tag},{Fraction(b.start)},{Fraction(y.start)}")
    return format_result(groups, counts, graph, reuse)


def score(path):
    groups, cuts = read(path)
    all_rows = {tag: list(opportunities(rows, cuts[tag])) for tag, rows in groups.items()}
    return {
        "resumed": evaluate(all_rows, True, False),
        "unrestricted_follow_up": evaluate(all_rows, False, False),
        "resumed_slow_search": evaluate(all_rows, True, True),
    }


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2, sort_keys=True))
