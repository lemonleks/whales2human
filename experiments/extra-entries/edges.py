"""Paired changes when moving either edge of a window. See edge-plan.md."""

from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import borders
import run


G = D(".205")
WINDOWS = ((0, 0), (G, 0), (0, G), (G, G))
METRICS = (
    "zero", "inner", "outer", "both", "inner-zero", "outer-zero",
    "both-zero", "interaction", "flag part", "control part",
)


def sides(rows, s, end, inner, outer):
    return (
        run.entry(rows, s - 5 - outer, s - inner),
        run.entry(rows, end + inner, end + 5 + outer),
    )


def compare(flag, refs):
    ref = [F(sum(col), len(col)) for col in zip(*refs, strict=True)]
    z, i, o, b = [v - r for v, r in zip(flag, ref, strict=True)]
    return z, i, o, b, i - z, o - z, b - z, b - i - o + z, flag[3] - flag[0], ref[0] - ref[3]


def calculate(sample):
    changes = Counter()
    panels = []
    for day, options in sample:
        choices = []
        for tag, blocks in options.items():
            deltas = []
            for block in blocks:
                events = list(run.eligible(tag, block, D(0), G, Counter()))
                time = {j: (s, s + sum(g)) for s, j, _, _, g in block}
                scores = {}
                for line, flag, gaps, original in events:
                    s, end = time[line]
                    values = [sides(block, s, end, *w) for w in WINDOWS]
                    scores[line] = [a - b for b, a in values]
                    assert original == scores[line][0]
                    changes[flag, "eligible"] += 1
                    for name, value in zip(METRICS[1:4], values[1:], strict=True):
                        changes[flag, name] += value != values[0]
                for line, flag, gaps, _ in events:
                    if flag:
                        refs = [
                            scores[j] for j, f, g, _ in events
                            if not f and run.close(gaps[:-1], g)
                        ]
                        if refs:
                            deltas.append(compare(scores[line], refs))
            sums = tuple(map(sum, zip(*deltas))) if deltas else (F(0),) * len(METRICS)
            choices.append((len(deltas), sums))
        panels.append((day, choices))
    return changes, panels


def bounds(panels, index):
    totals, empty = run.limits([
        [(n, v[index]) for n, v in scene] for _, scene in panels
    ])
    counts = sorted(n for n in totals if n)
    if not counts:
        return None, None, counts, empty
    low = min(F(totals[n][0], n) for n in counts)
    high = max(F(totals[n][1], n) for n in counts)
    return low, high, counts, empty


def show(label, panels, names):
    readings = []
    for j, name in enumerate(names):
        a, b, counts, empty = bounds(panels, j)
        if not counts:
            print(label, name, "undefined", "empty", empty)
            return
        if not j:
            print(label, "counts", counts, "empty", empty)
        print(name, a, b, f"{100 * float(a):+.4f}", f"{100 * float(b):+.4f}")
        readings.append((a, b))
    for j in (1, 2):
        test = not empty and readings[0][0] > 0 and readings[j][1] < 0
        print(label, names[j], "sufficient", test)


if __name__ == "__main__":
    changes, panels = calculate(borders.scenes(*sys.argv[1:]))
    print("changed before or after vs zero, all views", sorted(changes.items()))
    show("all", panels, METRICS)
    for skip in sorted({run.group(day) for day, _ in panels}):
        reduced = [(d, s) for d, s in panels if run.group(d) != skip]
        show("omit " + skip, reduced, METRICS[:4])
