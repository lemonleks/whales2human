"""Post hoc controls in sensitivity.md, with the same data and roster as order.py."""
from collections import defaultdict
from fractions import Fraction as F
from math import sqrt
from pathlib import Path
import runpy
import sys

audit = runpy.run_path(str(Path(__file__).with_name("order.py")))


def within(pairs, group, same_sign):
    by_line = defaultdict(list)
    for p in pairs:
        by_line[p.line].append(p)
    now, earlier = [], []
    count = 0
    for p in pairs:
        alternatives = []
        for q in by_line[p.line]:
            if abs(q.index-p.index) < 2:
                continue
            if same_sign and (p.v.k-p.u.k)*(q.v.k-q.u.k) <= 0:
                continue
            alternatives.append(audit["order"](p.u, p.v, q.u.k, q.v.k))
        if alternatives:
            count += len(alternatives)
            alternative = audit["average"](alternatives)
            now.append((p.line, (*p.scores[:2], *alternative[:2])))
            earlier.append((p.line, (*p.scores[2:], *alternative[2:])))
    print("Same sign required", same_sign, "ordered substitutions", count)
    audit["report"]("Current sound, listed versus within-line donor", now, group)
    audit["report"]("Earlier sound, listed versus within-line donor", earlier, group)


def common(m):
    """At lag k or 2k, use the same first segment and normalize both energies."""
    scores = []
    for u in m.centered:
        k = m.k
        n = len(u)-2*k
        left = u[:n]
        a = int(left@left)
        similarities = []
        for lag in (k, 2*k):
            right = u[lag:lag+n]
            b = int(right@right)
            if not a*b:
                return None
            similarities.append(abs(int(left@right))/sqrt(a*b))
        scores.append(audit["credit"](similarities[0]-similarities[1]))
    return tuple(scores)


def small(low, group, rows):
    available = close = 0
    scored = []
    for i, j, m in low:
        r = rows[i]
        x = F(r[f"IPI{j}"])
        neighbours = [F(r[f"IPI{q}"] or 0) for q in (j-1, j+1) if 1 <= q <= int(r["nClicks"])]
        regular = [y for y in neighbours if 2 <= y <= 9]
        available += bool(regular)
        close += any(abs(y-2*x) <= F(1, 10) for y in regular)
        scores = common(m)
        if scores is not None:
            scored.append((i, scores))
    print("Low marks, regular neighbour, one within .10 ms of double", len(low), available, close)
    audit["report"]("Equal counts, shorter versus twice", scored, group)


def same_group(pairs, group):
    pools = defaultdict(list)
    for p in pairs:
        pools[group[p.line], p.cell].append(p)
    pool = [q for q in pools.values() if len(q) > 1]
    print("Other line within overlap group, eligible targets, ordered donors",
          sum(len(q) for q in pool), sum(len(q)*(len(q)-1) for q in pool))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 5:
        sys.exit("sensitivity.py S19A.csv rows.csv S07 stereo-caller-label.sha256")
    rows, group, pairs, low, _ = audit["inputs"](*map(Path, sys.argv[1:]))
    for role in (0, 1):
        print("Focal", role)
        for same_sign in (False, True):
            within(pairs[role], group, same_sign)
        same_group(pairs[role], group)
        small(low[role], group, rows)
