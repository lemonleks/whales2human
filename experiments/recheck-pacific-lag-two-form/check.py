"""Rebuild triples from clock buckets and independently fit and score the return."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import math
from pathlib import Path
import runpy

# Share only the source linkage and row validity when assembling independent cases.
score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def direct_triples(days):
    selected = []
    for day, buckets in days.items():
        marks = [(time, mark) for time, bucket in buckets for mark in bucket if mark]
        conflicts = defaultdict(set)
        for i, (u, x) in enumerate(marks):
            for j in range(i + 1, len(marks)):
                v, y = marks[j]
                if v > u + 2:
                    break
                if len(x.gaps) != len(y.gaps):
                    continue
                if max(abs(a - b) for a, b in zip(x.gaps, y.gaps)) <= Decimal(".001"):
                    conflicts[x.row].add(v)
                    conflicts[y.row].add(u)
        today = []
        for i in range(len(buckets) - 2):
            stamps, groups = zip(*buckets[i:i + 3])
            before, after = stamps[1] - stamps[0], stamps[2] - stamps[1]
            if min(before, after) < 2 or max(before, after) > 10:
                continue
            if not all(len(group) == 1 and group[0] for group in groups):
                continue
            a, b, c = (group[0] for group in groups)
            if conflicts[a.row] or conflicts[b.row] or conflicts[c.row]:
                continue
            if sum(a.gaps) >= before - 1 or sum(b.gaps) >= after - 1 or a.label == b.label:
                continue
            history = Counter(group[0].label for stamp, group in buckets[:i + 1]
                              if stamps[1] - 60 <= stamp < stamps[1] and len(group) == 1
                              and group[0] and not any(other <= stamps[1]
                                                       for other in conflicts[group[0].row]))
            if history.total() >= 4 and len(set(history) - {b.label}) >= 2:
                today.append((day, (a.row, b.row, c.row), (a.label, b.label, c.label), history))
        if len(today) >= 5:
            selected.extend(today)
    return selected


def adjusted(p, factor):
    return p if factor == 1 else factor * p / (1 + (factor - 1) * p)


def choose(grid, probabilities, flags, weights):
    losses = []
    for coefficient in grid:
        factor = math.exp(coefficient)
        terms = []
        for p, occurred, weight in zip(probabilities, flags, weights):
            changed = adjusted(p, factor)
            terms.append(weight * (-math.log(changed) if occurred else -math.log1p(-changed)))
        losses.append((sum(terms) / sum(weights), coefficient))
    minimum = min(loss for loss, _ in losses)
    return next(coeff for loss, coeff in losses if loss <= minimum + 1e-12)


def independently_predict(train, target, size):
    day_counts = Counter(row[0] for row in train)
    weights = [len(train) / len(day_counts) / day_counts[day] for day, *_ in train]
    outcomes = Counter()
    for (_, _, (_, _, c), _), weight in zip(train, weights):
        outcomes[c] += weight
    prior = [(1 + outcomes[k]) / (size + sum(weights)) for k in range(size)]

    def distribution(row):
        history = row[3]
        return [(history[k] + 4 * prior[k]) / (history.total() + 4) for k in range(size)]

    qs = [distribution(row) for row in train]
    middle = [classes[1] for _, _, classes, _ in train]
    actual = [classes[2] for _, _, classes, _ in train]
    r = choose([i / 10 for i in range(-10, 51)],
               [q[b] for q, b in zip(qs, middle)],
               [b == c for b, c in zip(middle, actual)], weights)
    boost = math.exp(r)

    def repeat_probs(q, b):
        denom = 1 + (boost - 1) * q[b]
        return [boost * p / denom if k == b else p / denom for k, p in enumerate(q)]

    observed = Counter()
    expected = Counter()
    for b, c, q, weight in zip(middle, actual, qs, weights):
        observed[b, c] += weight
        for k, p in enumerate(repeat_probs(q, b)):
            expected[b, k] += weight * p

    def probs(row):
        b = row[2][1]
        values = []
        for k, p in enumerate(repeat_probs(distribution(row), b)):
            scale = (observed[b, k] + 5) / (expected[b, k] + 5)
            values.append(p if k == b else p * min(max(scale, .25), 4))
        return [value / sum(values) for value in values]

    lag = choose([i / 10 for i in range(21)],
                 [probs(row)[row[2][0]] for row in train],
                 [classes[0] == classes[2] for _, _, classes, _ in train], weights)
    for row in target:
        a, _, c = row[2]
        base = probs(row)
        yield row[1], base[a], base[c], adjusted(base[a], math.exp(lag)), lag


def synthetic():
    # Four eligible past marks at seconds 10, 15, 20, 25, with B=2 at 30.
    # Swapping the types at 10 and 25 leaves the available history histogram.
    one = [1, 0, 1, 0]
    two = [0, 0, 1, 1]
    assert Counter(one) == Counter(two)
    p = [0.3, 0.2, 0.5]
    target = 0
    forward = score["multiply"](p, one[-1], math.exp(.3))
    swapped = score["multiply"](p, two[-1], math.exp(.3))
    assert forward[target] > p[target] > swapped[target]
    assert score["multiply"](p, one[-1], 1) == score["multiply"](p, two[-1], 1) == p
    print("synthetic: same histogram, positional update differs; zero update agrees")


def check(path):
    days, blocks, labels, _ = score["load"](path)
    direct = direct_triples(days)
    eligible, _ = score["extract"](days)
    reference, _ = score["predictions"](eligible, blocks, len(labels))
    known = {tuple(row["rows"]): row for row in reference}
    assert len(known) == len(reference) == len(direct)
    assert set(known) == {rows for _, rows, _, _ in direct}
    for day, rows, classes, hist in direct:
        row = known[rows]
        assert row["date"] == day and row["classes"] == classes and dict(row["history"]) == dict(hist)

    day_values = defaultdict(list)
    checked = 0
    for block in sorted({blocks[int(day[:4])] for day, *_ in direct}):
        train = [row for row in direct if blocks[int(row[0][:4])] != block]
        target = [row for row in direct if blocks[int(row[0][:4])] == block]
        for row_ids, p_a, p_c, f_a, _ in independently_predict(train, target, len(labels)):
            row = known[row_ids]
            for alternate, key in ((p_a, "p_a"), (p_c, "p_c"), (f_a, "f_a")):
                assert math.isclose(alternate, row[key], rel_tol=0., abs_tol=1e-12)
            gain = (math.log(f_a / p_a) if row["returned"]
                    else math.log((1 - f_a) / (1 - p_a)))
            assert math.isclose(gain, row["gain"], rel_tol=0., abs_tol=1e-12)
            day_values[row["date"]].append(gain)
            checked += 1
    gain = sum(sum(values) / len(values) for values in day_values.values()) / len(day_values)
    returns = sum(row["returned"] for row in reference)
    print(f"independent: {checked} triples, {returns} returns, {len(day_values)} dates, "
          f"binary gain={gain:+.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    synthetic()
    check(args.input)
