"""Optional stronger assumptions for a lower bound on all omissions."""

import csv
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quiet import HERE, PAIRS, Params, hull, outer, pair, words, common, MIC

C, V, W, U, A = 1450, 10, 6, 1600, 20
B = Q(423, 1000)
assert B * B >= 1 - Q(C * C, U * U)
phones = (1, 2, 4)


def violates(t, z, letters, P):
    for i, j, k in combinations(range(8), 3):
        if not letters[i] == letters[j] == letters[k]:
            continue
        u = Q(z[j] - z[i], z[k] - z[i])
        v = 1 - u
        d = t[j][0] - v * t[i][1] - u * t[k][1]
        if d <= 0:
            continue
        L = (z[k] - z[i]) * P
        g = t[k][1] - t[i][0]
        drift = 2 * u * v * V * L + W * (
            v * (t[j][1] - t[i][0]) + u * (t[k][1] - t[j][0])
        )
        if (C - W) * d > u * v * A * (L * L + g * g) / (2 * MIC) + B * drift:
            return True
    return False


def fits(z, t, p, bits):
    lo, hi = 0, MIC
    for i, j in PAIRS:
        a, b = pair(t, p, i, j, bits[i], bits[j])
        lo = max(lo, a / (z[j] - z[i]))
        hi = min(hi, b / (z[j] - z[i]))
    return lo <= hi


def count(peaks=True):
    p = Params()
    t = hull(p)
    bounds, edges = outer(t, p, phones)
    choices = {h: [t[h][6]] for h in (1, 2)}
    if peaks:
        with (HERE / "seventh.tsv").open() as f:
            choices = {1: [], 2: []}
            for h, l, u in list(csv.reader(f, delimiter="\t"))[1:]:
                choices[int(h)].append((int(l) - p.e, int(u) + p.e))
    stages = [0] * 6
    survivors = []
    for slots in combinations(range(1, 22), 7):
        z = (0,) + slots
        stages[0] += 1
        lo, hi = 0, MIC
        for (i, j), (a, b) in bounds.items():
            step = z[j] - z[i]
            lo = max(lo, a / step)
            hi = min(hi, b / step)
            if lo > hi:
                break
        if lo > hi:
            continue
        stages[1] += 1
        groups = [words(z, edges[h], (lo, hi)) for h in phones]
        if not common(groups):
            continue
        stages[2] += 1
        if any(
            all(violates(t[h], z, b, r) for b, _, r in group)
            for h, group in zip(phones, groups)
        ):
            continue
        stages[3] += 1
        possible = []
        for h, group in zip((1, 2), groups):
            ok = []
            for span in choices[h]:
                fixed = t[h].copy()
                fixed[6] = span
                for bits, _, _ in group:
                    if fits(z, fixed, p, bits):
                        ok.append((bits[6], span))
            possible.append(ok)
        if not all(possible):
            continue
        stages[4] += 1
        left, right = possible
        if all(x == y for x, _ in left for y, _ in right):
            gap = min(l for _, (l, _) in right) - max(u for _, (_, u) in left)
            if gap * (C - W) > MIC:
                print("excluded", z, "requires at least", gap * (C - W), "micrometres")
                continue
        stages[5] += 1
        survivors.append(z)
    print("separate peaks" if peaks else "filled intervals", stages)
    return stages, survivors


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    stages, _ = count()
    assert stages == [116280, 36, 8, 4, 3, 0]
    stages, left = count(False)
    assert stages[-1] == 4 and min(z[-1] for z in left) == 17
