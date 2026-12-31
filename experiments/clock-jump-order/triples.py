"""T-5119. Rational replay of triples-plan.md. Python 3.11+, no inputs."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import ceil, floor

RATE = 9766
E = F(1, 256)
LINE = (0, 25, 75, 100)
# x, q, R, phase step and offset, H, 1/rho, J, delay, positive gap numerators
GRIDS = {
    "A": (LINE, -1, 1475, 4, 1, 32, 1024, F(3, 2), F(3, 4), (1, 4, 64, 256, 1024)),
    "B": (LINE, -1, 2675, 4, 3, 48, 2048, F(5, 4), F(5, 4), (1, 5, 96, 320, 896)),
    "C": (LINE, -1, 1825, 8, 3, 20, 512, F(3, 4), F(7, 8), (1, 6, 80, 288, 1280)),
    "D": ((0, 20, 60, 100), 1, 3125, 8, 5, 36, 1024, F(1), F(11, 8), (1, 7, 112, 352, 1152)),
}


@cache
def limits(x, q, H, rho, jump):
    times = tuple(q*F(RATE*i, 1500) for i in x)
    w = tuple(F(1, 2) + F(ceil(F(960*3*i, 8*1500)), 960)
              + F(ceil(960*rho*(H+F(i, 1500))), 960) + jump
              if i else F(1, 2) for i in x)
    return times, w, E+rho*(H+E/F(78125, 8))+jump


@cache
def fit(m, x, q, H, rho, jump, rule):
    t, w, h = limits(x, q, H, rho, jump)
    intervals = [(k-p-b, k-p+b) for k, p, b in zip(m, t, w)]
    pieces = []
    for subset in combinations(intervals, 3 if rule == "T7" else 4):
        lo = max(a for a, _ in subset)
        hi = min(b for _, b in subset)
        if lo < hi:
            pieces.append((lo, hi))
    if not pieces:
        return (), None, None
    return tuple(pieces), min(a for a, _ in pieces)-h, max(b for _, b in pieces)+h


def decide(m, v, x, q, H, rho, jump, rule, trusted=True):
    if len(m) != 4 or None in m or v is None:
        return 0, "missing", ()
    if (not trusted or q not in (-1, 1) or rule not in ("T7", "full")
            or any(t is None or t < 0 for t in (H, rho, jump))):
        return 0, "invalid", ()
    pieces, low, high = fit(m, x, q, H, rho, jump, rule)
    if not pieces:
        return 0, "empty", ()
    sign = -1 if v < low else 1 if v > high else 0
    return sign, "" if sign else "ambiguous", pieces


def controls():
    m = (0, -162, -488, -651)
    v = F(5, 32)
    assert decide(m, v, LINE, -1, 32, 0, 0, "full")[0] == -1
    assert decide(m, v, LINE, -1, 32, 0, 0, "T7")[1] == "ambiguous"
    for rule in ("T7", "full"):
        def trial(y=v, marks=m, **opts):
            args = dict(H=32, rho=0, jump=0, rule=rule)
            return decide(marks, y, LINE, -1, **(args | opts))
        for key in ("H", "rho", "jump"):
            for value in (None, -1):
                assert trial(**{key: value})[1] == "invalid"
        assert trial(trusted=False)[1] == "invalid"
        assert trial(None)[1] == trial(marks=m[:3])[1] == "missing"
        assert trial(marks=(0,)*4)[1] == "empty"
        _, low, high = fit(m, LINE, -1, 32, 0, 0, rule)
        assert trial(low)[1] == trial(high)[1] == "ambiguous"
        assert trial(low-E)[0] == -1 and trial(high+E)[0] == 1
        assert trial(v+19, tuple(k+19 for k in m))[:2] == trial()[:2]
    # The reference is suspect. Never intersect with its bin in all hypotheses.
    displaced = (900, *m[1:])
    assert decide(displaced, v, LINE, -1, 32, 0, 0, "T7")[0] == -1
    # Post-score example from B. A free direction can remove an axial decision.
    obs, movement = (0, -163, -487, -649), -F(157193529, 40001536)
    H, rho, jump = 48, F(1, 2048), F(5, 4)
    _, widths, h = limits(LINE, -1, H, rho, jump)
    assert decide(obs, movement, LINE, -1, H, rho, jump, "T7")[0] == -1
    R, cosine, phase = 2675, -F(124, 125), -3
    assert movement+h >= phase
    for i in (1, 2, 3):
        x = LINE[i]
        square = R*R+x*x+2*R*x*cosine
        low = R+(obs[i]-phase-widths[i])*F(1500, RATE)
        high = R+(obs[i]-phase+widths[i])*F(1500, RATE)
        assert 0 < low and low*low <= square < high*high


def inputs(fresh):
    yield "direct", (), None
    for i in range(4):
        yield "drop"+str(i), (), i
        yield "late"+str(i), (i,), None
    if fresh:
        for i, j in combinations(range(4), 2):
            yield f"late{i}{j}", (i, j), None


def schedules(q, denom, J, k):
    yield "sync", F(0), F(0), F(0), None
    rates = (-F(1, denom), F(1, denom))
    cuts = (q*F(RATE, 30), -k*E, k*E)
    for r, u, a, c in product(rates, rates, (-J, J), cuts):
        yield "reset", r, u, a, c


def run(grid, x, q, R, stride, offset, H, denom, J, delay, sizes):
    times = tuple(F(RATE*(abs(-q*R-i)-R), 1500) for i in x)
    assert times == limits(x, q, H, F(1, denom), J)[0]
    phases = [F(stride*i+offset, 8*stride) for i in range(-4, 4)]
    gaps = [F(0)]+[k*E*sign for k in sizes for sign in (-1, 1)]
    fresh = grid in ("C", "D")
    factor = 1 if fresh else 16
    totals, maximum, examples = {}, {}, {}
    for arm, r, u, a, cut in schedules(q, denom, J, sizes[1]):
        def read(p, rate):
            change = 0 if cut is None else int(p >= cut)-int(0 >= cut)
            return p+rate*(H+p/RATE)+a*change
        movements = [(d, read(d, u)) for d in gaps]
        assert all(isinstance(dv, F) for _, dv in movements)
        for case, late, drop in inputs(fresh):
            values = [read(t+delay if i in late else t, b)
                      for i, (t, b) in enumerate(zip(times, (0, r, -r, r)))]
            rows = {rule: [0]*11 for rule in ("full", "T7")}
            for s in phases:
                marks = tuple(None if i == drop else floor(s+v+F(1, 2))
                              for i, v in enumerate(values))
                for d, dv in movements:
                    v = s+dv
                    for rule, row in rows.items():
                        call, reason, pieces = decide(marks, v, x, q, H, abs(r), abs(a), rule)
                        lost = drop is None and not any(l <= s < h for l, h in pieces)
                        wrong = bool(call and call*d <= 0)
                        if rule == "full":
                            baseline, veto = call, reason
                        else:
                            assert not (call and baseline and call != baseline)
                        flags = (1, bool(call), reason == "missing", reason == "empty",
                                 reason == "ambiguous", wrong, bool(call and abs(d) <= E),
                                 lost, baseline*d > 0 and not call,
                                 bool(baseline and baseline*d <= 0 and not call),
                                 bool(call and veto == "empty"))
                        for i, flag in enumerate(flags):
                            row[i] += flag
                        if wrong and rule == "T7":
                            examples.setdefault((grid, arm), (case, s, r, u, a, cut, d, marks, v, call))
            for rule, row in rows.items():
                key = arm, case, rule
                assert row[0] == 88 == sum(row[1:5])
                current = totals.setdefault(key, [0]*11)
                for i, value in enumerate(row):
                    current[i] += factor*value
                size = (row[5], row[1]) if fresh else (0, 0)
                maximum[key] = max(maximum.get(key, (0, 0)), size)
    for key, row in sorted(totals.items()):
        print("ROW", grid, *key, *row, *maximum[key])
    for key, value in examples.items():
        print("EXAMPLE", *key, *value)


if __name__ == "__main__":
    controls()
    for grid, spec in GRIDS.items():
        run(grid, *spec)
