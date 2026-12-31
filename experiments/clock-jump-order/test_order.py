"""T-5119. Exact synthetic order test in one four-mark cell. No data files."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import floor

X = (0, 25, 75, 100)
MARKS = (0, -163, -489, -652)
E = F(1, 256)
HALF = F(1, 2)
MODES = ("common", "offset", "jump", "both")
DESIGNS = (
    ("primary", 1000, [F(i, 256) for i in (-127, -123, -119, -115)],
     (2, 64, 192, 512), (F(1, 16), HALF, F(3, 2))),
    ("sensitivity", 2125, [F(i, 512) for i in (-253, -245, -237, -229, -225)],
     (3, 32, 160, 768), (F(1, 8), F(3, 4), F(5, 4))),
)


def read_clock(t, step):
    return t + (step if E <= t < 4 else 0)


def pulse(radius, s, common=0, step=0):
    # The initial common shift is already included in the observed phase.
    zero = s - common
    arrivals = [F(9766 * (abs(radius-x) - radius), 1500) for x in X]
    return tuple(floor(zero + read_clock(t, step) + common + HALF) for t in arrivals)


def interval(m):
    if m is None or None in m or len(m) != 4:
        return None
    assert m == MARKS  # The proof is specific to this cell.
    w = [HALF + F(3*x, 8*1500) for x in X]
    # Reference lower bound and last-sensor upper bound by triangle inequality.
    L = -HALF
    U = m[3] + w[3] + F(9766*100, 1500)
    # Check that every phase in [L,U) works on the axis for all four sensors.
    for x, k, h in zip(X, m, w):
        delay = -F(9766*x, 1500)
        assert k-h <= L+delay < U+delay <= k+h
    return L, U


def order(window, v, B, J):
    if window is None or None in (v, B, J) or window[0] >= window[1]:
        return 0
    assert min(B, J) >= 0
    left, right = v-E-B-J, v+E+B+J
    if right < window[0]:
        return -1
    if left > window[1]:
        return 1
    return 0


def gates():
    old = [F(i, 64) for i in range(-31, -27)] + [F(i, 128) for i in range(-63, -54, 2)]
    assert [pulse(1000, s) for s in old] == [MARKS]*8 + [(0, -163, -489, -651)]
    assert pulse(2125, -F(13, 30)) == pulse(2125, old[-1])
    phases = set(old)
    for _, radius, new, *_ in DESIGNS:
        for s in new:
            assert s not in phases and pulse(radius, s) == MARKS
            phases.add(s)
    window = interval(MARKS)
    L, U = window
    assert L == -HALF and U == -F(49, 120)
    assert not order(interval((0, -163, None, -652)), 2, 0, 0)
    assert not order((L, L), 2, 0, 0)
    assert not order(window, None, 0, 0)
    assert not order(window, -2, None, 0) and not order(window, 2, 0, None)
    print("Original gate failed as expected. Replacement phases passed.", MARKS, str(L), str(U))


def score(name, radius, phases, sizes, magnitudes):
    gaps = [0] + [sign * n * E for n in (1, *sizes) for sign in (-1, 1)]
    window = interval(MARKS)
    L, U = window
    print(name, "mode rule N D refused E protected E/N E/D collisions worst_abs_wrong_gap")
    for mode in MODES:
        readings = defaultdict(set)
        stats = [Counter(), Counter()]
        for s, d, magnitude, sign in product(phases, gaps, magnitudes, (-1, 1)):
            a = sign * magnitude
            common = a if mode == "common" else 0
            b = a if mode in ("offset", "both") else 0
            step = a if mode in ("jump", "both") else 0
            m = pulse(radius, s, common, step)
            assert m == MARKS and L <= s < U
            assert all(read_clock(t, step) == t for t in (-1024, 0, 4, 1024))
            v = s-common + read_clock(d, step) + common + b
            if abs(d) > E:
                readings[s, a, m, v].add(d)
            for i, (B, J) in enumerate(((0, 0), (abs(b), abs(step)))):
                decision = order(window, v, B, J)
                margin = E+B+J
                assert order(window, L-margin, B, J) == order(window, U+margin, B, J) == 0
                t = stats[i]
                t["N"] += 1
                if decision:
                    t["D"] += 1
                    t["protected"] += abs(d) <= E
                    if decision*d <= 0:
                        t["errors"] += 1
                        t["worst"] = max(t["worst"], abs(d))
            if mode == "jump" and E <= d < 4 and a < 0:
                threshold = s + d + E - L
                assert (order(window, v, 0, 0) < 0) == (-a > threshold)
                assert order(window, s+d-threshold, 0, 0) == 0

        pairs = {k: ds for k, ds in readings.items() if min(ds) < 0 < max(ds)}
        for rule, t in zip(("T3", "T4"), stats):
            n, D, err = t["N"], t["D"], t["errors"]
            assert D > 0
            print(name, mode, rule, n, D, n-D, err, t["protected"],
                  f"{err}/{n}", f"{err}/{D}", len(pairs), t["worst"] if err else "-")
            if rule == "T4" or mode == "common":
                assert not err and not t["protected"]
        if mode == "jump":
            for (s, a, _, v), ds in pairs.items():
                print("shared collision: s, a, v, gaps", s, a, v, min(ds), max(ds))


if __name__ == "__main__":
    gates()
    for design in DESIGNS:
        score(*design)
