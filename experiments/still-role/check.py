"""Exact sign audit of fixed T-5072 pairs. Run with Python 3.10+."""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path


def rows(name, digest):
    data = (Path(__file__).resolve().parents[1] / "still-bouts" / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return [line.split() for line in data.decode().splitlines() if line.strip()]


raw = rows("result.txt", "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa")
audit = rows("verify.txt", "f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32")
dates = {f[2]: f[1] for f in raw if f[0] == "tag"}
cases = {f[2]: f for f in raw if f[0] == "case"}
pairs = next(f[2:] for f in raw if f[:2] == ["all", "pairs"])
assert len({x for p in pairs for x in p.split("/")}) == 2 * len(pairs) == 30
tags = {p: cases[p.split("/")[0]][1] for p in pairs}
other = {p.replace("-", "/"): f[0] for f in audit if f[1:2] == ["pairs"] for p in f[2:]}
assert set(other) == set(pairs)


def contrast(a, b):
    return a - b, abs(b) - abs(a)


assert contrast(3, 0) == (3, -3) and contrast(0, -3) == (3, 3)
values = {}
for p in pairs:
    left, right = (cases[x] for x in p.split("/"))
    assert left[1] == right[1] == "sw" + other[p][5:]
    assert (left[3], right[3]) == ("0", "1")
    values[p] = contrast(*(int((Decimal(f[7]) - Decimal(f[6])) * 10**9)
                           for f in (left, right)))

# Common denominator for up to 8 pairs/tag, 2 tags/date, 5 dates.
SCALE = 840 * 2 * 60 * 10**9


def score(keep):
    counts = Counter(tags[p] for p in keep)
    views = Counter(dates[t] for t in counts)
    weights = {t: (840 // n) * (2 // views[dates[t]]) * (60 // len(views))
               for t, n in counts.items()}
    assert sum(weights[tags[p]] for p in keep) * 10**9 == SCALE
    return tuple(sum(weights[tags[p]] * values[p][i] for p in keep) for i in range(2))


def independent(keep):
    # Second manifest, floating point, published absolute losses for dominance.
    counts = Counter(other[p] for p in keep)
    views = Counter(t[:8] for t in counts)
    total = dominance = 0.
    for p in keep:
        t = other[p]
        denom = len(views) * views[t[:8]] * counts[t]
        a, b = (cases[x] for x in p.split("/"))
        total += (float(a[7]) - float(b[7]) - float(a[6]) + float(b[6])) / denom
        dominance += (float(b[8]) - float(a[8])) / denom
    return total, dominance


def show(nums):
    return " ".join(f"{x / SCALE:.9f}" for x in nums)


days = sorted(set(map(dates.get, tags.values())))
assert len(days) == 5
assert all(abs(x / SCALE - y) < 2e-6 for x, y in zip(score(pairs), (2.676795463, 1.430904)))
print("contrast and upward dominance (m)")
print("full", show(score(pairs)))
for day in days:
    group = [p for p in pairs if dates[tags[p]] == day]
    print(day, len(group), show(score(group)), "omit", show(score(set(pairs) - set(group))))

blocks = defaultdict(list)
for k in range(len(pairs)):
    for drop in combinations(pairs, k):
        keep = set(pairs) - set(drop)
        exact = score(keep)
        assert all(abs(x / SCALE - y) < 1e-8 for x, y in zip(exact, independent(keep)))
        if k == 1:
            print("omit", drop[0], show(exact))
        blocks["any", k].append((exact, drop))
        if len({dates[tags[p]] for p in keep}) == 5:
            blocks["five", k].append((exact, drop))

for mode in ("five", "any"):
    print(mode, sum(len(blocks[mode, k]) for k in range(15)), "subsets")
    for i, name in enumerate(("contrast", "dominance")):
        print(name, "removed nonpositive eligible minimum witness")
        for k in range(15):
            block = blocks[mode, k]
            if not block:
                break
            failures = sum(x[i] <= 0 for x, _ in block)
            minimum, witness = min((x[i], d) for x, d in block)
            print(k, failures, len(block), show([minimum]), *witness)
            if failures:
                break

# A singleton attains each date's lower bound, even on the two-tag date.
for i in (0, 1):
    worst = [min((p for p in pairs if dates[tags[p]] == day), key=lambda p: values[p][i])
             for day in days]
    assert score(worst)[i] == min(v[i] for k in range(11) for v, _ in blocks["five", k])
