"""T-5119. Rational replay of faults-plan.md, Python 3.11+, no inputs."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labels import E, RATE, T, candidates, decide, reports

DESIGNS = (("A", 1475, 1, 32, 1024, 6, 3, 4, 64, 256, 1024),
           ("B", 2675, 3, 48, 2048, 5, 5, 5, 96, 320, 896))
MASKS = tuple(mask for mask in range(32) if mask.bit_count() <= 2)
INPUTS = ("direct", *("drop%d" % i for i in range(4)), *("late%d" % i for i in range(4)))
METHODS = ("T6", "full")


def flip(bits, mask):
    return tuple(b ^ (mask >> i & 1) for i, b in enumerate(bits))


@lru_cache(None)
def windows(m, labels, H, rho, J, method, trusted=True, indirect=False):
    if len(m) != 4 or None in m:
        return "missing", ()
    if indirect or any(a is None or a < 0 for a in (H, rho, J)):
        return "invalid", ()
    if method == "T6" and (not trusted or not labels or len(labels) != 5
                           or any(b not in (0, 1) for b in labels)):
        return "invalid", ()
    opts = candidates(m, H, rho, J, labels, 5 if method == "T6" else 4)
    return ("" if opts else "empty"), opts


def infer(m, v, labels, H, rho, J, method, **info):
    reason, opts = windows(m, labels, H, rho, J, method, **info)
    if reason or v is None:
        return 0, reason or "invalid", opts
    call = decide(opts, v)
    return call, "" if call else "ambiguous", opts


def controls():
    # Selected after scoring from A. Only receiver 25 m has a late pick.
    def scene(s, d, delay):
        m = tuple(floor(s+t+(delay if i == 1 else 0)+F(1, 2)) for i, t in enumerate(T))
        return m, s+d
    pair = scene(-F(3, 32), F(1, 4), F(3, 4))
    assert pair == scene(F(13, 32), -F(1, 4), 0) == ((0, -162, -488, -651), F(5, 32))
    for rule in METHODS:
        assert infer(*pair, (0,)*5, 32, 0, 0, rule)[0] == -1
    for z in product((0, 1), repeat=5):
        alts = [flip(z, mask) for mask in MASKS]
        assert alts[:1] == [z] and all(h in alts for h in reports(z))
        # Up to two flips allow every possible relative padding pattern.
        assert len({tuple(b ^ h[0] for b in h[1:]) for h in alts}) == 16
    m, z, rho = (0, -163, -488, -651), (0,)*5, F(1, 1024)
    for rule in METHODS:
        def check(marks=m, v=4, bits=z, H=24, r=rho, J=2, **info):
            return infer(marks, v, bits, H, r, J, rule, **info)
        assert check()[0] == 1
        assert check(indirect=True)[1] == check(v=None)[1] == "invalid"
        for field in ("H", "r", "J"):
            for bad in (None, -1):
                assert check(**{field: bad})[1] == "invalid"
        assert check((0,)*4)[1] == "empty"
        assert check((None, *m[1:]))[1] == "missing"
        if rule == "T6":
            assert check(trusted=False)[1] == check(bits=(0,)*4+(2,))[1] == "invalid"
        opts = check()[2]
        for edge in (min(h[0] for h in opts), max(h[1] for h in opts)):
            assert check(v=edge)[1] == "ambiguous"
        # Earlier and later gaps from labels-plan.md have identical observations.
        assert check(v=-F(29063619, 40001536))[1] == "ambiguous"


def scores(name, R, offset, H, den, jump, delay, k, small, medium, far):
    assert T == tuple(F(RATE*(abs(R-x)-R), 1500) for x in (0, 25, 75, 100))
    signs = (-1, 1)
    phases = [F(4*i+offset, 32) for i in range(-4, 4)]
    gaps = [0]+[j*n for n in (1, k, small, medium, far) for j in signs]
    clocks = [(0, 0, 0, None)] + list(product(
        (-F(1, den), F(1, den)), (-F(1, den), F(1, den)),
        (-F(jump, 4), F(jump, 4)), (-F(RATE, 30), -k*E, k*E)))
    counts = defaultdict(lambda: [0]*11)
    worst = {}
    for s, (r, u, a, cut), condition in product(phases, clocks, INPUTS):
        arm = "reset" if a else "sync"
        rho, J = abs(r), abs(a)

        def z(t):
            return int(cut is not None and t >= cut)

        def y(t, b):
            return s + t + b*(H + t/RATE) + a*(z(t)-z(0))

        times = tuple(t + (F(delay, 4) if condition == f"late{i}" else 0)
                      for i, t in enumerate(T))
        drop = int(condition[-1]) if condition.startswith("drop") else None
        m = tuple(None if i == drop else floor(y(t, b)+F(1, 2))
                  for i, (t, b) in enumerate(zip(times, (0, r, -r, r))))
        acoustic = tuple(z(t) for t in times)
        for g in gaps:
            d = g*E
            v = y(d, u)
            required = drop is not None or abs(g) <= 1
            for mask in MASKS:
                bits = flip(acoustic+(z(d),), mask)
                report = tuple(None if i == drop else b for i, b in enumerate(bits))
                calls = []
                for method in METHODS:
                    call, reason, opts = infer(m, v, report, H, rho, J, method)
                    calls.append(call)
                    lost = drop is None and not any(l <= s < h for _, _, l, h in opts)
                    wrong = bool(call and call*g <= 0)
                    protected = bool(call and abs(g) <= 1)
                    assert not (drop is not None and reason != "missing")
                    row = counts[arm, condition, mask, method]
                    values = (1, bool(call), reason == "missing", reason == "empty",
                              reason == "ambiguous", wrong, protected, lost,
                              required, bool(call and required))
                    for j, value in enumerate(values):
                        row[j] += value
                    if wrong:
                        row[10] = max(row[10], abs(g))
                        key = method, condition[:4], mask.bit_count()
                        if key not in worst or abs(g) > abs(worst[key][0]):
                            worst[key] = g, s, r, u, a, cut, mask, m, report, v, call
                if condition == "direct" and mask.bit_count() <= 1:
                    assert not calls[1] or calls[0] == calls[1]
    for key, row in sorted(counts.items()):
        assert row[0] == sum(row[1:5])
        if key[1] == "direct" and key[2].bit_count() < 2:
            assert not any(row[5:8])
        print("ROW", name, *key, *row)
    for arm, n in product(("sync", "reset"), (0, 1)):
        group = [counts[arm, "direct", mask, "T6"] for mask in MASKS if mask.bit_count() == n]
        assert 10*sum(row[1] for row in group) >= sum(row[0] for row in group)
    for key, case in sorted(worst.items()):
        print("EXAMPLE", name, *key, *case)


if __name__ == "__main__":
    controls()
    for grid in DESIGNS:
        scores(*grid)
