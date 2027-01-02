"""Bound the observed contrast over the unpublished playback order assignments."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
from itertools import product
from math import lcm
from pathlib import Path
import json
import random
import re


@dataclass(frozen=True)
class Trial:
    number: int
    receiver: str
    flagged: bool
    related: int
    unrelated: int
    coa_related: Decimal
    coa_unrelated: Decimal


class TableReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def table_trials(path):
    parser = TableReader()
    parser.feed(path.read_text(encoding="utf-8-sig"))
    (table,) = [
        rows for rows in parser.tables
        if rows and "Target animal ID" in rows[0] and len(rows[0]) == 5
    ]
    trials = []
    for number, cells in enumerate(table[1:], 1):
        name, related, unrelated, coa_related, coa_unrelated = cells
        mark = re.fullmatch(r"(FB\d+)\s*(a?)", name)
        if not mark:
            raise ValueError(f"Unrecognized receiver field in row {number}")
        receiver, flag = mark.groups()
        trial = Trial(number, receiver, bool(flag), int(related), int(unrelated),
                      Decimal(coa_related), Decimal(coa_unrelated))
        if min(trial.related, trial.unrelated, trial.coa_related, trial.coa_unrelated) < 0:
            raise ValueError(f"Negative table value in row {number}")
        trials.append(trial)
    if len(trials) != 40 or sum(trial.flagged for trial in trials) != 14:
        raise ValueError("Expected 40 trial rows, of which 14 are flagged")
    return trials


def normalize(trials):
    return "".join(
        f"{t.number},{t.receiver},{int(t.flagged)},{t.related},{t.unrelated},"
        f"{t.coa_related.normalize():f},{t.coa_unrelated.normalize():f}\n"
        for t in sorted(trials, key=lambda t: t.number)
    )


def twice_ranks(trials):
    """Return doubled midranks for nonzero unsigned outcome differences."""
    ordered = sorted(
        (abs(t.related - t.unrelated), t.number)
        for t in trials if t.related != t.unrelated
    )
    ranks = {}
    begin = 0
    while begin < len(ordered):
        end = begin + 1
        while end < len(ordered) and ordered[begin][0] == ordered[end][0]:
            end += 1
        for _, number in ordered[begin:end]:
            ranks[number] = begin + 1 + end
        begin = end
    return ranks


def allowed_first_sums(n, total, first_tenths, second_tenths):
    return [
        first for first in range(total + 1)
        if abs(20 * first - 2 * n * first_tenths) <= n
        and abs(20 * (total - first) - 2 * n * second_tenths) <= n
    ]


def pack(values):
    # 16-bit spacing keeps all possible signed summary differences distinct.
    return sum(value << (16 * index) for index, value in enumerate(values))


def order_constraints(trials, include_w, omit_clean_mean):
    clean = [t for t in trials if not t.flagged]
    total = sum(t.related + t.unrelated for t in trials)
    clean_total = sum(t.related + t.unrelated for t in clean)
    targets = [
        [20],
        allowed_first_sums(40, total, 125, 103),

    ]
    baseline = [
        0, sum(t.unrelated for t in trials)
    ]
    if not omit_clean_mean:
        targets.append(allowed_first_sums(26, clean_total, 144, 123))
        baseline.append(sum(t.unrelated for t in clean))
    all_ranks = twice_ranks(trials)
    clean_ranks = twice_ranks(clean)
    if include_w:
        for ranks, twice_w in ((all_ranks, 387), (clean_ranks, 189)):
            targets.append(sorted({twice_w, sum(ranks.values()) - twice_w}))
            baseline.append(sum(ranks.get(t.number, 0) for t in trials
                                if t.unrelated > t.related))
    deltas = []
    for t in trials:
        difference = t.related - t.unrelated
        values = [1, difference]
        if not omit_clean_mean:
            values.append(difference if not t.flagged else 0)
        if include_w:
            sign = (difference > 0) - (difference < 0)
            values += [sign * ranks.get(t.number, 0)
                       for ranks in (all_ranks, clean_ranks)]
        deltas.append(pack(values))
    return deltas, [pack(goal) - pack(baseline) for goal in product(*targets)]


def score_weights(trials, excluded=set(), only_unflagged=False):
    included = {
        t.number for t in trials if t.receiver not in excluded
        and (not only_unflagged or not t.flagged) and t.coa_related != t.coa_unrelated
    }
    repetitions = Counter(t.receiver for t in trials if t.number in included)
    scale = lcm(*repetitions.values())
    weights = {}
    for t in trials:
        if t.number in included:
            direction = 1 if t.coa_related > t.coa_unrelated else -1
            weight = scale // repetitions[t.receiver]
            weights[t.number] = (direction, weight, direction * (t.related - t.unrelated))
    return weights, repetitions, scale


@dataclass(slots=True)
class Bucket:
    count: int
    low: int
    high: int
    low_mask: int
    high_mask: int
    least_rows: int
    most_rows: int

    def update(self, count, low, high, low_mask, high_mask, least_rows, most_rows):
        self.count += count
        if low < self.low:
            self.low, self.low_mask = low, low_mask
        if high > self.high:
            self.high, self.high_mask = high, high_mask
        self.least_rows = min(self.least_rows, least_rows)
        self.most_rows = max(self.most_rows, most_rows)


def grouped_half(trials, key_deltas, weights):
    baseline_weight = baseline_turns = baseline_rows = 0
    changes = []
    for trial, delta in zip(trials, key_deltas, strict=True):
        direction, weight, turns = weights.get(trial.number, (0, 0, 0))
        changes.append((delta, direction * weight, direction * weight * turns,
                        direction, 1 << (trial.number - 1)))
        if direction < 0:
            baseline_weight += weight
            baseline_turns += weight * turns
            baseline_rows += 1
    groups = defaultdict(dict)

    def collect(index, key, weight, turns, rows, mask):
        if index == len(changes):
            bucket = groups[key].get(weight)
            if bucket is None:
                groups[key][weight] = Bucket(1, turns, turns, mask, mask, rows, rows)
            else:
                bucket.update(1, turns, turns, mask, mask, rows, rows)
            return
        dk, dw, dt, dr, bit = changes[index]
        collect(index + 1, key, weight, turns, rows, mask)
        collect(index + 1, key + dk, weight + dw, turns + dt, rows + dr, mask | bit)

    collect(0, 0, baseline_weight, baseline_turns, baseline_rows, 0)
    return groups


def paired_buckets(trials, key_deltas, targets, weights, split):
    if not targets:
        return {}
    left = grouped_half(trials[:split], key_deltas[:split], weights)
    right = grouped_half(trials[split:], key_deltas[split:], weights)
    merged = {}
    if len(left) > len(right):
        left, right = right, left
    for left_key, left_buckets in left.items():
        for target in targets:
            right_buckets = right.get(target - left_key)
            if right_buckets is None:
                continue
            for left_weight, a in left_buckets.items():
                for right_weight, b in right_buckets.items():
                    weight = left_weight + right_weight
                    values = (
                        a.count * b.count, a.low + b.low, a.high + b.high,
                        a.low_mask | b.low_mask, a.high_mask | b.high_mask,
                        a.least_rows + b.least_rows, a.most_rows + b.most_rows,
                    )
                    if weight in merged:
                        merged[weight].update(*values)
                    else:
                        merged[weight] = Bucket(*values)
    return merged


def position_metrics(first_weight, first_turns, total_weight, total_turns):
    m1 = Fraction(first_turns, first_weight)
    m2 = Fraction(total_turns - first_turns, total_weight - first_weight)
    return m1, m2, (m1 + m2) / 2, (m1 - m2) / 2


def ordered_totals(trials, mask):
    first_counts = []
    second_counts = []
    for t in trials:
        if mask & (1 << (t.number - 1)):
            first_counts.append(t.related)
            second_counts.append(t.unrelated)
        else:
            first_counts.append(t.unrelated)
            second_counts.append(t.related)
    return sum(first_counts), sum(second_counts)


def verify_witness(trials, mask, weights, include_w, omit_clean_mean, expected, metric):
    """Directly recount a witness without consuming grouped summary keys."""
    if mask.bit_count() != 20:
        raise ValueError("Witness has incorrect related-first count")
    for subset, first_mean, second_mean, twice_w in (
        (trials, 125, 103, 387),
        ([t for t in trials if not t.flagged], 144, 123, 189),
    ):
        first, second = ordered_totals(subset, mask)
        check_means = len(subset) == 40 or not omit_clean_mean
        allowed = allowed_first_sums(len(subset), first + second, first_mean, second_mean)
        if check_means and first not in allowed:
            raise ValueError("Witness has incorrect order means")
        if include_w:
            differences = []
            for t in subset:
                difference = t.related - t.unrelated
                if difference:
                    differences.append(difference if mask & (1 << (t.number - 1))
                                       else -difference)
            positive = sum(2 * sum(abs(other) < abs(d) for other in differences)
                           + sum(abs(other) == abs(d) for other in differences) + 1
                           for d in differences if d > 0)
            if twice_w not in {positive, len(differences) * (len(differences) + 1) - positive}:
                raise ValueError("Witness has incorrect rank sum")
    first = [weights[t.number][1:] for t in trials if t.number in weights
             and bool(mask & (1 << (t.number - 1))) == (weights[t.number][0] > 0)]
    n1 = sum(w for w, d in first)
    y1 = sum(w * d for w, d in first)
    n = sum(w for _, w, _ in weights.values())
    y = sum(w * d for _, w, d in weights.values())
    if position_metrics(n1, y1, n, y)[metric] != expected:
        raise ValueError("Witness has incorrect contrast")


def summarize(trials, buckets, weights, repetitions, scale, include_w, omit_clean_mean):
    total_weight = sum(w for _, w, _ in weights.values())
    total_turns = sum(w * d for _, w, d in weights.values())
    ranges = [[] for _ in range(4)]
    undefined = 0
    for weight, bucket in buckets.items():
        if weight in (0, total_weight):
            undefined += bucket.count
            continue
        for turns, mask in ((bucket.low, bucket.low_mask), (bucket.high, bucket.high_mask)):
            for values, value in zip(ranges, position_metrics(weight, turns, total_weight, total_turns)):
                values.append((value, mask))
    metrics = {}
    for index, (name, values) in enumerate(zip(("higher_first", "higher_second", "association", "order"), ranges)):
        if values:
            low, high = min(values), max(values)
            for value, mask in (low, high):
                verify_witness(trials, mask, weights, include_w, omit_clean_mean, value, index)
            metrics[name] = [
                {"value": str(value), "related_first": [i for i in range(1, 41) if mask & (1 << (i - 1))]}
                for value, mask in (low, high)
            ]
    return {
        "assignments": sum(b.count for b in buckets.values()),
        "undefined": undefined,
        "trials": len(weights),
        "receivers": len(repetitions),
        "higher_first_rows": [min(b.least_rows for b in buckets.values()),
                              max(b.most_rows for b in buckets.values())] if buckets else [],
        "weight_unit": f"1/{scale}",
        "unadjusted": str(Fraction(total_turns, total_weight)),
        "ranges": metrics,
    }


def synthetic_checks():
    for effect in (0, 2):
        # Two equal-weight trials in each position with a 3-turn first advantage.
        values = position_metrics(2, 2 * (effect + 3), 4, 4 * effect)
        if values != (effect + 3, effect - 3, effect, 3):
            raise ValueError("Synthetic position/association contrast failed")


def dominance(trials, weights):
    magnitude = Counter()
    for t in trials:
        if t.number in weights:
            magnitude[t.receiver] += abs(t.related - t.unrelated)
    return min(magnitude, key=lambda receiver: (-magnitude[receiver], receiver))


def run(trials, alternative, omit_clean_mean):
    synthetic_checks()
    if alternative:
        random.Random(5382).shuffle(trials)
    full_weights, full_receivers, scale = score_weights(trials)
    dominant = dominance(trials, full_weights)
    candidates = (
        ("all", (full_weights, full_receivers, scale)),
        ("unflagged", score_weights(trials, only_unflagged=True)),
        ("without_dominant", score_weights(trials, excluded={dominant})),
    )
    results = {"dominant_receiver": dominant}
    for name, include_w in (("rounded_means", False), ("also_signed_ranks", True)):
        deltas, targets = order_constraints(trials, include_w, omit_clean_mean)
        mode = {}
        for label, (weights, receivers, scale) in candidates:
            buckets = paired_buckets(trials, deltas, targets, weights, 19 if alternative else 20)
            mode[label] = summarize(trials, buckets, weights, receivers, scale, include_w, omit_clean_mean)
        results[name] = mode
    return results


def write_cases(path, trials):
    fields = ["row", "receiver", "flagged", "higher_relation", "d",
              "primary_weight", "unflagged_weight", "influence_weight"]
    primary, _, primary_scale = score_weights(trials)
    unflagged, _, clean_scale = score_weights(trials, only_unflagged=True)
    dominated, _, dominated_scale = score_weights(trials, excluded={dominance(trials, primary)})
    lines = [",".join(fields)]
    for t in sorted(trials, key=lambda t: t.number):
        direction, weight, turns = primary.get(t.number, (0, 0, None))
        relation = {1: "related", -1: "unrelated", 0: "tie"}[direction]
        weights = [Fraction(weight, primary_scale),
                   Fraction(unflagged.get(t.number, (0, 0, 0))[1], clean_scale),
                   Fraction(dominated.get(t.number, (0, 0, 0))[1], dominated_scale)]
        values = [t.number, t.receiver, int(t.flagged), relation, "" if turns is None else turns, *weights]
        lines.append(",".join(map(str, values)))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def compact(results):
    for mode in ("rounded_means", "also_signed_ranks"):
        for subset, summary in results[mode].items():
            print(f"{mode} {subset}: trials={summary['trials']} receivers={summary['receivers']} "
                  f"assignments={summary['assignments']} undefined={summary['undefined']} "
                  f"unadjusted={float(Fraction(summary['unadjusted'])):+.4f}")
            if summary["ranges"]:
                print(" ".join(f"{name}=[{float(Fraction(bounds[0]['value'])):+.4f},"
                               f"{float(Fraction(bounds[1]['value'])):+.4f}]"
                               for name, bounds in summary["ranges"].items()))
                print(f"higher-CoA-first row count={summary['higher_first_rows']}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path)
    parser.add_argument("--alternative", action="store_true")
    parser.add_argument("--omit-clean-mean", action="store_true",
                        help="exploratory: omit only the inconsistent clean order means")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--normalized", type=Path)
    args = parser.parse_args()
    trials = table_trials(args.article)
    normalized = normalize(trials)
    print(f"normalized Table 1 SHA-256: {sha256(normalized.encode('utf-8')).hexdigest()}", flush=True)
    if args.normalized:
        args.normalized.write_bytes(normalized.encode("utf-8"))
    if args.omit_clean_mean:
        print("Exploratory: omitted the unflagged-order mean constraint", flush=True)
    results = run(trials, args.alternative, args.omit_clean_mean)
    compact(results)
    if args.json:
        args.json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    if args.cases:
        write_cases(args.cases, trials)


if __name__ == "__main__":
    main()
