"""T-2695 synthetic selection audit. Python 3.11+, no files or network."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, prod, sin, tau


def depth(t):
    return 30-sin(tau*((t-30) % 120)/120)


def history(t, segment, listener, outside):
    left, right = segment
    if left > t-120 or right < t+30:
        return None
    # A one-second coda ending at the left boundary is already over.
    if any(t-61 < r < t for r in listener) or any(t-31 < r < t for r in outside):
        return None
    previous = [r for r in listener if left <= r < t]
    ascent_age = (t-30) % 120
    if not previous or t-ascent_age < left:
        return None
    count = sum(t-120 <= r < t-60 for r in listener)
    return depth(t), (depth(t)-depth(t-10))/10, ascent_age, t-max(previous), count


def matches(a, b):
    return a is not None and b is not None and all(
        abs(x-y) <= tol for x, y, tol in zip(a, b, (5, .10, 60, 10, 0)))


def select(grid, cue, listener):
    # grid has only the design's coverage mask. It contains every eligible
    # grid second before using any events or matching variables.
    histories = {t: history(t, seg, listener, [cue]) for t, seg in grid.items()}
    if histories[cue] is None:
        return "real", None

    def control(anchor, reserved):
        for t in reversed(grid):
            if t > anchor-120 or t in listener or t == cue:
                continue
            if any(abs(t-r) < 120 for r in reserved):
                continue
            if matches(histories[anchor], histories[t]):
                return t
        return None

    real = control(cue, [])
    if real is None:
        return "control", None
    for delta in range(120, 601, 120):
        shifted = cue-delta
        if shifted in listener or abs(shifted-real) < 120:
            continue
        if not matches(histories[cue], histories.get(shifted)):
            continue
        earlier = control(shifted, [cue, real])
        if earlier is not None:
            return "kept", (cue, real, shifted, earlier)
    return "shift", None


def stop(r, s, x=31, y=31):
    """First restart times r,s and first competing arrivals x,y. 31 means absent."""
    t = min(30, r, s, x, y)
    if t == x or t == y:
        return (0, 0, t)
    return (int(t == r), int(t == s), t)


def observe(times, listener, outside):
    def first(t, seq):
        return min((r-t for r in seq if t < r <= t+30), default=31)

    def pair(a, b):
        return stop(first(a, listener), first(b, listener),
                    first(a, outside), first(b, outside))
    return pair(*times[:2]), pair(*times[2:])


def distribution(p, jitter):
    if jitter:
        return {31: 1-p, 14: p/2, 16: p/2}
    return {31: 1-p, 15: p}


def histories(separate, p, jitter):
    q = [240 + (240 if separate else 120)*i for i in range(4)]
    segments = [(t-120, t+30) for t in q] if separate else [(120, 630)]
    grid = {t: (a, b) for a, b in segments for t in range(a+120, b-30+1)}
    slots = sorted({s for t in q for s in (t-105, t+15)})
    dist = distribution(p, jitter)
    stages, law = Counter(), Counter()
    for draws in product(dist, repeat=len(slots)):
        weight = prod(dist[d] for d in draws)
        listener = [t+d-15 for t, d in zip(slots, draws) if d < 31]
        status, times = select(grid, q[-1], listener)
        stages[status] += weight
        # Independent eligibility check, after the full matching pass.
        assert bool(times) == all(any(abs(r-(t-105)) <= 1 for r in listener) for t in q)
        if times:
            assert times == tuple(reversed(q))
            law[observe(times, listener, [q[-1]])] += weight
    assert sum(stages.values()) == 1 and stages["kept"] == p**4
    return stages, {key: mass/stages["kept"] for key, mass in law.items()}


def direct(p, jitter, adjacent):
    """Count again using only the analytically implied conditional slot laws."""
    free = distribution(p, jitter)
    certain = {14: F(1, 2), 16: F(1, 2)} if jitter else {15: F(1)}
    arms = [free] + [certain if adjacent else free]*3
    law = Counter()

    def pair(a, b):
        if a == b == 31:
            return (0, 0, 30)
        return int(a <= b), int(b <= a), min(a, b)

    for draws in product(*arms):
        weight = prod(dist[r] for dist, r in zip(arms, draws))
        law[pair(*draws[:2]), pair(*draws[2:])] += weight
    assert sum(law.values()) == 1
    return law


def summarize(law):
    def mean(fn):
        return sum(weight*fn(pair) for pair, weight in law.items())

    rates = []
    for j in (0, 1):
        print("    starts A/B, shared s, double credits",
              *(mean(lambda pair: pair[j][k]) for k in range(3)),
              mean(lambda pair: pair[j][0]*pair[j][1]))
        rates.extend(mean(lambda pair: F(pair[j][k], pair[j][2])) for k in (0, 1))
    a, b, c, d = rates
    print("    rates", *rates, "RR", a/b, "D S D-S", a-b, c-d, a-b-c+d)


def opposite():
    # Matched components: real starts with probability 1/2. All other
    # arms restart at 15. A bootstrap mean is zero only if every draw
    # has a real restart. Use 39/40 as the exact upper quantile.
    n = 24
    fail, absent, eligible = F(), F(), []
    for r in range(n+1):
        prob = F(comb(n, r), 2**n)
        if r == 0:
            absent += prob
            continue
        zeros = F(r, n)**n
        # Independently sum the empirical resampling count probabilities.
        below = sum(comb(n, k) * r**k * (n-r)**(n-k) for k in range(n))
        assert F(below, n**n) == 1-zeros
        if 1-zeros >= F(39, 40):
            eligible.append(r)
            fail += prob
    print("24 matched components, ideal bootstrap")
    print("  opposite at cue successes", min(eligible), "through", max(eligible))
    print("  opposite", fail, f"{float(fail):.9f}", "unscorable", absent)


def tests():
    assert stop(30, 31) == (1, 0, 30)
    assert stop(15, 15) == (1, 1, 15)
    assert stop(15, 15, 15) == (0, 0, 15)
    assert stop(15, 10, 31, 3) == (0, 0, 3)
    assert stop(31, 31) == (0, 0, 30)
    assert history(240, (120, 270), [F("179.5")], [600]) is None
    assert history(240, (120, 270), [135], [F("209.5")]) is None
    assert history(240, (120, 270), [179], [209]) is not None
    assert history(240, (121, 270), [135], [600]) is None
    t = (600, 480, 360, 240)
    grid = {j: (120, 630) for j in range(240, 601)}
    for on in (0, 1):
        listener = [135, 255, 375, 495] + [615]*on
        assert select(grid, 600, listener) == ("kept", t)
        assert observe(t, listener, [600]) == ((on, 1, 15), (1, 1, 15))
    print("Boundary and deterministic checks passed")


def main():
    tests()
    for p, jitter in [(F(1, 2), False), (F(1, 4), False), (F(3, 4), False), (F(1, 2), True)]:
        print("p", p, "jitter", jitter)
        for separate in (False, True):
            stages, law = histories(separate, p, jitter)
            assert law == direct(p, jitter, not separate)
            print(" ", "separated" if separate else "adjacent",
                  "failure real/control/shift, kept", *(stages[k] for k in ("real", "control", "shift", "kept")))
            summarize(law)
        # Redraw the four post-selection slots under their original independent law.
        oracle = Counter()
        d = distribution(p, jitter)
        for a, b, c, e in product(d, repeat=4):
            oracle[stop(a, b), stop(c, e)] += d[a]*d[b]*d[c]*d[e]
        assert oracle == law
        print("  independent redraw matches separated distribution")
    opposite()


if __name__ == "__main__":
    main()
