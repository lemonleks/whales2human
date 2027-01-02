"""Recompute the fifth-loss margin for all seven week origins. See week-plan.md."""
import csv
import gzip
import hashlib
import re
from collections import defaultdict
from datetime import date
from math import isclose, sqrt
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def rows(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(ROOT / name, "rt") as f:
        yield from csv.DictReader(f)


def slot(day, clock):
    return date.fromisoformat(day).toordinal() * 72 + int(clock[:2]) * 3 + int(clock[2:4]) // 20


def deep():
    minutes, laid = defaultdict(dict), defaultdict(dict)
    for name, table in (("minutes.csv.gz", minutes), ("laid.csv", laid)):
        for r in rows(name):
            key = r["station"], slot(r["day"], r["clock"])
            place = int(r["place"])
            limit = float(r["sea"]) + 14
            if table is minutes:
                i = place, int(r["minute"])
                value = bool(r["whale"]) and float(r["whale"]) >= limit
            else:
                i = place
                value = tuple(bool(r[c]) and float(r[c]) >= limit for c in ("before", "after"))
            assert i not in table[key]
            table[key][i] = value

    for r in rows("starts-each.csv"):
        day, clock = r["first_with"].split("T")
        key = r["station"], slot(day, clock.replace(":", ""))
        m, hits = minutes.pop(key), laid.pop(key)
        assert set(m) == {(i, j) for i in range(-6, 6) for j in range(11)}
        assert set(hits) == set(range(6))
        counts = [sum(v for (i, _), v in m.items() if (i >= 0) == side) for side in (0, 1)]
        assert counts == [int(r[c]) for c in ("loud_before", "loud_with")]
        yield key[1] // 72, counts[0] / 66, counts[1] / 66, *map(sum, zip(*hits.values()))
    assert not minutes and not laid


def shallow():
    grids = defaultdict(dict)
    for r in rows("stn7.csv.gz"):
        grid = grids[r["recorder"], r["day"][:4]]  # one season per year
        t = slot(r["day"], r["clock"])
        state = int(r["shots"])
        if state == 0 and float(r["loud"] or "nan") > 13:
            state = 2
        assert t not in grid
        grid[t] = str(state), int(r["whale"]) / int(r["pieces"])
    for grid in grids.values():
        first = min(grid)
        states = "".join(grid.get(t, ("?",))[0] for t in range(first, max(grid) + 1))
        for c in "01":
            states = re.sub(f"(?<={c})2{{1,2}}(?={c})", lambda m: c * len(m[0]), states)
        for match in re.finditer("0000002{0,3}111111", states):
            a, b = first + match.start(), first + match.end() - 6
            yield b // 72, *(mean(grid[t][1] for t in range(i, i + 6)) for i in (a, b)), 1, 1


def estimate(sample, k, correct=False):
    groups = defaultdict(list)
    for day, *values in sample:
        groups[(day + k) // 7].append(values)

    def totals(data):
        return [len(data), *map(sum, zip(*data))]

    def score(n, before, after, x, y):
        return (after * (x / y if correct else 1) - .8 * before) * 100 / n

    full = totals([row for group in groups.values() for row in group])
    deleted = []
    for week, group in groups.items():
        d = score(*(a - b for a, b in zip(full, totals(group))))
        # Check every subtraction by direct filtering and averaging.
        left = [r for r in sample if (r[0] + k) // 7 != week]
        ratio = sum(r[3] for r in left) / sum(r[4] for r in left) if correct else 1
        assert isclose(d, 100 * mean(r[2] * ratio - .8 * r[1] for r in left), abs_tol=1e-10)
        deleted.append(d)
    w = len(groups)
    center = mean(deleted)
    return w, score(*full), 2.24 * sqrt((w - 1) / w * sum((x - center)**2 for x in deleted))


def main():
    for line in (ROOT / "week-inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    sea, bank = list(deep()), list(shallow())
    assert (len(sea), len(bank)) == (355, 23)
    before = mean(r[1] for r in sea)
    print("origin deep shallow plain penalty fixed_min corrected_min corrected_max")
    for k, day in enumerate("Sun Sat Fri Thu Wed Tue Mon".split()):
        w, d, e = estimate(sea, k)
        _, adjusted, width = estimate(sea, k, True)
        n, control, error = estimate(bank, k)
        assert n >= 5
        penalty = max(0, control + error)
        if k == 0:
            sunday = penalty
        low = adjusted - width - .035 * before / .3515
        high = adjusted - width - .025 * before / .3525
        print(day, w, n, *(f"{v:.4f}" for v in
              (d - e, penalty, low - sunday, low - penalty, high - penalty)))


if __name__ == "__main__":
    main()
