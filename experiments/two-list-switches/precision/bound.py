"""Finite-list estimation limits for the synthetic T-4005 examples."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil

N = 50000
DEPTHS = (6, 8, 9)
SCALE = 10**24


@dataclass(frozen=True)
class Law:
    k: F
    t: F

    def switching(self):
        l, r, u = 3*(1+self.t)/8, 3*(1-self.t)/8, F(1, 4)
        p = u/(u+l*r)
        assert min(1-p, p*l, p*r, p*u) > 0
        assert p*l*p*r == p*u*(1-p)
        c = (1-self.k)*p/(2*(self.k+(1-self.k)*p))
        assert 0 < c < 1 and -1 < self.k < 0
        return c

    @property
    def scale(self):
        return 8*self.k.denominator*self.t.denominator**2

    def start(self):
        d = abs(self.k*self.t)
        return ((-d.numerator, d.denominator), (0, 1),
                (d.numerator, d.denominator))

    def extend(self, history, x):
        # A contrast s/r updates as k(d+t²x)/(1+dx). Keep the common
        # likelihood factors. With a zero start, r/scale**length is
        # the stationary mass of this history. Reverse the endpoints
        # as k < 0 makes the update decreasing.
        a = self.k.numerator
        b = self.k.denominator
        c = self.t.numerator**2
        e = self.t.denominator**2
        f = 2 if not x else 3
        return tuple((f*a*(s*e+r*c*x), f*b*e*(r+s*x))
                     for s, r in reversed(history))


def cases():
    for t in (F(1, 3), F(1, 6)):
        base = Law(F(-1, 5), t)
        same_pairs = Law(F(-49, 125), 5*t/7)
        same_rows = Law(F(-2, 5), t)
        assert base.k*base.t**2 == same_pairs.k*same_pairs.t**2
        yield "same pairs", base, same_pairs
        yield "same rows", base, same_rows


def divergence(lo, hi, left, right):
    """Conditional KL upper bound valid in either direction."""
    amplitude = max(-lo, hi, -left, right)
    span = max(right-lo, hi-left)
    assert 0 <= span and 0 <= amplitude < 1
    return 3*span**2/(8*(1-amplitude**2))


def rates(a, b):
    """Return upper bounds for complete prefixes and unknown-past suffixes."""
    levels = range(max(DEPTHS)+1)
    weights = [(a.scale**i, b.scale**i) for i in levels]
    mass = [[0, 0] for _ in levels]
    early = [[0, 0] for _ in levels]
    tail = [[0, 0] for _ in levels]

    def walk(i, h, g):
        p = F(*h[1])
        q = F(*g[1])
        exact = divergence(p, p, q, q)
        if i in DEPTHS:
            low, high = F(*h[0]), F(*h[2])
            left, right = F(*g[0]), F(*g[2])
            assert low <= p <= high and left <= q <= right
            envelope = divergence(low, high, left, right)
            assert envelope >= exact
        for j, count in enumerate((h[1][1], g[1][1])):
            mass[i][j] += count
            weight = F(SCALE*count, weights[i][j])
            early[i][j] += ceil(weight*exact)
            if i in DEPTHS:
                tail[i][j] += ceil(weight*envelope)
        if i < max(DEPTHS):
            for x in (-1, 0, 1):
                walk(i+1, a.extend(h, x), b.extend(g, x))

    walk(0, a.start(), b.start())
    assert list(map(tuple, mass)) == weights
    for d in DEPTHS:
        yield d, [(F(sum(row[j] for row in early[:d]), SCALE),
                   F(tail[d][j], SCALE)) for j in (0, 1)]


def log_lower(x):
    """Lower bound by positive terms after reducing to [1,2]."""
    def series(v):
        y = (v-1)/(v+1)
        return 2*sum(y**j/j for j in range(1, 26, 2))
    k = 0
    while x > 2:
        k += 1
        x /= 2
    assert 1 <= x <= 2
    return k*series(F(2)) + series(x)


def requirement(success):
    return (2*success-1)*log_lower(success/(1-success))


def ceiling(bound):
    """Round the upper bound on the smaller success probability outwards."""
    lo, hi = 5000, 10000
    while hi-lo > 1:
        mid = (lo+hi)//2
        if requirement(F(mid, 10000)) > bound:
            hi = mid
        else:
            lo = mid
    return hi


def upper(x, decimals):
    u = 10**decimals
    y = ceil(u*x)
    return f"{y//u}.{y%u:0{decimals}d}"


def main():
    goal = requirement(F(4, 5))
    assert goal > F(8317766166, 10**10)
    print("All examples synthetic. Required KL > 0.8317766166 nats each way.")
    for name, a, b in cases():
        p, q = a.switching(), b.switching()
        assert q-p > F(1, 5)
        print("\n"+name, "t", a.t, "versus", b.t, "switch fractions", p, q)
        for d, oriented in rates(a, b):
            limits = [first+(N-d)*rate for first, rate in oriented]
            need = max(d+ceil((goal-first)/rate) for first, rate in oriented)
            print("depth", d, "KL ceilings at", N, *(upper(v, 10) for v in limits),
                  "necessary n", need)
            if d == 8:
                print("per state, KL ceiling, success ceiling, excludes .80")
                for m in ((0, 25, 100, 400, 1600) if a.t != b.t else (0,)):
                    bound = min(limits) + 2*m*divergence(a.t, a.t, b.t, b.t)
                    print(m if a.t != b.t else "known",
                          upper(bound, 10), upper(F(ceiling(bound), 10000), 4),
                          "yes" if bound < goal else "inconclusive")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep the checks.")
    main()
