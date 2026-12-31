"""Exact study probabilities for all eight-period designs. Python 3.12."""
from math import comb

N, BLOCKS = 80, 8
DEN = 5**BLOCKS * 16**N
# Shares in quarters, following first and then common.
CASES = {"steady": (0, 0), "common-half": (0, 2), "common-all": (0, 4),
         "follow-half": (2, 0), "mixed": (2, 1), "follow-quarter": (1, 0)}
RULES = ("pooled", "first", "majority", "diagnostic")
EXAMPLES = [(10,)*8, (1,)*5+(11, 12, 52), (1,)*5+(11, 11, 53), (1,)*7+(73,)]


def marks(case, uniform, outage):
    """Integer weights out of 16 for a win, loss, or zero product."""
    f, c = CASES[case]
    steady = 4 - f - c
    shifted = f + c * outage
    win = 3 * shifted + steady * (2 if uniform else 1)
    tie = 0 if uniform else 2 * steady
    return win, 16 - win - tie, tie


def signs(n, weights):
    a, b, c = weights
    for w in range(n + 1):
        for loss in range(n - w + 1):
            t = n - w - loss
            count = comb(n, w) * comb(n - w, loss)
            yield w, loss, count * a**w * b**loss * c**t


def cutoff(n):
    return next((w for w in range(n + 1)
                 if 20 * sum(comb(n, i) for i in range(w, n + 1)) <= 2**n), n + 1)


LIMIT = [cutoff(n) for n in range(N + 1)]


def pooled(available, missed):
    """Numerators for k exchanges in outages, k=0..80, over 16**80.

    Put those k first by exchangeability. Work backwards from the test,
    integrating one available exchange at a time. At each step average
    over the first k exchanges with the marker down.
    """
    a, b, c = available
    tail = {(w, l): int(w >= LIMIT[w + l])
            for w in range(N + 1) for l in range(N - w + 1)}
    result = [0] * (N + 1)
    for k in range(N, -1, -1):
        result[k] = sum(m * tail[w, l] for w, l, m in signs(k, missed))
        tail = {(w, l): a * tail[w + 1, l] + b * tail[w, l + 1] + c * tail[w, l]
                for w in range(k) for l in range(k - w)}
    return result


def period(n, available, missed):
    """One outage draw shared by n exchanges. Denominator 5 * 16**n."""
    strict = nonzero = 0
    for weight, votes in ((4, available), (1, missed)):
        for w, loss, mass in signs(n, votes):
            if 2*w > n:
                strict += weight * mass
            if w > loss:
                nonzero += weight * mass
    return strict, nonzero


def precompute(case, uniform):
    up, down = (marks(case, uniform, outage) for outage in (False, True))
    first = tuple(4*a + b for a, b in zip(up, down))
    short = sum(m for w, l, m in signs(8, first) if w >= LIMIT[w+l])
    periods = [period(n, up, down) for n in range(74)]
    assert up[2] == down[2]
    empty = [(up[2]/16)**n for n in (80, 8)] + [0, 0]
    return pooled(up, down), short * 16**72, periods, empty


def designs(left=N, count=BLOCKS, low=1):
    if count == 1:
        yield (left,)
        return
    for n in range(low, left // count + 1):
        for rest in designs(left-n, count-1, n):
            yield (n,) + rest


def outages(sizes):
    # Coefficient k in the product of (4 + z**n) counts weighted paths.
    ways = [1]
    for n in sizes:
        ways = [4*x + y for x, y in zip(ways + [0]*n, [0]*n + ways)]
    assert sum(ways) == 5**8
    return [(k, v) for k, v in enumerate(ways) if v]


def score(sizes, paths, cache):
    by_k, first, period_votes, _ = cache
    total = sum(v * by_k[k] for k, v in paths)
    result = [total, first]
    for column in (0, 1):
        # Seven or eight positives, so only zero and one negatives matter.
        none, one = 1, 0
        for n in sizes:
            yes = period_votes[n][column]
            no = 5 * 16**n - yes
            none, one = none * yes, one * yes + none * no
        result.append(none + one)
    return result


def label(sizes):
    return ",".join(map(str, sizes))


def rate(numerator):
    return f"{numerator/DEN:.10g}"


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    assert LIMIT[8] == 7 and LIMIT[80] == 48
    cells = [(name, law) for name in CASES for law in ("three", "uniform")]
    cache = [precompute(name, law == "uniform") for name, law in cells]
    nulls = [j for j, (name, _) in enumerate(cells) if CASES[name][0] == 0]
    targets = [j for j, (name, _) in enumerate(cells) if CASES[name][0] == 2]
    all_common = cells.index(("common-all", "three"))
    steady = cells.index(("steady", "uniform"))
    follower = cells.index(("follow-half", "three"))
    extrema = {}
    counts = [[0, 0, 0] for _ in RULES]
    examples = {}
    bad = seen = 0
    for sizes in designs():
        seen += 1
        paths = outages(sizes)
        values = [score(sizes, paths, row) for row in cache]
        if sizes in EXAMPLES:
            examples[sizes] = values
        bad += 20 * values[all_common][0] > DEN
        # Post-score check. Ignoring the difference between ties and losses
        # makes one shifted case and one steady case identical in this column.
        assert values[steady][2] == values[follower][2]
        for r, column in enumerate(zip(*values)):
            worst = max(column[j] for j in nulls)
            weakest = min(column[j] for j in targets)
            safe, sensitive = 20 * worst <= DEN, 5 * weakest >= 4 * DEN
            for i, ok in enumerate((safe, sensitive, safe and sensitive)):
                counts[r][i] += ok
            for j, x in enumerate(column + (worst, weakest)):
                key = (r, j)
                if key not in extrema:
                    extrema[key] = [x, sizes, x, sizes]
                pair = extrema[key]
                if x < pair[0]:
                    pair[:2] = x, sizes
                if x > pair[2]:
                    pair[2:] = x, sizes
    assert seen == 225132 and bad == 1286
    print("profiles", seen, "pooled common-all above 5%", bad)
    print("rule null_pass target_pass joint_pass worst_null sizes best_min_power sizes")
    for r, rule in enumerate(RULES):
        _, _, high, h = extrema[r, len(cells)]
        _, _, best, b = extrema[r, len(cells)+1]
        print(rule, *counts[r], rate(high), label(h), rate(best), label(b))
    print("All entries are probabilities. The four reference profiles are")
    for sizes in EXAMPLES:
        print(label(sizes))
    print("case noise rule empty equal cap52 cap53 cap73 min sizes max sizes")
    for j, (name, law) in enumerate(cells):
        for r, rule in enumerate(RULES):
            lo, a, hi, b = extrema[r, j]
            print(name, law, rule, f"{cache[j][3][r]:.10g}",
                  *(rate(examples[s][j][r]) for s in EXAMPLES),
                  rate(lo), label(a), rate(hi), label(b))


if __name__ == "__main__":
    main()
