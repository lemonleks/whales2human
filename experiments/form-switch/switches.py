"""Exact per-rule power on fixed, observed focal trajectories."""

from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import product
from math import comb

from records import group

FORMS = [str(n) + flag for n in range(3, 8) for flag in "RU"] + ["L"]


def form(r):
    if r.n > 7:
        return "L"
    return str(r.n) + ("R" if max(r.gaps) <= D("1.5") * min(r.gaps) else "U")


def power(spec, randomize=True):
    # Drop each cell's minimum hit count. Its constant factor cancels.
    law = [1]
    for n, k, m in spec:
        poly = [
            comb(k, t) * comb(n - k, m - t)
            for t in range(max(0, m + k - n), min(k, m) + 1)
        ]
        out = [0] * (len(law) + len(poly) - 1)
        for i, u in enumerate(law):
            for j, v in enumerate(poly):
                out[i + j] += u * v
        law = out
    budget = Q(sum(law), 20)
    gain = 0
    for t in reversed(range(len(law))):
        take = min(budget, law[t])
        if take < law[t] and not randomize:
            break
        gain += take * 4**t
        budget -= take
        if budget == 0:
            break
    return Q(gain, sum(v * 4**t for t, v in enumerate(law)))


def scan(name, cases, activity=False):
    def key(c):
        extra = (c.z.s - c.x.e < 2, c.x.e - c.x.s < 1) if activity else ()
        return c.x.scope, c.x.role, c.x.n, form(c.y), extra

    cells = group(cases, key)
    movable = two_days = rules = 0
    best = upper = Q(0)
    for n, y, z in product(range(3, 8), FORMS, FORMS):
        if z == y or z[0] == str(n):
            continue
        available = [
            cell for (_, _, m, p, _), cell in cells.items() if m == n and p == y
        ]
        variable = []
        for cell in available:
            k = sum(form(c.z) == z for c in cell)
            if 0 < k < len(cell):
                variable.append((cell, k))
        for flag in "RU":
            rules += 1
            spec = []
            dates = set()
            for cell, k in variable:
                m = sum(form(c.x) == str(n) + flag for c in cell)
                if 0 < m < len(cell):
                    spec.append((len(cell), k, m))
                    dates.add(cell[0].date)
            movable += bool(spec)
            two_days += len(dates) >= 2
            best = max(best, power(spec))
        # Deliberately allow an unrelated binary prevalence in each cell.
        for margins in product(*(range(1, len(cell)) for cell, k in variable)):
            upper = max(
                upper,
                power([(len(cell), k, m) for (cell, k), m in zip(variable, margins)]),
            )
        if name == "both" and (n, y, z) == (5, "5U", "6U"):
            roster = sorted(
                (cell[0].date, len(cell), k, sum(form(c.x) == "5R" for c in cell))
                for cell, k in variable
            )
            assert roster == [
                ("2015-03-19", 5, 1, 0),
                ("2015-04-10", 2, 1, 0),
                ("2018-05-23", 4, 1, 3),
            ]
            assert power([(5, 1, 2), (2, 1, 1), (4, 1, 1)]) == Q(128, 385)
    assert rules == 900 and best <= upper
    switches = [c for c in cases if form(c.y) != form(c.z)]
    eligible = sum(c.z.n != c.x.n for c in switches)
    record = (len(cases), len(switches), eligible, movable, two_days, best, upper)
    print(name, *record)
    return record


def check(cases, liberal):
    print(
        "panel triples switches differing-count active active-on-two-dates power ceiling"
    )
    assert scan("S19A", [c for c in cases if c.panel == "S19A"]) == (
        147,
        36,
        25,
        2,
        0,
        Q(2, 25),
        Q(1, 5),
    )
    assert scan("S04", [c for c in cases if c.panel == "S04"])[:5] == (26, 14, 9, 6, 0)
    assert scan("both", cases) == (173, 50, 34, 8, 0, Q(8, 55), Q(128, 385))
    assert scan("activity", cases, True)[:5] == (173, 50, 34, 6, 0)
    assert scan("overlap", liberal)[:5] == (355, 77, 51, 10, 0)
    for randomize in (True, False):
        for n in range(1, 100):
            value = power([(2, 1, 1)] * n, randomize)
            if value >= Q(4, 5):
                break
        assert n == (16 if randomize else 18)
        print(
            "balanced pairs, randomized" if randomize else "balanced pairs, whole tail",
            n,
            f"{float(value):.6f}",
        )
