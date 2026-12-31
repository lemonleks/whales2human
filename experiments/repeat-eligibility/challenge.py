"""Post-score influence checks. See challenge.md. Uses the primary screen and fits."""
import runpy
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("score.py")))
P = audit["P"]


def panel(tags, shift=0, last_only=False):
    groups = {}
    for group, (left, right) in P["LATE"].items():
        delta = 0 if last_only and group != "259" else round(10 * shift)
        other = replace(tags[right], t=tags[right].t + delta)
        shifted = {left: tags[left], right: other}
        groups[group] = [r for a, b in ((left, right), (right, left))
                         for r in audit["screen"](a, b, shifted, Counter())[0]]
    return groups


def gains(groups):
    results = []
    for g, test in groups.items():
        train = [r for h in groups if h != g for r in groups[h]]
        x, y = (np.array([getattr(r, key) for r in test]) for key in ("x", "y"))
        c = P["forecast"](train, test, "both", "y")
        f = c + P["BETA"] * (x - P["logistic"](P["forecast"](train, test, "both", "x")))
        results.append([P["loss"](y, c).mean(), P["loss"](y, f).mean()])
    return np.array(results)


def compare(before, after):
    a, b = ({r.rb: r for r in rows} for rows in (before, after))
    shared = a.keys() & b.keys()
    lost, new = a.keys()-shared, b.keys()-shared
    assert all(a[i].y == b[i].y for i in shared)
    for selected in (False, True):
        def keep(rows, keys):
            return {i for i in keys if not selected or rows[i].y}

        k = keep(a, shared)
        print("returns" if selected else "targets",
              "lost/new/same B/changed A row/changed cue",
              len(keep(a, lost)), len(keep(b, new)), len(k),
              sum(a[i].ra != b[i].ra for i in k), sum(a[i].x != b[i].x for i in k))


def main(path):
    _, tags, _ = audit["read"](path)
    original = panel(tags)
    c, f = np.average(gains(original), weights=list(map(len, original.values())), axis=0)
    print("by minute C F G", audit["numbers"]([c, f, c-f]))
    for pair, rows in original.items():
        c, f = gains({k: v for k, v in original.items() if k != pair}).mean(axis=0)
        print("remove and refit", pair, "C F G", audit["numbers"]([c, f, c-f]))
        returns = [r for r in rows if r.y]
        same = 0
        for r in returns:
            b = tags[r.b]
            i, = np.flatnonzero(b.row == r.rb)
            steps = np.diff(b.z[i-5:i+1])
            same += int(all(steps > 0) or all(steps < 0))
        print(pair, "same vertical sign", same, "of", len(returns))
    shifts = [(False, d) for d in (-15, -1, 1, 15)] + [(True, d) for d in (5.9, 6, 6.1, 15)]
    for last_only, delta in shifts:
        current = panel(tags, delta, last_only)
        values = gains(current)
        print("259b" if last_only else "all right", delta, "G by pair and mean",
              audit["numbers"]([*(values[:, 0]-values[:, 1]), values[:, 0].mean()-values[:, 1].mean()]))
        if not last_only:
            compare(sum(original.values(), []), sum(current.values(), []))
        if (delta == 15 and not last_only) or (last_only and delta in (6, 6.1)):
            print("259 only")
            compare(original["259"], current["259"])
            before = {r.rb: r for r in original["259"] if r.y}
            after = {r.rb: r for r in current["259"] if r.y}
            for i in sorted(before.keys() & after.keys()):
                a, b = before[i], after[i]
                if a.x != b.x:
                    print("return", i, "A row/lag/cue before and after", a.ra, a.lag, a.x,
                          b.ra, b.lag, b.x)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
