"""Recount the requested scores from season CSV tables."""

import csv
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path


NAMES = ("A", "rises", "falls", "signed", "outside_after", "before_onset",
         "B", "B_earlier", "handovers")
SIZE = Fraction(3, 100)
BIAS = Fraction(3, 400)


@dataclass
class Recording:
    length: int
    week: int
    bouts: list = field(default_factory=list)
    listeners: list = field(default_factory=list)


def week(name):
    day, hour, minute = re.search(r"(\d{8})T(\d{2})(\d{2})", name).groups()
    days = (date.fromisoformat(day) - date(1970, 1, 1)).days
    return (days * 1440 + int(hour) * 60 + int(minute)) // 10080


def read_groups(directory, seasons):
    groups = defaultdict(list)
    for season in sorted(set(seasons), key=int):
        def rows(table):
            with (directory / f"{season}-{table}.csv").open(newline="") as stream:
                yield from csv.DictReader(stream)

        recordings = {r["recording"]: Recording(round(Decimal(r["seconds"]) * 100),
                                                week(r["recording"]))
                      for r in rows("recordings")}
        for r in rows("bouts"):
            recordings[r["recording"]].bouts.append(
                (round(Decimal(r["begin"]) * 100), round(Decimal(r["end"]) * 100)))
        for r in rows("listeners"):
            if r["who"] == "listener":
                recordings[r["recording"]].listeners.append(
                    (round(Decimal(r["bearing"]) * 10),
                     [int(c, 36) for c in r["clicks_in_5s"]]))
        for name, rec in sorted(recordings.items()):
            if rec.bouts:
                rec.bouts.sort()
                groups[season, rec.length < 40000].append(rec)
    return [groups[key] for key in sorted(groups, key=lambda k: (int(k[0]), k[1]))]


def beginnings(length, bouts, counts):
    previous, last_filled = None, -1
    for begin, end in bouts:
        i = begin // 500
        if (previous is None or begin - previous > 9000) and 6000 <= begin <= length - 6000:
            counts["rules_1_2"] += 1
            if i < 37 or (i + 13) * 500 > length:
                counts["fail_3"] += 1
            elif last_filled >= i - 37:
                counts["fail_4"] += 1
            else:
                counts["beginnings"] += 1
                yield i
        # All previous bouts started before this candidate's quiet window ended
        # if it passed rule 1. Later bouts cannot intersect the window.
        previous = begin
        last_filled = max(last_filled, end // 500)


def pair_minute(x, y):
    together12 = 12 * (x & y).bit_count() - x.bit_count() * y.bit_count()
    first, second = x & ~y, y & ~x
    handovers = ((first << 1 & second) | (second << 1 & first)).bit_count()
    return together12, handovers


def values(listeners, i):
    masks = []
    for bearing, clicks in listeners:
        minutes = [sum((c >= 2) << j for j, c in enumerate(clicks[s:s + 12]))
                   for s in (i - 25, i - 12, i + 1)]
        masks.append((bearing, minutes))
        e, a, b = map(int.bit_count, minutes)
        change = abs(b - a) - abs(a - e)
        yield "A", change
        yield "rises", max(b - a, 0) - max(a - e, 0)
        yield "falls", max(a - b, 0) - max(e - a, 0)
        yield "signed", b - a
        if sum(clicks) - sum(clicks[i + 1:i + 13]) >= 30:
            yield "outside_after", change
        if sum(clicks[:i]) >= 30:
            yield "before_onset", change
    for (u, x), (v, y) in combinations(masks, 2):
        if 300 <= (u - v) % 3600 <= 3300:
            (e, _), (a, ha), (b, hb) = map(pair_minute, x, y)
            yield "B", b - a
            yield "B_earlier", a - e
            yield "handovers", 12 * (hb - ha)


def tally(groups, seed=None):
    rng = random.Random(seed) if seed is not None else None
    counts, covered, weeks = Counter(), Counter(), set()
    tables = {name: defaultdict(lambda: [0, 0]) for name in NAMES}
    for group in groups:
        m = len(group)
        if rng and m == 1:
            continue
        k = rng.randrange(1, m) if rng else 0
        for j, rec in enumerate(group):
            for i in beginnings(rec.length, group[(j + k) % m].bouts, counts):
                weeks.add(rec.week)
                seen = set()
                for name, value in values(rec.listeners, i):
                    row = tables[name][rec.week]
                    row[0] += value
                    row[1] += 1
                    seen.add(name)
                covered.update(seen)
    counts["weeks"] = len(weeks)
    return counts, covered, tables


@lru_cache(maxsize=16)
def draws(n):
    # Reuse the identical sequence produced by a fresh Random(0) for this n.
    rng = random.Random(0)
    return [tuple(rng.randrange(n) for _ in range(n)) for _ in range(4000)]


def total(table):
    # All rows store sums in twelfths of the corresponding score unit.
    s = sum(x for x, _ in table.values())
    c = sum(y for _, y in table.values())
    return s, c, Fraction(s, 12 * c) if c else None


def summary(table):
    s, c, score = total(table)
    result = dict(weeks=len(table), score=score, low=None, high=None,
                  omit_min=None, omit_max=None)
    if table:
        rows = [table[w] for w in sorted(table)]
        samples = []
        for draw in draws(len(rows)):
            num = den = 0
            for j in draw:
                x, y = rows[j]
                num += x
                den += y
            samples.append(Fraction(num, 12 * den))
        samples.sort()
        result.update(low=samples[100], high=samples[3899])
        if len(rows) > 1:
            omitted = [Fraction(s - x, 12 * (c - y)) for x, y in rows]
            result.update(omit_min=min(omitted), omit_max=max(omitted))
    return result


def reference(scores):
    ordered = sorted(x for x in scores if x is not None)
    n = len(ordered)
    return dict(count=n, mean=sum(ordered, Fraction()) / n if n else None,
                p13=ordered[12] if n == 500 else None,
                p488=ordered[487] if n == 500 else None)


def reading(stats, ref):
    if stats["omit_min"] is None or ref["count"] != 500:
        return "undefined", "undefined"
    bottom = min(stats["low"], stats["omit_min"])
    top = max(stats["high"], stats["omit_max"])
    score = stats["score"]
    direction = "none"
    if bottom > 0 and score > ref["p488"]:
        direction = "above"
    if top < 0 and score < ref["p13"]:
        direction = "below"
    small = (-SIZE < bottom and top < SIZE and -SIZE < score - ref["p488"]
             and score - ref["p13"] < SIZE and abs(ref["mean"]) <= BIAS)
    return direction, "yes" if small else "no"


def reasons(table, ref):
    failures = []
    if total(table)[1] < 200:
        failures.append("fewer than 200 cases")
    if len(table) < 12:
        failures.append("fewer than 12 weeks")
    if ref["count"] < 500:
        failures.append("missing A rotation score")
    return failures


def show(label, **fields):
    def display(value):
        return repr(float(value) if isinstance(value, Fraction) else value)
    print(label, *(f"{key}={display(value)}" for key, value in fields.items()))


def main(directory, seasons):
    groups = read_groups(directory, seasons)
    counts, covered, tables = tally(groups)
    show("bouts", **{k: counts[k] for k in
                     ("rules_1_2", "fail_3", "fail_4", "beginnings", "weeks")})
    stats = {}
    for name in NAMES:
        table = tables[name]
        stats[name] = summary(table)
        unit = "pairs" if name in ("B", "B_earlier", "handovers") else "cases"
        show(name, **{unit: total(table)[1]}, beginnings=covered[name], **stats[name])
        if name == "signed":
            lo, hi = stats[name]["low"], stats[name]["high"]
            if lo is not None and -Fraction(1, 25) < lo <= hi < Fraction(1, 25):
                print("the mean did not move by 0.04")
            elif lo is not None and (lo > 0 or hi < 0):
                print("the mean moved")
            else:
                print("not known")

    trials = []
    scores = defaultdict(list)
    for seed in range(1000):
        rotated = tally(groups, seed)[2]
        if seed < 500:
            trials.append(rotated["A"])
        for name in NAMES if seed < 500 else ("A",):
            scores[name].append(total(rotated[name])[2])
    ref = reference(scores["A"][:500])
    check = reference(scores["A"][500:])
    show("null_A", **ref)
    show("null_B", **reference(scores["B"]))
    for seed in range(5):
        show("null", seed=seed, A=scores["A"][seed], B=scores["B"][seed])

    calls = Counter()
    for table in trials:
        failures = reasons(table, check)
        if total(table)[1] >= 200 and len(table) >= 12:
            calls["readable"] += 1
        if failures:
            calls["no_verdict"] += 1
            continue
        direction, small = reading(summary(table), check)
        if direction != "none":
            calls[direction] += 1
            calls["both"] += int(small == "yes")
        else:
            calls["small_only" if small == "yes" else "neither"] += 1
    limits = dict(whole=ref["count"] == check["count"] == 500,
                  bias=ref["mean"] is not None and abs(ref["mean"]) <= BIAS,
                  false_verdicts=max(calls["above"], calls["below"]) <= 25,
                  readable=calls["readable"] >= 475)
    failures = reasons(tables["A"], ref)
    if set(seasons) == {"2022", "2024"}:
        failures.extend(f"failed {key}" for key, ok in limits.items() if not ok)
    if failures:
        print("NO VERDICT - " + ", ".join(failures))
    direction, small = reading(stats["A"], ref)
    print("would read" if failures else "verdict", "direction=" + direction, "small=" + small)
    show("null_check", **{k: calls[k] for k in
                          ("above", "below", "small_only", "both", "neither", "no_verdict",
                           "readable")})
    show("limits", **limits)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: recount.py DATA_DIR SEASON [SEASON ...]")
    main(Path(sys.argv[1]), sys.argv[2:])
