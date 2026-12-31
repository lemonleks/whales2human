"""Can T-3092 change its margin without changing an earlier answer?"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "count-roles"))
import audit


def bounds(rows, locked):
    """Each row gives P line, P class, A class and Q class in one cell."""
    small, large = sorted(rows[0][1:3])
    fixed = quota = 0
    values = []
    for line, p, a, q in rows:
        if line in locked:
            fixed += (p == q) - (a == q)
        else:
            quota += p == small
            values.append((q == small) - (q == large))
    values.sort()
    base = fixed - sum(values)
    result = (base + 2 * sum(values[:quota]),
              base + 2 * sum(values[len(values) - quota:]))

    # Independent enumeration with literal hit scoring, including locked rows.
    free = [i for i, row in enumerate(rows) if row[0] not in locked]
    places = sum(rows[i][1] == large for i in free)
    scores = set()
    for chosen in combinations(free, places):
        score = 0
        for i, (_, p, a, q) in enumerate(rows):
            if i in free:
                p, a = (large, small) if i in chosen else (small, large)
            score += (p == q) - (a == q)
        scores.add(score)
    assert result == (min(scores), max(scores))
    return result


def eligible(calls):
    sections = defaultdict(list)
    for c in calls:
        if c.focal:
            sections[c.tag, c.section].append(c)
    return {q.row for group in sections.values()
            for p, q in pairwise(sorted(group, key=lambda c: (c.start, c.row)))
            if 0 < q.start - p.end <= 30}


def report(name, trials, locked):
    fields = "n repeat copy locked low high variable".split()
    daily = {day: Counter(dict.fromkeys(fields, 0)) for day in audit.DATES}
    for cell in audit.groups(trials, "section").values():
        rows = [(t.p.row, t.p.label, t.a.label, t.q.label) for t in cell]
        lo, hi = bounds(rows, locked)
        d = daily[cell[0].day]
        d.update(n=len(cell), repeat=sum(t.margin == 1 for t in cell),
                 copy=sum(t.margin == -1 for t in cell),
                 locked=sum(t.p.row in locked for t in cell),
                 low=lo, high=hi, variable=len(cell) if lo != hi else 0)
        if lo != hi:
            print("variable", cell[0].day, lo, hi, "Q lines", [t.q.row for t in cell])
    total = Counter()
    for d in daily.values():
        total.update(d)
    print(name, dict(total))
    print("date", *fields, "omit low high")
    for day, d in daily.items():
        print(day, *d.values(), "omit", total["low"] - d["low"], total["high"] - d["high"])
    return total["low"], total["high"]


def shifts(a, q):
    n = len(a)
    scores = [sum(x == y for x, y in zip(a[k:] + a[:k], q)) for k in range(n)]
    expected = Fraction(sum(count * q.count(x) for x, count in Counter(a).items()), n)
    assert sum(scores) == n * expected
    return scores


def move_cues(name, trials, adjacent):
    cells = defaultdict(list)
    for t in sorted(trials, key=lambda t: (t.q.start, t.q.row)):
        cells[t.q.tag, t.q.section, t.p.label].append(t)
    daily = {day: Counter() for day in audit.DATES}
    for cell in cells.values():
        step = 2 if adjacent else len(cell)
        for i in range(0, len(cell), step):
            group = cell[i:i + step]
            scores = shifts([t.a.label for t in group], [t.q.label for t in group])
            lo, hi = min(scores), max(scores)
            daily[group[0].day].update(n=len(group), hits=scores[0], low=lo, high=hi,
                                       mean=Fraction(sum(scores), len(scores)),
                                       variable=len(group) if lo != hi else 0)
            if lo != hi:
                print("Q lines", [t.q.row for t in group], "hits by offset", scores)
    total = sum(daily.values(), Counter())
    excess = total["hits"] - total["mean"]
    print(name, "neighbors" if adjacent else "section", dict(total), "excess", excess)
    print("date n hits mean low high variable excess omit-excess")
    for day, d in daily.items():
        delta = d["hits"] - d["mean"]
        print(day, *(d[k] for k in "n hits mean low high variable".split()), delta, excess - delta)


def main(root):
    if not __debug__:
        raise RuntimeError("Run without -O to enable replay checks")
    toy = [(1, 4, 5, 4), (2, 5, 4, 5)]
    assert bounds(toy, set()) == (-2, 2) and bounds(toy, {1}) == (2, 2)
    calls, links = audit.read(root)
    trials, stats = audit.reconstruct(calls, False)
    disputed = audit.disputes(calls)
    flags = {t: audit.exclusion(t, links, disputed) for t in trials}
    print(Counter(flags.values()))
    strict = [t for t in trials if flags[t] == "keep"]
    answers = {t.q.row for t in trials}
    all_q = eligible(calls)
    assert len(all_q) == stats["gaps"] == 991 and answers <= all_q
    assert len(trials) == len({t.p.row for t in trials}) == len({t.a.row for t in trials}) == 156
    assert len(strict) == 62
    assert report("full unrestricted", trials, set()) == (64, 82)
    assert report("strict unrestricted", strict, set()) == (25, 29)
    for name, sample in [("strict", strict), ("full", trials)]:
        report(name + " within", sample, {t.q.row for t in sample})
        if name == "strict":
            report("strict / 156", sample, answers)
        report(name + " / 991", sample, all_q)
    assert shifts([5, 6], [5, 6]) == [2, 0]
    assert shifts([5, 6], [5, 5]) == [1, 1]
    for name, sample in [("strict", strict), ("full", trials)]:
        for adjacent in (False, True):
            move_cues(name, sample, adjacent)
    if "--cases" in sys.argv:
        print("P A Q margin exclusion")
        for t in trials:
            print(t.p.row, t.a.row, t.q.row, t.margin, flags[t])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
