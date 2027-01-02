"""Cross-check reachability with a minimum-cost breakpoint sweep and small exhaustive cases."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import random
import sys

# Isolated Python omits the script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def acceptance(time, anchor, gap, error, low, high):
    edges = {low, high + 1}
    begin = bisect_left(anchor, time - high - gap)
    stop = bisect_left(anchor, time - low + gap + 1)
    for a in anchor[begin:stop]:
        for boundary in (time - a - gap + 1, time - a - error, time - a + error + 1, time - a + gap):
            if low < boundary <= high:
                edges.add(boundary)
    return {
        (left, right): can_keep(time - left, anchor, gap, error)
        for left, right in zip(sorted(edges), sorted(edges)[1:])
    }


def can_keep(x, anchor, gap, error):
    i = bisect_left(anchor, x)
    nearest = anchor[max(0, i - 1) : i + 1]
    distance = min((abs(x - a) for a in nearest), default=gap)
    return distance <= error or distance >= gap


def breakpoint_minimum(anchor, marks, budget, gap, drift, *, low=score.LOW, high=score.HIGH, error=score.ERROR):
    """Sweep half-open cells, retaining only the least omission cost per lag."""
    profile = [(low, high + 1, 0)]
    previous = None
    for time in marks:
        wiggle = 0 if previous is None else -(-(time - previous) * drift // 1000)
        previous = time
        edits = defaultdict(list)
        for start, stop, cost in profile:
            edits[max(low, start - wiggle)].append((cost, 1))
            edits[min(high + 1, stop + wiggle)].append((cost, -1))
        keep = False
        boundaries = acceptance(time, anchor, gap, error, low, high)
        for (start, stop), permitted in boundaries.items():
            if start not in edits:
                edits[start] = []
            if stop not in edits:
                edits[stop] = []
        keep_at = {start: allowed for (start, _), allowed in boundaries.items()}
        profile = []
        live = Counter()
        keys = sorted(edits)
        for start, stop in zip(keys, keys[1:]):
            for cost, change in edits[start]:
                live[cost] += change
                if not live[cost]:
                    del live[cost]
            keep = keep_at.get(start, keep)
            if not live:
                continue
            price = min(live) + (not keep)
            if price > budget:
                continue
            if profile and profile[-1][1:] == (start, price):
                profile[-1] = (profile[-1][0], stop, price)
            else:
                profile.append((start, stop, price))
        if not profile:
            return "over"
    return min(cost for _, _, cost in profile)


def direct_minimum(anchor, marks, budget, gap, drift, low, high, error):
    accepted = budget + 1
    for lags in product(range(low, high + 1), repeat=len(marks)):
        if any(
            abs(b - a) > (drift * (y - x) + 999) // 1000
            for a, b, x, y in zip(lags, lags[1:], marks, marks[1:])
        ):
            continue
        discarded = sum(
            not (
                any(abs(time - lag - a) <= error for a in anchor)
                or all(abs(time - lag - a) >= gap for a in anchor)
            )
            for time, lag in zip(marks, lags)
        )
        accepted = min(accepted, discarded)
    return accepted if accepted <= budget else "over"


def small_checks():
    rng = random.Random(38005344)
    for index in range(240):
        anchor = tuple(sorted(rng.sample(range(35), rng.randrange(1, 6))))
        marks = tuple(sorted(rng.sample(range(5, 40), rng.randrange(1, 6))))
        budget, gap, drift = rng.randrange(4), rng.randrange(3, 9), rng.choice((0, 12, 24, 250))
        low, high, error = 1, 5, 1
        expected = direct_minimum(anchor, marks, budget, gap, drift, low, high, error)
        options = dict(low=low, high=high, error=error)
        actual = score.minimum(anchor, marks, budget, gap, drift, **options)[0]
        independent = breakpoint_minimum(anchor, marks, budget, gap, drift, **options)
        if actual != expected or independent != expected:
            raise AssertionError((index, anchor, marks, budget, gap, drift, expected, actual, independent))
    anchor = tuple(range(250_000, 60_000_000, 1_500_000))
    alias = tuple(mark + 120_000 for mark in anchor)
    case = score.Pair("1706_20170918_000000_000", 1, 2, anchor, alias)
    label = score.evaluate(case, "test", score.PANELS[0], score.minimum)["state"]
    if label != "compatible":
        raise AssertionError(f"Two separate modeled emitters with regular phase alias: {label}")
    contradictory = score.core(tuple(mark + 75_000 for mark in anchor))
    for model in (score.minimum, breakpoint_minimum):
        observed = model(anchor, contradictory, len(contradictory) // 10, 150_000, 0, low=12_000, high=14_000)
        if isinstance(observed, tuple):
            observed = observed[0]
        if observed != "over":
            raise AssertionError(f"Narrow-lag contradiction: {observed}")
    print("Small exhaustive checks: 240; phase alias compatible; narrow-lag contradiction incompatible")


def main():
    small_checks()
    independent = 0
    capped = 0
    cases = score.parent_pairs()
    plants, _ = score.controls(cases)
    batches = [(cases, panel) for panel in score.PANELS]
    batches.extend((batch, score.PANELS[0]) for batch in plants.values())
    for batch, panel in batches:
        for pair in batch:
            if score.exclusions(pair, *panel[1:]):
                continue
            for anchor, other in ((pair.a, pair.b), (pair.b, pair.a)):
                marks = score.core(other)
                budget = len(marks) // 10
                actual = score.minimum(anchor, marks, budget, *panel[1:])[0]
                if actual == "cap":
                    capped += 1
                    continue
                alternate = breakpoint_minimum(anchor, marks, budget, *panel[1:])
                if alternate != actual:
                    raise AssertionError((pair.minute, pair.i, pair.j, panel, actual, alternate))
                independent += 1
    print(f"CHECK PASS: {independent} independently matched orientations; {capped} scorer caps")


if __name__ == "__main__":
    main()
