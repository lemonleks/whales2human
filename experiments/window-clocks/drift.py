"""Reconstruct the drift and joint checks. No fitting to the S19A onsets."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
import joint
import verify
from supplement import clip
from verify import MS, U
from windows import CENTRAL, PHOTO, Q, RATE, RUN, TICK, bound

R = F(1, 5)


def limits(strips, x, rate=Q):
    lo = max(a - rate*abs(x-y) for y, a, b in strips)
    hi = min(b + rate*abs(x-y) for y, a, b in strips)
    if lo > hi:
        raise ValueError("Inconsistent train constraints")
    return x+lo, x+hi


def threshold(strips, x, target, above):
    """Least rate for f(x) >= target (above) or f(x) <= target (below)."""
    slopes = [(F(0), 0)]
    for i, (y, a, b) in enumerate(strips):
        gap = target-x-b if above else x+a-target
        if gap > 0:
            if x == y:
                raise ValueError("Query blocked at its own anchor")
            slopes.append((gap/abs(x-y), i))
    rate, active = max(slopes)
    assert rate < 1

    def possible(e):
        l, h = limits(strips, x, e)
        return h >= target if above else l <= target

    assert possible(rate) and possible(rate+F(1, 10**12))
    if rate:
        assert not possible(rate-min(rate, F(1, 10**12)))
        assert limits(strips, x, rate)[int(above)] == target
    assert possible(Q) == (rate <= Q)
    return f"{float(rate*10**6):.6f}@{active}"


def march(pairs, readings, w, p):
    pairs = [(F(x, U), F(t, U)) for x, t in pairs]
    strips = [(F(0), *map(F, CENTRAL))] + [(x, t-x-R, t-x+R) for x, t in pairs]
    assert len(pairs) == 432 and all(lo <= RUN <= hi for x, lo, hi in strips)
    for x, lo, hi in strips:
        left, right = limits(strips, x)
        assert x+lo <= left <= right <= x+hi
    a, b = w
    L = bound(p, w)
    assert L is not None
    print("  anchors", len(pairs), "L s", f"{float(L):.9f}")
    print("  A bracket distances s", float(a-max(t for _, t in pairs if t < a)),
          float(min(t for _, t in pairs if t > b)-b))
    # Original affine comparator, with both the initial range and the rate limit.
    poly = [(F(c), q) for c, q in [(CENTRAL[0], RATE[0]), (CENTRAL[1], RATE[0]),
                                  (CENTRAL[1], RATE[1]), (CENTRAL[0], RATE[1])]]
    for x, t in pairs:
        for sign in (-1, 1):
            poly = clip(poly, lambda v: R+sign*(v[0]+v[1]*x-t))
    assert len(poly) == 9
    for guard in (0, TICK):
        l, r = a-guard, b+guard
        u, v = l-PHOTO, r-PHOTO
        f, g = limits(strips, u)[0], limits(strips, v)[0]
        margins = [u+RUN-r, limits(strips, u, 0)[0]-r, min(c+q*u for c, q in poly)-r, f-r]
        assert l <= f <= r <= g  # same lower map, not a pointwise change of map
        print("  guard ms", int(guard*1000), "signed margins ms (O / fixed / affine / varying)",
              *(f"{float(x*1000):.6f}" for x in margins))
        print("    max overlap ms", f"{float(1000*(r-f)):.6f}",
              "threshold ppm@anchor", threshold(strips, u, r, False))
    for name, offset, pad in (("photo", PHOTO, 0), ("train", RUN, R)):
        selected = [x for x in (F(y, U) for y in readings) if a-pad <= x+offset <= b+pad]
        print(" ", name, "marks", len(selected))
        counts = [0, 0]
        fixed = [0, 0]
        for i, x in enumerate(selected, 1):
            tests = [(x+TICK, a-TICK+L, True), (x-TICK, b+TICK-L, False)]
            for j, (q, t, above) in enumerate(tests):
                low, high = limits(strips, q)
                counts[j] += high >= t if above else low <= t
                fixed[j] += q+RUN >= t if above else q+RUN <= t
            print("    mark", i, "A / B threshold ppm@anchor",
                  *(threshold(strips, *test) for test in tests))
        print("    possible A / B at O", *fixed, "varying", *counts)


def main(source, clicks, folder, details=False):
    gaps, codes, records = verify.lists(source, clicks)
    p = [inputs.pressure(folder, t) for t in inputs.PRESSURE]
    for tag, first, second, center, expected, nc in [
            ("061", "b", "c", verify.C, 333, 0), ("119", "a", "b", 1870170*MS, 398, 71),
            ("090", "a", "b", 1449720*MS, 406, 173)]:
        print(tag)
        y = records[tag+second]
        trains = verify.trains([] if nc else gaps, records[tag+first], y, center)
        assert len(trains) == expected
        pairs = sorted({(x, t) for a, b in trains for t, x in zip(a, b)})
        if not nc:
            march(pairs, y, tuple(F(z, U) for z in gaps[8]), p)
            continue
        a, b = codes["sw"+tag+first], codes["sw"+tag+second]
        edges = [(i, j) for i, (g, _) in enumerate(a) for j, (h, _) in enumerate(b)
                 if len(g) == len(h) and max(abs(l-r) for l, r in zip(g, h)) <= 2*MS]
        calls = sorted((b[j][1], a[i][1]) for i, j in verify.unique(edges))
        assert len(calls) == nc
        joint.transfer(pairs, calls, center, details)


if __name__ == "__main__":
    main(*sys.argv[1:4], details=sys.argv[4:] == ["--details"])
