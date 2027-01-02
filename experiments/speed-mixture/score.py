"""Can a shorter repeat justify borrowing part of the caller's speed change?"""
from collections import Counter
from contextlib import redirect_stdout
import csv
from io import StringIO
from math import floor
from pathlib import Path
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E))
sys.path.insert(0, str(E.parent / "tools"))
import paired_speed_change as p
import s06


def inputs(root):
    calls = p.swing["markers"](root / "S19A")
    marks = {m.line: m for group in calls.values() for m in group}
    with (E / "behaviour-labels/deployments.csv").open() as f:
        wear = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
                for r in csv.DictReader(f)}
    with (E / "s19a-rows/rows.csv").open() as f:
        flagged = {int(r["line"]) for r in csv.DictReader(f)}
    return calls, marks, wear, flagged


def screen(key, row, marks, wear, flagged):
    a, i, b, j = key
    if {i, j, *row.prior} & flagged:
        return "flag"
    for tag, line, prev, delay, future in [(a, i, row.prior[0], 0, 0),
                                           (b, j, row.prior[1], 1, 50)]:
        full = "sw15_" + tag
        on, off = wear[full]
        end = floor(10*(marks[line].end+delay))
        low, high = end-154, end+future
        if not on <= min(marks[prev].start, low/10) <= high/10 < off:
            return "wear"
        if low <= {"078c": 163460, "091a": 64320}.get(tag, -1) <= high:
            return "skip"
        if any(10*(lo-1) <= high and 10*(hi+1) >= low
               for lo, hi in s06.FAULTS.get(full, ())):
            return "fault"
    return "pass"


def replay(root, calls, use_b=False):
    rows = {}
    with redirect_stdout(StringIO()):
        for x, y, lag in p.PAIRS:
            linked = p.links(calls[x], calls[y], lag, .5)
            for a, b in [(x, y), (y, x)]:
                pairs = [(u, v) if a == x else (v, u) for u, v in linked]
                pairs = [(u, v) for u, v in pairs if u.role == "A"]
                A, B = (p.sensors(root / "S06", k) for k in (a, b))
                issues, counts = p.freeze(A, B, pairs, 0, a, b, use_b)
                rows.update(p.score(B, b, False, issues, counts))
    return rows


def terms(row):
    _, _, a0, b0, a, b = row.history
    return (a-a0)/4, (b-b0)/4, row.outcome-b


def profile(residual, slope, weights):
    active = slope != 0
    knots = np.clip(residual[active]/slope[active], 0, 1)
    def loss(w):
        return float(weights @ np.abs(residual-w*slope))
    optimum, w = min((loss(w), w) for w in [0., 1., *knots])
    oracle = loss(np.clip(np.divide(residual, slope, out=np.zeros_like(slope),
                                    where=active), 0, 1))
    derivative = weights @ np.where(residual == 0, abs(slope), -np.sign(residual)*slope)
    return loss(0), loss(.5), loss(1), derivative, w, optimum, oracle


def summary(name, rows):
    if not rows:
        print(name, "empty")
        return
    sizes = Counter(r.burst for r in rows)
    days = Counter(tag[:3] for tag, _ in sizes)
    weights = np.array([1/(sizes[r.burst]*days[r.tag[:3]]*len(days)) for r in rows])
    a, b, y = np.array(list(map(terms, rows))).T
    cue = np.array([r.shorter for r in rows], bool)
    rotation = np.array([r.rotated for r in rows], bool)
    res, delta = y-b, a-b
    values = profile(res, delta*cue, weights)
    rivals = [weights @ abs(res-.5*delta*flag) for flag in (1, ~cue, rotation)]
    print(name, len(rows), len(sizes), sum(cue),
          *(f"{x:.9f}" for x in (*values, *rivals)))


def main(root):
    calls, marks, wear, flags = inputs(root)
    base = replay(root, calls)
    copy = replay(root, calls, True)
    rows = list(base.values())
    assert base.keys() == copy.keys() and len(rows) == 102
    old = p.weighted(rows, lambda r: r.errors[:3], False)
    assert np.allclose(old, [.060183, .060584, .058320], rtol=0, atol=5e-7)
    print("parent history cue persistence", *(f"{x:.9f}" for x in old))
    keep = {k: screen(k, r, marks, wear, flags) for k, r in base.items()}
    print("screen", dict(Counter(keep.values())))
    print("A B burst shorter copy screen B-only mixed absolute errors m/s")
    for k, r in base.items():
        a, b, y = terms(r)
        print("case", k[1], k[3], r.burst[1], int(r.shorter), int(copy[k].shorter),
              keep[k], f"{abs(y-b):.9f}", f"{abs(y-(a+b)/2 if r.shorter else y-b):.9f}")
    print("group calls bursts shorter own half full derivative w minimum hindsight always complement rotated")
    summary("all", rows)
    for day, group in p.by_date(rows).items():
        summary(day, group)
        summary("omit"+day, [r for r in rows if r.tag[:3] != day])
    summary("screened", [r for k, r in base.items() if keep[k] == "pass"])
    summary("copy", list(copy.values()))
    summary("first", [r for r in rows if r.first])
    summary("opposed", [r for r in rows if r.shorter and terms(r)[0]*terms(r)[1] < 0])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
