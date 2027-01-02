"""T-5072. Hold the training mix fixed while hiding individual labels."""
import csv
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb, prod
from pathlib import Path
from statistics import mean
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]


class Call(NamedTuple):
    date: str
    tag: str
    line: int
    other: bool
    screened: bool
    prior: F
    residual: F


def read(name, digest):
    data = (ROOT / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode().splitlines()


def inputs():
    table = read("still-bouts/result.txt",
                 "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa")
    manifest = read("still-bouts/verify.txt",
                    "f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32")
    faults = read("s19a-rows/rows.csv",
                  "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    dates = {}
    rows = []
    for line in table:
        if line.startswith("tag 20"):
            _, day, tag, *_ = line.split()
            dates[tag] = day
        if line.startswith("case sw"):
            _, tag, loc, role, clear, start, b, y, *_ = line.split()
            rows.append(Call(dates[tag], tag, int(loc), role == "0",
                             clear == start == "1", F(b), F(y) - F(b)))
    members = [(tag[5:], role == "0", int(i))
               for tag, role, *ids in map(str.split, manifest)
               if tag.startswith("sw") and role in ("0", "1") for i in ids]
    assert sorted(members) == sorted((r.tag[2:], r.other, r.line) for r in rows)
    return rows, {int(r["line"]) for r in csv.DictReader(faults)}


def cell(r):
    return r.tag, (r.prior > 0) - (r.prior < 0)


def median(rows, group):
    sizes = Counter(map(group, rows))
    counts = Counter(group(r) for r in rows if r.other)
    half = F(sum(counts.values()), 2)
    if not half:
        raise ValueError("No other calls in training")
    total = F(0)
    left = None
    for r in sorted(rows, key=lambda x: x.residual):
        total += F(counts[group(r)], sizes[group(r)])
        if left is None and total >= half:
            left = r.residual
        if total > half:
            return (left + r.residual) / 2


def fits(train):
    return (F(0), median(train, lambda r: None), median(train, lambda r: r.tag),
            median(train, cell), median(train, lambda r: r.other))


def allocations(train):
    """Count each possible central row (odd) or adjacent selected pair (even)."""
    rows = sorted(train, key=lambda x: (x.residual, x.line))
    need = Counter(cell(r) for r in rows if r.other)
    size = Counter(map(cell, rows))
    m = sum(need.values())
    result = Counter()
    for i, a in enumerate(rows):
        before = Counter(map(cell, rows[:i]))
        for j in ([i] if m % 2 else range(i + 1, len(rows))):
            b = rows[j]
            after = Counter(map(cell, rows[j+1:]))
            fixed = Counter([cell(a)] if i == j else [cell(a), cell(b)])
            # Count ways to select exactly (m-1)//2 rows below a.
            ways = Counter({0: 1})
            for g in size:
                k = need[g] - fixed[g]
                nxt = Counter()
                for x in range(max(0, k - after[g]), min(k, before[g]) + 1):
                    choices = comb(before[g], x) * comb(after[g], k - x)
                    for rank, count in ways.items():
                        nxt[rank + x] += choices * count
                ways = nxt
                if not ways:
                    break
            count = ways[(m - 1) // 2]
            if count:
                result[(a.residual + b.residual) / 2] += count
    assert sum(result.values()) == prod(comb(size[g], need[g]) for g in size)
    return result


def loss(test, correction):
    tags = defaultdict(list)
    for r in test:
        tags[r.tag].append(abs(r.residual - correction))
    return mean(mean(values) for values in tags.values())


def show(values):
    return " ".join(f"{float(x):.9f}" for x in values)


def run(rows, name, detail=False):
    scores = []
    for day in sorted({r.date for r in rows if r.other}):
        test = [r for r in rows if r.date == day and r.other]
        train = [r for r in rows if r.date != day]
        shifts = fits(train)
        errors = [loss(test, c) for c in shifts]
        if detail:
            print("shift", day, len(train), show(shifts))
            for r in test:
                print("miss", day, r.tag, r.line, show([r.residual]),
                      show(abs(r.residual - c) for c in shifts))
            dist = allocations(train)
            losses = Counter()
            for c, count in dist.items():
                losses[loss(test, c)] += count
            n = sum(losses.values())
            good = sum(v for x, v in losses.items() if x <= errors[-1])
            errors.append(sum(x * v for x, v in losses.items()) / n)
            print("allocations", day, good, "of", n, "shifts", len(dist))
            print("loss", day, len(test), show(errors))
        scores.append(errors)
    avg = list(map(mean, zip(*scores)))
    _, p, t, m, label = avg[:5]
    print(name, len(rows), sum(r.other for r in rows), len(scores), show(avg),
          "parts", show([p - t, t - m, m - label]))


def synthetic():
    for values, signs, gain in [([0, 0, 2, 2], [1]*4, 1),
                                ([0]*4, [1]*4, 0),
                                ([0, 0, 2, 2], [1, 1, -1, -1], 0)]:
        train = [Call("A", "a", i, i < 2, True, F(s), F(v))
                 for i, (v, s) in enumerate(zip(values, signs))]
        test = [Call("B", "b", 5, True, True, F(1), F(0))]
        _, p, _, m, label = fits(train)
        assert loss(test, m) - loss(test, label) == gain
        assert loss(test, p) == int(any(values))
    print("synthetic win, tie and mix-only tie passed")


if __name__ == "__main__":
    synthetic()
    rows, repairs = inputs()
    selected = [r for r in rows if r.screened]
    for g in sorted(set(map(cell, selected))):
        group = [r for r in selected if cell(r) == g]
        print("cell", *g, sum(r.other for r in group), "of", len(group))
    print("metres: trend P T M L [random mean for loss]; miss starts with signed residual")
    print("summary: rows targets dates losses parts P-T T-M M-L")
    run(selected, "screen", True)
    for d in sorted(set(r.date for r in rows)):
        run([r for r in selected if r.date != d], "omit " + d)
    print("flagged screened lines", sorted(r.line for r in selected if r.line in repairs))
    run([r for r in selected if r.line not in repairs], "repair-free")
    run(rows, "all")
