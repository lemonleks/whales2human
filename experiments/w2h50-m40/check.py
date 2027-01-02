"""Read-only, independent ordered enumeration and exhaustive toy check."""
import csv
import runpy
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
model = runpy.run_path(str(HERE / "run.py"))


def require(ok, where):
    if not ok:
        raise AssertionError(where)


@lru_cache(None)
def ordered(n, p):
    # Count sequences by reported positives, merging true and marked cases.
    weights = [1]
    for used in range(min(10, n)):
        new = [0] * (len(weights) + 1)
        for hits, count in enumerate(weights):
            if count:
                new[hits + 1] += count * (p - hits)
                new[hits] += count * (n - p - used + hits)
        weights = new
    return weights


def small():
    chance = model["chance"]
    draws = list(combinations(range(8), 4))
    tests = 0
    for marks in range(5):
        for fixed in combinations(range(3, 8), marks):
            labels = set(range(3)).union(fixed)
            counts = [len(labels.intersection(draw)) for draw in draws]
            for limit in range(2, 6):
                hits = sum(y >= limit for y in counts)
                require(chance(8, 3, marks, 4, limit) == Fraction(hits, len(draws)),
                        (fixed, limit))
                tests += 1
    require(chance(8, 0, 1, 4, 2) == 0, "negative control")
    require(chance(8, 0, 2, 4, 2) > 0, "control sensitivity")
    require(chance(0, 0, 0, 0, 1) == 0, "empty")
    require(chance(4, 4, 0, 4, 4) == 1, "all positive")
    print("Toy comparisons", tests, "subsets each", len(draws))


def independent():
    # Reconstruct the domain from hidden positives and negatives in S2.
    domain = {(t, t - h, 40 - t - negatives)
              for t in range(27)
              for h in range(t + 1)
              for negatives in range(40 - t + 1)}
    require(len(domain) == sum((t + 1) * (41 - t) for t in range(27)),
            "coverage count")
    require(model["cutoff"](26, 10, 10) == 2, "zero reference")
    require(model["cutoff"](26, 0, 0) > 0, "empty draw fails")
    require(model["cutoff"](0, 10, 10) > 10, "full reference")
    rows = iter(model["pools"]())
    mass = [1]
    for _ in range(40):
        mass = [x + y for x, y in zip([0] + mass, mass + [0])]
    bets = []
    contributions = [Fraction(0)] * 5
    tested = 0
    for t in range(27):
        top = [Fraction(0)] * 5
        for a in range(t + 1):
            for b in range(41 - t):
                n, h = 40 - a - b, t - a
                ref = ordered(n, min(n, 26 - a))
                passing = [y for y in range(len(ref))
                           if y > 1 and Fraction(sum(ref[y-1:]), sum(ref)) <= Fraction(1, 40)]
                u, v, w, limit, rates = next(rows)
                domain.remove((u, v, w))
                require(passing == list(range(limit, len(ref))), ("cutoff", t, a, b))
                require((u, v, w, limit) == (t, a, b, min(passing, default=len(ref))),
                        (t, a, b))
                require(rates == sorted(rates) and len(rates) == 1 + min(4, n-h),
                        ("monotonicity", t, a, b))
                for k in range(5):
                    m = min(k, n - h)
                    seq = ordered(n, h + m)
                    q = Fraction(sum(seq[y] for y in passing), sum(seq))
                    require(q == rates[m], (t, a, b, k))
                    top[k] = max(top[k], q)
                tested += 1
        bets.append(top)
        for k, q in enumerate(top):
            # Sum disjoint first-success events with common denominator.
            x, z = q.numerator, q.denominator
            win = sum((z-x)**i * x * z**(39-i) for i in range(40))
            contributions[k] += Fraction(mass[t] * win, sum(mass) * z**40)
    require(not domain and next(rows, None) is None, "coverage mismatch")
    require(sum(mass) == 2**40, "sign mass")
    print("Pools", tested, "sign patterns", sum(mass))
    return bets, Fraction(sum(mass[27:]), sum(mass)), contributions


def percent(value):
    with localcontext() as ctx:
        ctx.prec = 60
        return format(Decimal(value.numerator) * 100 / value.denominator, ".8f")


def main():
    model["verify"]()
    small()
    result = independent()
    require(result == model["calculate"](), "full aggregation")
    _, immediate, parts = result
    risks = [immediate + x for x in parts]
    require(list(map(percent, risks[:2])) == ["2.51373547", "3.36521695"], "anchors")
    require(risks == sorted(risks) and 0 <= risks[0] <= risks[-1] <= 1, "risk order")
    flags = [int(20 * x > 1) for x in risks]
    expected = [["k", "immediate_pct", "below27_contribution_pct",
                 "overall_pct", "above_5pct"]]
    for k, x in enumerate(risks):
        expected.append([str(k), percent(immediate), percent(parts[k]), percent(x), str(flags[k])])
    if model["OUTPUT"].exists():
        with model["OUTPUT"].open(encoding="ascii", newline="") as src:
            require(list(csv.reader(src)) == expected, "CSV")
    print("Overall percentages", *map(percent, risks))
    print("First above 5%", next((k for k in range(5) if flags[k]), None))
    print("W2H_OK_M40")


if __name__ == "__main__":
    main()
