"""Alternative crossing and matching checks. Exact weight sweep after scoring."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exit_time as forecast


def first(z, n):
    count = previous = 0
    for k, x in enumerate(z, 1):
        side = int(x >= 2)-int(x <= -2)
        count = count+1 if side and side == previous else int(bool(side))
        if count == n:
            return k-n+1
        previous = side
    return 301


def disjoint(edges):
    ids = sorted({i for pair in edges for i in pair})
    A = np.array([[int(i in p) for p in edges] for i in ids])
    g = np.array([v[2]-v[1] for v in edges.values()])
    answers = []
    for direction in (-1, 1):
        fit = milp(-4*len(edges)-direction*g, integrality=1, bounds=Bounds(0, 1),
                   constraints=LinearConstraint(A, 0, 1), options={"mip_rel_gap": 0})
        assert fit.success
        x = np.rint(fit.x).astype(int)
        assert (A @ x <= 1).all()
        answers.append(int(x @ g))
    return int(x.sum()), *answers


def blend(rows):
    # Each comparison has equal wait-free weight within tag. One such tag per date here.
    assert len({tag[:-1] for tag in rows}) == len(rows)
    changes = defaultdict(list)
    for tag, pairs in rows.items():
        for a, b in pairs:
            if a[0] > b[0]:
                a, b = b, a
            start, end = (F(a[i])-F(b[i]) for i in (1, 2))
            assert start and end
            if start*end < 0:
                changes[start/(start-end)].append((tag, 1 if end > 0 else -1))
    print("crossings", len(changes), "tags", len({t for v in changes.values() for t, _ in v}))
    for x, updates in sorted(changes.items()):
        print("weight", round(float(x), 9), updates)
    cuts = sorted({F(0), F(1), *changes})
    best, stable = F(0), 0
    for x in sorted(cuts+[(a+b)/2 for a, b in zip(cuts, cuts[1:])]):
        gains = {}
        for tag, pairs in rows.items():
            score = F(0)
            for a, b in pairs:
                def right(c):
                    return (1-c)*(F(a[1])-F(b[1]))+c*(F(a[2])-F(b[2]))
                def credit(c):
                    d = right(c)*(b[0]-a[0])
                    return F(1, 2) if not d else F(int(d > 0))
                score += credit(x)-credit(0)
            gains[tag] = score/len(pairs)
        tally = {tag: F(0) for tag in rows}
        for cut, updates in sorted(changes.items()):
            if cut > x:
                break
            for tag, delta in updates:
                tally[tag] += F(delta, len(rows[tag])*(2 if x == cut else 1))
        assert gains == tally
        whole = sum(gains.values())
        gain = whole/len(gains)
        best = max(best, gain)
        stable += int(gain > 0 and all(whole-v > 0 for v in gains.values()))
        print("test", f"{float(x):.9f}", gain)
    print("best", best, "positive through omissions", stable)


def main(folder):
    toy = np.zeros(300)
    toy[4:14] = 2
    toy[14:24] = -2
    assert first(toy, 10) == forecast.wait(toy, 10) == 5
    assert first(toy, 11) == forecast.wait(toy, 11) == 301
    assert forecast.compare((3,), (3,), 5, 301) == (1,)
    assert forecast.compare((1,), (3,), 301, 301) is None
    cases = list(forecast.read(folder))
    for mode, n in (("full", 10), ("clear", 10), ("before", 10), ("single", 1), ("twenty", 20)):
        sample = [a for a in cases if getattr(a, mode, True)]
        with redirect_stdout(StringIO()):
            times, edges, days = forecast.panel(sample, n, mode)
        waits = {a.line: first(a.path, n) for a in sample}
        assert times == waits
        points, rows = defaultdict(dict), defaultdict(list)
        for a, b in combinations(sample, 2):
            i, j = waits[a.line], waits[b.line]
            if (a.tag, a.count) == (b.tag, b.count) and i != j:
                rows[a.tag].append(((i, *a.forecast[1:3]), (j, *b.forecast[1:3])))
                points[a.tag][a.line, b.line] = tuple(1+int(np.sign(u-v))*int(np.sign(j-i))
                                                       for u, v in zip(a.forecast, b.forecast))
        assert points == edges
        for tag, scores in points.items():
            assert disjoint(scores) == forecast.bounds(scores)
        print("verified", mode, len(times), sum(map(len, edges.values())), len(days))
        if mode == "full":
            blend(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
