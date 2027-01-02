"""Audit selection in #5445. Pass DATA as in ../level-motion/README.md."""
import sys
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "level-motion"))
import score as parent

RIVALS = ("C", "full", "half", "reversed")
EPS = 1e-10
# Scene, earlier chronological thinning -> count, published errors of E and C.
EXPECTED = {
    (3, False): (26, "3.258076", "3.220360"),
    (3, True): (8, "4.290441", "4.354760"),
    (8, False): (3, "2.535232", "2.987137"),
    (8, True): (1, "4.706536", "5.088805"),
}


class Window(NamedTuple):
    start: Fraction
    end: Fraction
    label: str
    gains: tuple


def cases(data, scene):
    rows = [r for b in ("Ali", "Daren") for r in parent.collect(scene, b, data)]
    for spaced in (False, True):
        group = [r for r in rows if not spaced or r.take]
        errors = parent.errors(group)
        observed = (len(group), parent.fmt(errors[0]), parent.fmt(errors[4]))
        if observed != EXPECTED[scene, spaced]:
            raise ValueError((scene, spaced, observed))
    return rows


def window(data, r, search):
    a = data[r.scene, "Daren" if r.name == "Ali" else "Ali"][0]
    b = data[r.scene, r.name][0]
    i, j = r.i - 1, r.j - 1  # Parent prints ranks from one.
    t = b[j][0]
    start = min(a[i-6][0], b[j-6][0], a[parent.past(a, a[i][0])][0],
                b[parent.past(b, t)][0])
    end = t + Fraction(650, 1000) if search else b[r.h-1][0]
    loss = abs(r.predictions[0] - r.target)
    gains = tuple(abs(r.predictions[k] - r.target) - loss for k in (4, 2, 3, 5))
    return Window(start, end, r.name + str(r.j), gains)


def largest(windows):
    """All largest sets, using only end and start times. Touching conflicts."""
    rows = sorted(windows, key=lambda w: w.end)
    ends = [w.end for w in rows]
    before = [bisect_left(ends, w.start) for w in rows]
    best = [0]
    for p in before:
        best.append(max(best[-1], 1 + best[p]))

    def trace(n):
        if n == 0:
            yield ()
            return
        if best[n] == best[n-1]:
            yield from trace(n-1)
        p = before[n-1]
        if best[n] == 1 + best[p]:
            for group in trace(p):
                yield group + (rows[n-1],)

    return list(trace(len(rows)))


def synthetic():
    # Two alternatives touch and have opposite gains. A third fits either.
    a, b, c = Window(0, 1, 'a', (-1,)), Window(1, 2, 'b', (1,)), Window(3, 4, 'c', (0,))
    assert set(largest([c, a, b])) == {(a, c), (b, c)}
    assert sorted(gain(s) for s in largest([a, b, c])) == [-.5, .5]
    assert largest([a, c, Window(0, 4, 'long', (9,))]) == [(a, c)]


def gain(group, k=0):
    return mean(w.gains[k] for w in group)


def summary(values):
    wins = sum(v > EPS for v in values)
    losses = sum(v < -EPS for v in values)
    return (f"{wins}/{len(values)-wins-losses}/{losses} "
            f"{min(values):+.9f} to {max(values):+.9f}")


def report(groups, witnesses):
    print("size", len(groups[0]), "sets", len(groups))
    by_ali = defaultdict(list)
    for g in groups:
        by_ali[sum(w.label.startswith("Ali") for w in g)].append(gain(g))
    for k, rival in enumerate(RIVALS):
        print(rival, summary([gain(g, k) for g in groups]))
    for n, values in sorted(by_ali.items()):
        print("Ali", n, "sets", len(values), "C", summary(values))
    if witnesses:
        for extreme in (min, max):
            group = extreme(groups, key=gain)
            print(extreme.__name__, *(w.label for w in group))


def omissions(rows, witnesses):
    full = min(map(gain, largest(rows))) > EPS
    changes, minima, maxima = 0, [], []
    for w in rows:
        groups = largest([x for x in rows if x != w])
        values = list(map(gain, groups))
        changes += (min(values) > EPS) != full
        minima.append(min(values))
        maxima.append(max(values))
        if witnesses:
            print("omit", w.label, "size", len(groups[0]), "sets", len(groups), summary(values))
    print("omission minima", summary(minima))
    print("omission maxima", summary(maxima))
    print("changed decisions", changes, "of", len(rows))


def main(root, witnesses):
    synthetic()
    data = parent.read(root)
    scored = {s: cases(data, s) for s in (3, 8)}
    print("Earlier full and spaced errors reproduced. Win/tie/loss, gain range (degrees).")
    for search in (True, False):
        sets = {}
        for scene, cases_here in scored.items():
            rows = [window(data, case, search) for case in cases_here]
            sets[scene] = largest(rows)
            print("search" if search else "target", "scene", scene)
            report(sets[scene], witnesses)
            if search and scene == 3:
                print("primary", "held" if min(map(gain, sets[3])) > EPS else "failed")
                omissions(rows, witnesses)
        for k, rival in enumerate(RIVALS):
            paired = [(gain(a, k) + gain(b, k))/2 for a, b in product(sets[3], sets[8])]
            print("equal scenes", rival, summary(paired))
        if search:
            # Post hoc interpretation of the planned equal-scene comparison.
            m3, m8 = (min(gain(g) for g in sets[i]) for i in (3, 8))
            if m3 < 0 < m8:
                print("scene 8 weight at zero worst gain", f"{-m3/(m8-m3):.9f}")
            print("equal windows C", summary([gain(a+b) for a, b in product(sets[3], sets[8])]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        synthetic()
        print("synthetic checks passed")
    else:
        main(Path(sys.argv[1]), "--witnesses" in sys.argv[2:])
