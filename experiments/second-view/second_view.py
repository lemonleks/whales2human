"""W01 counts two Dominica calls twice, once for each of two tags that recorded them.

W01 takes two rows for one call if they have the same number of clicks and every gap agrees within 2 ms. If one click was marked
differently, both rows stay. The clocks tell: the nearest call that both tags hold with the same gaps, to 0.5 ms, gives the
difference of the two clocks, and a second view starts where this difference puts it, to 5 ms.
Usage: python3 -I experiments/second-view/second_view.py experiments/closing.py TABLE.csv     (standard library)
"""
import csv
import sys
from collections import defaultdict
from itertools import accumulate
from runpy import run_path

W01 = run_path(sys.argv[1])
rows = defaultdict(list)                                   # tag: line, start, gaps
for line, r in enumerate(csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")), 2):
    n, tag = int(float(r["nClicks"])), r["REC"][:6]
    if tag in W01["DATES"] and 4 <= n <= 41:
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(g) > 0:
            rows[tag].append((line, float(r["TsTo"]), g))


def apart(g, h):
    return max(abs(a - b) for a, b in zip(g, h)) if len(g) == len(h) else 9.


def qualifies(g):
    return len(g) >= 8 and max(g[:2]) <= .23 + 1e-10 and W01["opening"]([round(x, 7) for x in g]) is not None


share = [0, 0]                                              # calls that two tags share by the clock, and those of them that the 2 ms rule keeps twice


def twice():
    for a in sorted(rows):
        for b in sorted(rows):
            if a >= b or W01["DATES"][a] != W01["DATES"][b]:
                continue
            same = [(t, u - t) for _, t, g in rows[a] for _, u, h in rows[b] if apart(g, h) < .0005]
            same = [(t, d) for t, d in same if sum(abs(d - e) < .3 for _, e in same) >= 3]      # chance likenesses differ in time
            if not same:
                print(f"no call on both: {a} with {sum(qualifies(g) for _, _, g in rows[a])} qualifying calls, {b} with {sum(qualifies(g) for _, _, g in rows[b])}")
            for line, t, g in rows[a]:
                for other, u, h in rows[b]:
                    near = min((k for k in same if k[0] != t), key=lambda k: abs(k[0] - t), default=None)
                    if near and abs(u - t - near[1]) < .005:
                        share[0] += 1
                        share[1] += apart(g, h) >= .002
                        if apart(g, h) >= .002 and qualifies(g) and qualifies(h):
                            yield line, other, t, u, g, h, near


def calls(skip):
    seen = defaultdict(list)
    for line, tag, g in sorted((line, tag, g) for tag in rows for line, _, g in rows[tag]):
        day = W01["DATES"][tag]
        if len(g) < 8 or line in skip or any(tag != o and apart(g, h) < .002 for o, h in seen[day]):
            continue
        seen[day].append((tag, g))
        if qualifies(g):
            g = [round(x, 7) for x in g]
            yield day, g, W01["opening"](g)


found = list(twice())
for line, other, t, u, g, h, near in found:
    a, b = [0, *accumulate(g)], [0, *accumulate(h)]
    moved = [1000 * (y - x) for x, y in zip(a, b)]
    middle = sorted(moved)[len(moved) // 2]
    print(f"lines {line} and {other}: {len(g) + 1} and {len(h) + 1} clicks, clocks differ by {t - u:.4f} s, by {-near[1]:.4f} s in the nearest call on both, {abs(near[0] - t):.1f} s away. "
          f"Clicks marked at another place: " + ", ".join(f"{i + 1} by {m - middle:+.1f} ms" for i, m in enumerate(moved) if abs(m - middle) > .5))
print(f"calls of 4 clicks or more that two tags share by the clock: {share[0]}, kept twice by the 2 ms rule {share[1]}")
for name, skip in (("as published", set()), ("without the second view", {p[1] for p in found}), ("without the first view", {p[0] for p in found})):
    print("\n" + name)
    W01["score_calls"]("Dominica", calls(skip))
