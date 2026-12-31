"""Recount the reported witnesses without importing either scoring program."""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path

HERE = Path(__file__).parent
MIX = {"steady": "SSSS", "common-half": "SSCC", "common-all": "CCCC",
       "follow-half": "FFSS", "follow-quarter": "FSSS", "mixed": "FFCS"}


def weights(case, law, outage):
    # For continuous noise use the midpoints of the four equal intervals
    # cut by -100, 0 and 100. Vote signs are constant inside each interval.
    noise = (-150, -50, 50, 150) if law == "uniform" else (-200, 0, 0, 200)
    votes = Counter()
    for kind, x, e in product(MIX[case], (-100, 100), noise):
        y = e if kind == "S" else e + x
        flag = kind == "C" and not outage
        votes[-1 if flag else (x*y > 0) - (x*y < 0)] += 1
    return votes[1], votes[-1], votes[0]


def thresholds():
    row = [1]
    for n in range(81):
        # Descend from unanimity until the fair tail is too large.
        total = 0
        for w in range(n, -1, -1):
            total += row[w]
            if 20*total > 2**n:
                yield w + 1
                break
        row = [i+j for i, j in zip(row+[0], [0]+row)]


LIMIT = list(thresholds())


@cache
def rows(n, votes):
    """For each nonzero count m, weights indexed by positive count."""
    w, l, t = votes
    out = {}
    for m in range(n + 1):
        ways = comb(n, m)*t**(n-m)
        if ways:
            out[m] = [ways * comb(m, i) * w**i * l**(m-i) for i in range(m+1)]
    assert sum(map(sum, out.values())) == sum(votes)**n
    return out


@cache
def pool(k, up, down):
    # Combine two independent groups conditional on numbers of non-ties.
    if up == down and k:
        return pool(0, up, down)
    result = 0
    for m, a in rows(80-k, up).items():
        for n, b in rows(k, down).items():
            low = LIMIT[m+n]
            tail = 0
            for i, mass in enumerate(a):
                if i == 0:
                    tail = sum(b[low:])
                elif 0 <= low-i <= n:
                    tail += b[low-i]
                result += mass * tail
    return result


@cache
def yes(n, up, down, rule):
    return sum(weight * sum(row[(n if rule == "majority" else m)//2+1:])
               for weight, votes in ((4, up), (1, down))
               for m, row in rows(n, votes).items())


@cache
def distribution(sizes):
    counts = Counter()
    for flags in product((0, 1), repeat=8):
        k = sum(n*f for n, f in zip(sizes, flags))
        counts[k] += 4**(8-sum(flags))
    assert sum(counts.values()) == 5**8
    return counts


@cache
def check(case, law, rule, sizes):
    up, down = [weights(case, law, outage) for outage in (False, True)]
    if rule == "first":
        votes = tuple(4*a+b for a, b in zip(up, down))
        return sum(sum(row[LIMIT[m]:]) for m, row in rows(8, votes).items()) / 160**8
    if rule == "pooled":
        mass = sum(count * pool(k, up, down) for k, count in distribution(sizes).items())
        return mass / (5**8 * 32**80)
    poly = [1]
    for n in sizes:
        p = yes(n, up, down, rule)
        q = 5 * 32**n - p
        poly = [q*a + p*b for a, b in zip(poly+[0], [0]+poly)]
    assert sum(poly) == 5**8 * 32**80
    return sum(poly[7:]) / sum(poly)


def parse(s):
    sizes = tuple(map(int, s.split(",")))
    assert len(sizes) == 8 and sum(sizes) == 80 and min(sizes) > 0
    return sizes


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    lines = (HERE / "power.txt").read_text().splitlines()
    examples = list(map(parse, lines[7:11]))
    assert [s[-1] for s in examples] == [10, 52, 53, 73]
    parent = {}
    guard = HERE.parent / "reply-clocks/guard.txt"
    digest = "c1567e419dcffaad318b1ecc64b642c92732bd080dd7fe4dba708e56aafd23ca"
    assert sha256(guard.read_bytes()).hexdigest() == digest
    for row in guard.read_text().splitlines():
        if row in ("three-point", "uniform"):
            law = row.split("-")[0]
        if " penalty " in row:
            fields = row.split()
            parent[fields[0], law] = fields[5], fields[7]
    assert len(parent) == 12
    for (case, law), (p8, p80) in parent.items():
        assert f"{check(case, law, 'first', examples[0]):.9g}" == p8
        if "C" not in MIX[case]:
            assert f"{check(case, law, 'pooled', examples[0]):.9g}" == p80
    print("Parent 12 first-exchange and 6 unaffected pooled rates matched")
    seen = set()
    for line in lines[12:]:
        case, law, rule, empty, *ref, low, a, high, b = line.split()
        assert len(ref) == 4
        seen.add((case, law, rule))
        t = weights(case, law, False)[2]
        n = {"first": 8, "pooled": 80}.get(rule)
        assert f"{(t/32)**n if n else 0:.10g}" == empty
        for s, expected in zip(examples + [parse(a), parse(b)], ref + [low, high]):
            got = check(case, law, rule, s)
            assert f"{got:.10g}" == expected, (case, law, rule, s, got, expected)
    assert len(seen) == 48
    # Check the earlier all-common boundary witnesses at the reported precision.
    audit = (HERE / "results.txt").read_text().splitlines()
    for sizes, row in zip(examples, audit[2:6]):
        p = check("common-all", "uniform", "pooled", sizes)
        assert row.endswith(f"{sizes} {100*p:.9f}%")
    print("All four earlier all-common witnesses matched")
    print("48 empty rates and 288 reference and extremum rates matched")
    for line in lines[2:6]:
        rule, safe, strong, both, worst, bad, best, good = line.split()
        null = max(check(c, l, rule, parse(bad)) for c, l in parent if "F" not in MIX[c])
        target = min(check(c, l, rule, parse(good)) for c, l in parent
                     if c in ("mixed", "follow-half"))
        assert f"{null:.10g}" == worst and f"{target:.10g}" == best
        assert target < 0.8 and strong == both == "0"
        assert int(safe) == (225132 - 1286 if rule == "pooled" else 225132)
        print(rule, "worst null and best minimum target witnesses matched")


if __name__ == "__main__":
    main()
