"""Replay the frozen final-switch comparison on the pinned S19A annotations."""
import argparse
import csv
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from statistics import mean

D = Decimal
HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = dict(zip(
    "sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13".split(),
    strict=True,
))
FEATURES = ("decision", "focal_elapsed", "focal_interval", "gap", "span",
            "duration", "earlier_a_elapsed", "b_elapsed", "listing")
CALIPERS = tuple(map(D, ("60", "3", "3", "1", "2.5", ".25", "2.5", "2.5", "3")))
FOCAL_CATEGORIES = {"early_focal", "later_focal"}


def number(value):
    try:
        parsed = D(value)
    except InvalidOperation:
        return None
    return parsed if parsed.is_finite() else None


@dataclass
class Mark:
    line: int
    tag: str
    rec: str
    start: Decimal | None
    role: Decimal | None
    focal: Decimal | None
    gaps: tuple
    end: Decimal | None
    valid: bool
    disputed: bool = False

    @property
    def usable(self):
        return self.valid and not self.disputed


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("S19A SHA-256 mismatch")
    marks, alternate, counts = defaultdict(list), defaultdict(list), Counter()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            tag, rec = row["Tag"], row["REC"].strip()
            if tag == "sw133b":
                counts["sw133b_rows"] += 1
                continue
            start, role, focal, count, duration = map(
                number, (row[key] for key in ("TsTo", "Whale", "Focal", "nClicks", "Duration"))
            )
            if start is not None and start < 0:
                start = None
            gaps = ()
            if count is not None and 3 <= count <= 41 and count == int(count):
                active = tuple(number(row[f"ICI{i}"]) for i in range(1, int(count)))
                if all(gap is not None and gap > 0 for gap in active):
                    gaps = active
            end = start + sum(gaps) if start is not None and gaps else None
            valid = (end is not None and duration is not None and
                     abs(sum(gaps) - duration) <= D(".002") and role is not None and
                     role > 0 and role == int(role) and focal in (0, 1) and
                     (focal == 1) == (role == 1))
            mark = Mark(line, tag, rec, start, role, focal, gaps, end, valid)
            if role == focal == 1 and gaps:
                alternate[tag[:5], len(gaps)].append(mark)
            if tag in DATES:
                counts["canonical_rows"] += 1
                if rec:
                    marks[tag, rec].append(mark)
                else:
                    counts["blank_rec_rows"] += 1
    for group in alternate.values():
        for left, right in itertools.combinations(group, 2):
            if left.tag != right.tag and all(abs(a - b) <= D(".002")
                                             for a, b in zip(left.gaps, right.gaps)):
                left.disputed = right.disputed = True
    for key in list(marks):
        rows = marks[key]
        if any(mark.start is None for mark in rows):
            counts["unorderable_recs"] += 1
            counts["unorderable_rec_rows"] += len(rows)
            del marks[key]
            continue
        rows.sort(key=lambda mark: (mark.start, mark.line))
        for _, tied in itertools.groupby(rows, key=lambda mark: mark.start):
            group = list(tied)
            if len(group) > 1:
                counts["tied_rows"] += len(group)
                for mark in group:
                    mark.valid = False
        counts["invalid_rows"] += sum(not mark.valid for mark in rows)
        counts["disputed_rows"] += sum(mark.disputed for mark in rows)
    return marks, counts


@dataclass(frozen=True)
class Opportunity:
    key: tuple
    switch: bool
    cue: tuple
    start: Decimal
    features: tuple

    @property
    def decision(self):
        return self.features[0]

    @property
    def line(self):
        return self.cue[-1]


def find(rows, stats):
    opportunities = []
    seen_focal = []
    previous_marks = []
    for i, (first, middle, last) in enumerate(zip(rows, rows[1:], rows[2:])):
        if i:
            prior = rows[i - 1]
            previous_marks.append(prior)
            if prior.role == 1 or prior.focal == 1:
                seen_focal.append(prior)
        if any(mark.role is None or mark.role <= 1 for mark in (first, middle, last)):
            continue
        switch = first.role == last.role != middle.role
        if not switch and not first.role != middle.role == last.role:
            continue
        label = "ABA" if switch else "BAA"
        stats[label, "pattern"] += 1
        if not all(mark.usable for mark in (first, middle, last)):
            stats[label, "cue_invalid"] += 1
            continue
        gaps = middle.start - first.end, last.start - middle.end
        span = last.end - first.start
        if any(not D(".100") <= gap <= 5 for gap in gaps) or span > 15:
            stats[label, "cue_gap_or_span"] += 1
            continue
        if any(mark.usable and mark.start < first.start < mark.end for mark in previous_marks):
            stats[label, "older_overlap"] += 1
            continue
        decision = last.end + D(".100")
        if i + 3 < len(rows) and rows[i + 3].start <= decision:
            stats[label, "start_by_decision"] += 1
            continue
        if (not seen_focal or not seen_focal[-1].usable or
                first.start - seen_focal[-1].end < D(".100") or decision - seen_focal[-1].end > 30):
            stats[label, "focal_history"] += 1
            continue
        focal = seen_focal[-1]
        interval = None
        if len(seen_focal) > 1 and seen_focal[-2].usable:
            elapsed = focal.start - seen_focal[-2].start
            if 0 < elapsed <= 60:
                interval = elapsed
        earlier_a, b = (first, middle) if switch else (middle, first)
        listing = sum(mark.usable and decision - 30 <= mark.start < first.start
                      for mark in previous_marks)
        features = (decision, decision - focal.end, interval, gaps[-1], span,
                    last.end - last.start, decision - earlier_a.end, decision - b.end, listing)
        opportunities.append(Opportunity((first.tag, first.rec, last.role, b.role, interval is None),
                                         switch, (first.line, middle.line, last.line), first.start, features))
        stats[label, "eligible"] += 1
    return opportunities


def intersects(left, right):
    return left.start <= right.decision and right.start <= left.decision


def match(opportunities, tighter=False):
    caps = tuple(cap / 2 if tighter and i in (1, 6, 7) else cap
                 for i, cap in enumerate(CALIPERS))
    blocks = defaultdict(lambda: ([], []))
    for cue in opportunities:
        blocks[cue.key][not cue.switch].append(cue)
    candidates = []
    for switches, repeats in blocks.values():
        for switch, repeat in itertools.product(switches, repeats):
            differences = tuple(abs(a - b) if a is not None else 0
                                for a, b in zip(switch.features, repeat.features))
            if all(diff <= cap for diff, cap in zip(differences, caps)):
                distance = sum(Fraction(diff) / Fraction(cap) for diff, cap in zip(differences, caps))
                candidates.append((distance, switch.line, repeat.line, switch, repeat))
    accepted, used = [], defaultdict(list)
    rejected = Counter()
    for _, _, _, switch, repeat in sorted(candidates):
        key = switch.key[:2]
        if intersects(switch, repeat):
            rejected["within_pair_overlap"] += 1
        elif any(intersects(item, earlier) for item in (switch, repeat) for earlier in used[key]):
            rejected["overlaps_selected"] += 1
        else:
            accepted.append((switch, repeat))
            used[key].extend((switch, repeat))
    support = {"mixed_blocks": sum(bool(a and b) for a, b in blocks.values()),
               "edges": len(candidates), "rejected": dict(rejected)}
    return accepted, support


def outcome(cue, row):
    if row is None:
        return "no_followup", None, None
    wait = row.start - cue.decision
    if wait > 5:
        return "beyond_horizon", row.line, None
    if not row.usable:
        return "invalid_followup", row.line, None
    if row.focal != 1:
        return "other", row.line, None
    return ("early_focal" if wait <= D("1.500") else "later_focal"), row.line, wait


def uncertainty(day_effects):
    values = [day_effects[day] for day in sorted(day_effects)]
    observed = mean(values)
    rng = random.Random(26122302)
    draws = sorted(mean(values[rng.randrange(len(values))] for _ in values) for _ in range(9999))
    swaps = sum(sum(effect * sign for effect, sign in zip(values, signs)) >= sum(values)
                for signs in itertools.product((-1, 1), repeat=len(values)))
    return {"contrast": observed, "interval": [draws[249], draws[9749]],
            "swap_fraction": Fraction(swaps, 2 ** len(values)),
            "date_deleted": {day: mean(effect for other, effect in day_effects.items() if other != day)
                             for day in day_effects} if len(values) > 1 else {}}


def summarize(pairs, results):
    paired_outcomes = [Counter(), Counter()]
    focal_pairs, bounds = defaultdict(list), defaultdict(list)
    details, imbalance = [], defaultdict(list)
    for switch, repeat in pairs:
        day = DATES[switch.key[0]]
        a, b = results[switch.line], results[repeat.line]
        paired_outcomes[0][a[0]] += 1
        paired_outcomes[1][b[0]] += 1
        def limits(category):
            if category in FOCAL_CATEGORIES or category == "other":
                return (int(category == "early_focal"),) * 2
            return 0, 1
        lo_a, hi_a = limits(a[0])
        lo_b, hi_b = limits(b[0])
        bounds[day].append((lo_a - hi_b, hi_a - lo_b))
        if a[0] in FOCAL_CATEGORIES and b[0] in FOCAL_CATEGORIES:
            focal_pairs[day].append((int(a[0] == "early_focal"), int(b[0] == "early_focal"), a[2] - b[2]))
        details.append({"day": day, "switch": switch.cue, "repeat": repeat.cue,
                        "switch_outcome": a[:2], "repeat_outcome": b[:2]})
        for name, left, right in zip(FEATURES, switch.features, repeat.features):
            if left is not None:
                imbalance[name].append(left - right)
    daily = {day: mean(Fraction(a - b) for a, b, _ in cases) for day, cases in focal_pairs.items()}
    pairs_with_focal = [value for group in focal_pairs.values() for value in group]
    return {
        "pairs": len(pairs), "categories": paired_outcomes,
        "focal_pairs": len(pairs_with_focal), "paired_early": [
            sum(a for a, _, _ in pairs_with_focal), sum(b for _, b, _ in pairs_with_focal)],
        "discordant": sum(a != b for a, b, _ in pairs_with_focal),
        "concordant": sum(a == b for a, b, _ in pairs_with_focal),
        "mean_latency_difference": mean(wait for _, _, wait in pairs_with_focal) if pairs_with_focal else None,
        "daily": {day: {"n": len(focal_pairs[day]), "effect": value} for day, value in daily.items()},
        "uncertainty": uncertainty(daily) if daily else None,
        "all_pair_bounds": [mean(mean(Fraction(pair[i]) for pair in group) for group in bounds.values())
                            for i in (0, 1)] if pairs else None,
        "imbalance": {name: mean(values) for name, values in imbalance.items()},
        "details": details,
    }


def verdict(main, sensitivity):
    def adequate(result):
        return result["focal_pairs"] >= 15 and len(result["daily"]) >= 4 and result["discordant"] > 0
    if not adequate(main):
        return "inconclusive_support"
    test, tighter = main["uncertainty"], sensitivity["uncertainty"]
    if adequate(sensitivity) and test["contrast"] * tighter["contrast"] < 0:
        return "inconclusive_clock_check"
    low, high = test["interval"]
    if high < 0:
        return "against_prediction"
    if low > 0 and min(test["date_deleted"].values()) > 0 and test["swap_fraction"] <= Fraction(1, 10):
        return "candidate_on_annotations"
    return "inconclusive_contrast"


def main(path):
    groups, row_counts = read(path)
    stats, opportunities, successors, invariance = Counter(), [], {}, 0
    for rows in groups.values():
        cues = find(rows, stats)
        opportunities.extend(cues)
        for current, following in itertools.zip_longest(rows, rows[1:]):
            successors[current.line] = following
        for cue in cues:
            before = [mark for mark in rows if mark.start <= cue.decision]
            replayed = find(before, Counter())
            if cue not in replayed:
                raise AssertionError(f"Cue depends on future marks: {cue.line}")
            invariance += 1
    primary, support = match(opportunities)
    tighter, sensitivity_support = match(opportunities, tighter=True)
    results = {cue.line: outcome(cue, successors[cue.line]) for cue in opportunities}
    primary_score, tighter_score = summarize(primary, results), summarize(tighter, results)
    full_outcomes = defaultdict(Counter)
    dated_outcomes = defaultdict(Counter)
    risk_details = []
    exact_support = [defaultdict(set) for _ in (1, 2, 4, 5)]
    for cue in opportunities:
        label = "ABA" if cue.switch else "BAA"
        full_outcomes[label][results[cue.line][0]] += 1
        dated_outcomes[DATES[cue.key[0]]][label] += 1
        risk_details.append({"cue": cue.cue, "pattern": label, "day": DATES[cue.key[0]],
                             "successor": results[cue.line][:2]})
        for groups, size in zip(exact_support, (1, 2, 4, 5)):
            groups[cue.key[:size]].add(label)
    return {"rows": row_counts,
            "selection": {label: {state: count for (cue, state), count in stats.items() if cue == label}
                          for label in ("ABA", "BAA")},
            "risk_outcomes": full_outcomes, "risk_dates": dated_outcomes, "risk_details": risk_details,
            "prefix_checks": invariance, "mixed_support": {
                name: sum(len(states) == 2 for states in groups.values())
                for name, groups in zip(("tag", "tag_rec", "roles", "missingness"), exact_support)},
            "match_support": support, "sensitivity_support": sensitivity_support,
            "primary": primary_score, "sensitivity": tighter_score,
            "verdict": verdict(primary_score, tighter_score)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    print(json.dumps(main(parser.parse_args().retag), indent=2, default=float))
