"""T-5119. One common step, one suspect pick. See midpoint-plan.md."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from triples import E, LINE, RATE, inputs, limits, schedules

K = F(RATE, 1500)
# R, phase offset, H, 1/rho, J, delay, positive gap numerators
GRIDS = {
    "E": (1625, 5, 28, 1024, F(3, 2), F(9, 8), (1, 8, 72, 304, 1024)),
    "F": (2875, 11, 44, 2048, F(5, 4), F(7, 8), (1, 9, 104, 336, 896)),
}


def ray(cells, direction):
    return (max(l-direction*x*K for x, l, u in cells),
            min(u-direction*x*K for x, l, u in cells))


def outer(cells):
    low = max(l-x*K for x, l, u in cells)
    high = min(u+x*K for x, l, u in cells)
    for (x, l, u), (y, a, b) in combinations(cells, 2):
        if max(l-b, a-u) >= K*(y-x):
            return None
        low = max(low, (y*l-x*b)/(y-x))
    # Close lower edges outward, sufficient for a strict decision.
    return (low, high) if low < high else None


@cache
def solve(m, H, rho, J, mode, rule):
    _, base, h = limits(LINE, -1, H, rho, 0)
    pad = J/2 if rule == "T8" else J
    cells = []
    for x, k, w in zip(LINE, m, base):
        radius = w+(pad if x or rule == "T8" else 0)
        cells.append((x, k-radius, k+radius))
    witness, pieces = False, []
    for triple in combinations(cells, 3):
        left, right = ray(triple, -1)
        if mode == "axis":
            if left < right:
                pieces.append((left, right))
            continue
        lo, hi = ray(triple, 1)
        witness |= left < right or lo < hi
        span = outer(triple)
        if span:
            pieces.append(span)
    if not pieces or (mode == "cert" and not witness):
        return tuple(pieces), None, None
    return tuple(pieces), min(l for l, _ in pieces)-h-pad, max(u for _, u in pieces)+h+pad


def infer(m, v, H, rho, J, mode, rule, trusted=True):
    if len(m) != 4 or None in m or v is None:
        return 0, "missing", ()
    if (not trusted or any(x is None or x < 0 for x in (H, rho, J))
            or rho >= RATE or rule not in ("T7", "T8") or mode not in ("axis", "cert")):
        return 0, "invalid", ()
    pieces, low, high = solve(m, H, rho, F(J), mode, rule)
    if low is None:
        return 0, "empty", pieces
    y = -1 if v < low else 1 if v > high else 0
    return y, "" if y else "ambiguous", pieces


def check():
    m = (0, -162, -488, -651)
    for mode in ("axis", "cert"):
        for rule in ("T7", "T8"):
            def trial(v=F(5, 32), marks=m, **opts):
                args = dict(H=32, rho=0, J=0)
                return infer(marks, v, mode=mode, rule=rule, **(args | opts))
            assert trial()[1] == "ambiguous"
            assert trial(None)[1] == trial(marks=m[1:])[1] == "missing"
            assert trial(trusted=False)[1] == "invalid"
            for key in ("H", "rho", "J"):
                for bad in (-1, None):
                    assert trial(**{key: bad})[1] == "invalid"
            assert trial(marks=(0, 800, 1600, 2400))[1] == "empty"
            _, lo, hi = solve(m, 32, 0, F(0), mode, rule)
            assert trial(lo)[1] == trial(hi)[1] == "ambiguous"
            assert trial(lo-E)[0] == -1 and trial(hi+E)[0] == 1


def run(grid, R, offset, H, den, jump, delay, sizes):
    direct = [F(RATE*(abs(R-x)-R), 1500) for x in LINE]
    gaps = [F(0)]+[n*sign*E for n in sizes for sign in (-1, 1)]
    counts = defaultdict(lambda: [0]*11)
    for arm, r, u, a, cut in schedules(-1, den, jump, sizes[1]):
        def z(p):
            return int(cut is not None and p >= cut)
        def shifted(p, b):
            return p+b*(H+p/RATE)+a*(z(p)-z(0))
        motion = [(d, shifted(d, u)) for d in gaps]
        for case, late, drop in inputs(True):
            picks = [shifted(t+delay if i in late else t, b)
                     for i, (t, b) in enumerate(zip(direct, (0, r, -r, r)))]
            for j in range(-4, 4):
                s = F(16*j+offset, 128)
                m = tuple(None if i == drop else floor(p+s+F(1, 2))
                          for i, p in enumerate(picks))
                mid = s+a*(F(1, 2)-z(0))
                for d, dv in motion:
                    for mode in ("axis", "cert"):
                        for rule, loc in (("T7", s), ("T8", mid)):
                            y, why, pieces = infer(m, s+dv, H, abs(r), abs(a), mode, rule)
                            if rule == "T7":
                                baseline = y
                            if not a:
                                assert y == baseline
                            lost = drop is None and not any(l <= loc < h for l, h in pieces)
                            wrong = bool(y and y*d <= 0)
                            row = counts[arm, case, mode, rule]
                            values = (1, bool(y), why == "missing", why == "empty",
                                      why == "ambiguous", wrong, bool(y and abs(d) <= E),
                                      lost, bool(y and not baseline),
                                      bool(baseline and not y), y*baseline < 0)
                            for i, value in enumerate(values):
                                row[i] += value
    for key, row in sorted(counts.items()):
        assert row[0] == sum(row[1:5]) == (88 if key[0] == "sync" else 2112)
        print("ROW", grid, *key, *row)


# Oblique follow-up. Count identical inputs from opposite physical orders.
CUTS = [sign*t for t in (F(1, 512), 64, 260, 460) for sign in (-1, 1)]
TICKS = 32
SCALE = TICKS*RATE
DEN = 2*300*SCALE**2


def reached(R, q, x, t):
    """Direct offset >= t, including negative offsets."""
    rhs = R+t/K
    return rhs <= 0 or R*R+2*R*x*q+x*x >= rhs**2


def observed(R, q, s, H, r, a, cut, delay, bad):
    marks = []
    for i, (x, b) in enumerate(zip(LINE, (0, r, -r, r))):
        extra = delay if bad == i else 0
        change = 0 if cut is None else reached(R, q, x, cut-extra)-(cut <= 0)
        origin = s+b*H+a*change
        slope = 1+b/RATE
        def at(k):
            return reached(R, q, x, (k-F(1, 2)-origin)/slope-extra)
        lo, hi = -1024, 1024
        assert at(lo) and not at(hi)
        while hi-lo > 1:
            k = (lo+hi)//2
            if at(k):
                lo = k
            else:
                hi = k
        marks.append(lo)
    return tuple(marks)


@cache
def line(x, tick, scale=SCALE):
    # Q(t,x,w) times 600*scale**2, with t=tick*RATE/scale.
    p = 1500*tick
    k = 300//x
    return 2*p*scale*k, (p*p-(x*scale)**2)*k


@lru_cache(maxsize=32768)
def region(sign, bins, bad, late):
    """Eliminate q using every lower/upper pair. Keep the open w interval."""
    low = [(DEN*(16*sign-1)//20, 0)]
    high = [(DEN*(16*sign+1)//20, 0)]
    for i, (x, k) in enumerate(zip(LINE[1:], bins), 1):
        if i == bad and not late:
            continue
        low.append(line(x, k-16-(128 if i == bad else 0)))
        high.append(line(x, k+16))
    return intersection(low, high)


def intersection(low, high):
    l, m, h, n = 0, 1, 1, 1000
    for p, r in low:
        for t, u in high:
            # (r-u)w < t-p with l/m < w < h/n.
            b, a = r-u, t-p
            if b > 0 and a*n < h*b:
                h, n = a, b
            elif b < 0 and (-a)*m > l*(-b):
                l, m = -a, -b
            elif not b and a <= 0:
                return None
            if l*n >= h*m:
                return None
    return (l, m, h, n), low, high


@lru_cache(maxsize=4096)
def ref_delay(mark, j, step, cut):
    # First possible delay in each clock segment. Include 4 and equality at cut.
    for after in (False, True):
        start = 32*mark-16-j-step*(after-(cut <= 0))
        tick = max(start, 0, 32*cut if after else 0)
        if tick <= 128 and tick < start+32 and (tick >= 32*cut) == after:
            return F(tick, 32)
    return None


@cache
def histories(marks, jump):
    """For each sign and promise keep the most favorable movement origin."""
    sign = 1 if marks[1] > 0 else -1
    assert all(sign*k > 90 for k in marks[1:])
    # Two or more nonreference picks are direct. The other band is impossible.
    best = {}
    J = int(32*jump)
    for step in sorted({-J, 0, J}):
        for cut in (CUTS if step else [64]):
            def delta(t):
                return step*((t >= cut)-(cut <= 0))
            rel = tuple(32*k-delta(sign*t) for k, t in zip(marks[1:], (130, 390, 520)))
            for j in range(-256, 257):
                bins = tuple(k-j for k in rel)
                direct = -16 <= j-32*marks[0] < 16
                for bad in range(4 if direct else 1):
                    box = region(sign, bins, bad, False)
                    if box is None:
                        continue
                    for late in (False, True):
                        if late:
                            if bad == 0 and ref_delay(marks[0], j, step, cut) is None:
                                continue
                            box = region(sign, bins, bad, True)
                            if box is None:
                                continue
                        for target in (-1, 1):
                            # All e < |d'| < 16 on one side of zero have the
                            # same step status as the corresponding unit gap.
                            k = j+delta(target)
                            key = target, late
                            if key not in best or target*(k-best[key][0]) < 0:
                                best[key] = k, j, step, cut, bad, bins
    return best


@cache
def verify_fit(marks, late, spec):
    k, j, step, cut, bad, bins = spec
    sign = 1 if marks[1] > 0 else -1
    (l, m, h, n), low, high = region(sign, bins, bad, late)
    w = (F(l, m)+F(h, n))/2
    R = 1/w
    q = (max(p+r*w for p, r in low)+min(p+r*w for p, r in high))/(2*DEN)
    assert R > 1000 and F(3, 4) < sign*q < F(17, 20)
    s, a = F(j, 32), F(step, 32)
    for i, (x, mark) in enumerate(zip(LINE, marks)):
        if i == bad and not late:
            continue
        def matches(extra):
            change = reached(R, q, x, cut-extra)-(cut <= 0)
            lo = mark-F(1, 2)-s-a*change-extra
            return reached(R, q, x, lo) and not reached(R, q, x, lo+1)
        if i != bad:
            assert matches(0)
        elif i == 0:
            assert matches(ref_delay(mark, j, step, cut))
        else:
            # Five translates of a unit bin cover the expanded window.
            assert any(matches(delay) for delay in range(5))


def collision(marks, v, target, jump, late):
    assert abs(v) < F(13, 2)  # all trial origins are within +/-9.5
    witness = histories(marks, jump).get((target, late))
    if witness is None:
        return False
    k, j, step, cut, *_ = witness
    d = v-F(k, 32)
    if target*d <= E:
        return False
    assert abs(d) < 16 and abs(step) <= 32*jump
    assert v == F(j, 32)+d+F(step, 32)*((d >= cut)-(cut <= 0))
    verify_fit(marks, late, witness)
    return True


def oblique_controls():
    # Illustration selected after the design. All four marks are direct.
    v = F(3190911, 8421376)
    d, s, r, c, a = -F(19, 16), F(5, 128), F(1, 1024), -F(1, 32), -F(3, 2)
    d2 = d-a/(1+r/RATE)
    assert d < c < 0 < d2
    for gap, phase, drift, cut in [(d, s, r, c), (v, F(0), F(0), -F(1, 512)),
                                    (d2, s, r, c)]:
        marks = observed(1625, F(4, 5), phase, 28, drift, a, cut, 0, -1)
        assert marks == (0, 131, 395, 528)
        assert phase+gap+drift*(28+gap/RATE)+a*((gap >= cut)-1) == v
    # Q at a cut is affine in 1/R. Check both ends, including the limit.
    assert ref_delay(1, 0, 32, F(1, 512)) == F(1, 512)
    assert ref_delay(4, -16, 0, 64) == 4
    assert ref_delay(0, 16, 0, 64) is None
    for sign in (-1, 1):
        for x, proxy in zip(LINE[1:], (130, 390, 520)):
            for cut in [*CUTS, -90, 90]:
                for delay in (0, 4):
                    t = (cut-delay)/K
                    for w in (0, F(1, 1000)):
                        edge = (t+(t*t-x*x)*w/2)/x
                        for q in (F(3, 4), F(17, 20)):
                            assert (q*sign >= edge) == (sign*proxy >= cut)


def oblique(grid, R, offset, H, den, jump, delay, sizes):
    gaps = [F(0)]+[n*sign*E for n in sizes for sign in (-1, 1)]
    for sign in (-1, 1):
        q = F(4*sign, 5)
        for bad in range(-1, 4):
            case = "direct" if bad < 0 else "late"+str(bad)
            counts = dict(sync=[0]*4, reset=[0]*4)
            for arm, r, u, a, cut in schedules(-1, den, jump, sizes[1]):
                for i in range(-4, 4):
                    s = F(16*i+offset, 128)
                    m = observed(R, q, s, H, r, a, cut, delay, bad)
                    for d in gaps:
                        row = counts[arm]
                        row[0] += 1
                        if abs(d) <= E:
                            row[1] += 1
                            continue
                        z = 0 if cut is None else (d >= cut)-(cut <= 0)
                        v = s+d+u*(H+d/RATE)+a*z
                        target = -1 if d > 0 else 1
                        broad, late = (collision(m, v, target, abs(a), law)
                                       for law in (False, True))
                        assert not late or broad
                        row[2] += broad
                        row[3] += late
            for arm, row in counts.items():
                n, p, a, l = row
                assert (n, p) == ((88, 24) if arm == "sync" else (2112, 576))
                assert 0 <= l <= a <= n-p
                print("W", grid, sign, arm, case, *row)


# Bounded-delay replay. Absolute midpoint coordinates in 1/960 sample.
LATE_GRIDS = {
    **{g: (F(4, 5), *spec) for g, spec in GRIDS.items()},
    "G": (F(3, 5), 1950, 7, 24, 1024, F(3, 2), F(5, 4), (1, 7, 88, 320, 960)),
    "H": (F(7, 10), 2375, 9, 40, 2048, F(5, 4), F(4), (1, 10, 112, 352, 1024)),
    "I": (F(13, 20), 1775, 1, 32, 1024, F(3, 2), F(1), (1, 6, 96, 312, 992)),
    "J": (F(9, 10), 2650, 13, 36, 2048, F(5, 4), F(4), (1, 11, 120, 344, 960)),
}


def even_centers(l, u):
    # l-2 < k < u+2, k even. The endpoints l,u are integer ticks.
    return l//2*2, (u+1)//2*2


def fits_block(cells, start, stop):
    # Test l-stop < t < u-start. With start <= stop this includes every
    # midpoint in the block. With the ends reversed it requires a common fit.
    l, u = cells[0]
    if not l < stop or not start < u:
        return False
    unit = 2*300*(960*RATE)**2
    low, high = [(-unit, 0)], [(unit, 0)]
    for x, (l, u) in zip(LINE[1:], cells[1:]):
        if l-stop >= u-start:
            return False
        # The distance threshold R+t/K is positive in this design.
        assert min(l-stop, u-start) > -960*RATE*1000//1500
        low.append(line(x, l-stop, 960*RATE))
        high.append(line(x, u-start, 960*RATE))
    return intersection(low, high) is not None


def cover(cells):
    spans, inside = [], False
    stack = [even_centers(*cells[0])]
    while stack:
        left, right = stack.pop()
        if not fits_block(cells, left-2, right+2):
            continue
        if fits_block(cells, right, left):
            inside = True
        elif left != right:
            mid = (left+right)//4*2
            stack.extend([(left, mid), (mid+2, right)])
            continue
        spans.append((left-1, right+1))
    return spans, inside


@cache
def late_fit(m, H, rho, jump, trusted=True):
    if not trusted or len(m) != 4 or None in m:
        return None
    if any(v is None or v < 0 for v in (H, rho, jump)) or rho >= RATE:
        return None
    _, widths, h = limits(LINE, -1, H, rho, 0)
    half = tuple(960*w+480*jump for w in widths)
    assert all(int(b) == b for b in half)
    pieces, witness = [], False
    for j in range(4):
        cells = []
        for i, (k, b) in enumerate(zip(m, half)):
            center = 960*k-1920*(i == j)
            width = int(b)+1920*(i == j)
            if i == j and i:
                width += ceil(960*4*rho/F(78125, 8))
            cells.append((center-width, center+width))
        if j == 0:
            l, u = even_centers(*cells[0])
            reference = [(l-1, u+1)]
        windows, inner = cover(cells)
        pieces.extend(windows)
        witness |= inner
    return pieces, reference, witness, h+jump/2


def late_call(model, v, control=False):
    if not model or v is None or not model[2]:
        return 0
    intervals, margin = model[int(control)], model[3]
    if 960*(v+margin) < min(l for l, _ in intervals):
        return -1
    if 960*(v-margin) > max(u for _, u in intervals):
        return 1
    return 0


def late_checks():
    m = (0, 131, 395, 528)
    z = F(0)
    model = late_fit(m, 28, z, z)
    assert model[2]
    for i in range(4):
        assert not late_fit(m[:i]+(None,)+m[i+1:], 28, z, z)
    assert not late_fit(m, 28, z, z, False)
    assert not late_fit(m, 28, z, None)
    assert not late_fit(m, 28, z, -1)
    assert not late_call(model, None)
    assert not late_fit((0, 800, 1600, 2400), 28, z, z)[2]
    for ref in (0, 1):
        for direction in (-1, 1):
            bound = max(direction*k for pair in model[ref] for k in pair)
            v = direction*(F(bound, 960)+model[3])
            assert not late_call(model, v, ref)
            assert late_call(model, v+direction*E, ref) == direction


def late_run(grid, cosine, R, off, H, den, jump, delay, sizes):
    gaps = [F(0)]+[n*sign*E for n in sizes for sign in (-1, 1)]
    cases = [("direct", -1, F(0))]+[("late"+str(i), i, delay) for i in range(4)]
    if grid not in GRIDS:
        cases += [("early"+str(i), i, F(-4)) for i in range(4)]
    counts = defaultdict(lambda: [0]*11)
    for sign in (-1, 1):
        for arm, r, u, a, cut in schedules(-1, den, jump, sizes[1]):
            ref = int(cut is not None and cut <= 0)
            for i in range(-4, 4):
                s = F(16*i+off, 128)
                mid = 960*(s+a*(F(1, 2)-ref))
                for label, bad, extra in cases:
                    row = counts[sign, arm, label]
                    m = observed(R, sign*cosine, s, H, r, a, cut, extra, bad)
                    model = late_fit(m, H, abs(r), abs(a))
                    lost = [not any(l <= mid <= h for l, h in spans) for spans in model[:2]]
                    for d in gaps:
                        v = s+d+u*(H+d/RATE)+a*(int(cut is not None and d >= cut)-ref)
                        row[0] += 1
                        decisions = tuple(late_call(model, v, k) for k in (0, 1))
                        assert not decisions[1] or decisions[1] == decisions[0]
                        for control, y in enumerate(decisions):
                            if y and grid in GRIDS and abs(d) > E:
                                assert not collision(m, v, -1 if d > 0 else 1, abs(a), True)
                            for j, value in enumerate((bool(y), not y, bool(y and y*d <= 0),
                                                       bool(y and abs(d) <= E), lost[control])):
                                row[1+5*control+j] += value
    for key, row in sorted(counts.items()):
        assert row[0] == sum(row[1:3]) == sum(row[6:8])
        print("L", grid, *key, *row)


# Aggregate review. No event inputs. Each triple is (good, bad, unresolved).
def paired(n, common, added, refused):
    if (type(n) is not int or n <= 0 or type(refused) is not int or refused < 0
            or any(type(t) not in (tuple, list) or len(t) != 3 or
                   any(type(k) is not int or k < 0 for k in t) for t in (common, added))
            or sum(common)+sum(added)+refused != n):
        raise ValueError("Invalid partition")
    c, a = sum(common), sum(added)
    d = c+a
    b, u = common[1:]
    e, v = added[1:]
    def bounds(errors, unknown, calls):
        if not calls:
            return None
        return F(errors, calls), F(errors+unknown, calls)
    full = bounds(b+e, u+v, d)
    control = bounds(b, u, c)
    delta = separate = None
    if c:
        # A joint completion uses each unknown common answer only once.
        delta = (F(c*e-a*(b+u), c*d), F(c*(e+v)-a*b, c*d))
        separate = (full[0]-control[1], full[1]-control[0])
    return dict(n=n, calls=d, coverage=F(d, n), control_coverage=F(c, n),
                full=full, control=control, added=bounds(e, v, a),
                per_input=bounds(b+e, u+v, n), delta=delta, separate=separate)


def splits(size):
    for bad in range(size+1):
        for unknown in range(size-bad+1):
            yield size-bad-unknown, bad, unknown


def audit():
    for invalid in [(0, (0, 0, 0), (0, 0, 0), 0), (3, (2, 0, 0), (0, 0, 0), 2),
                    (2, (2, -1, 0), (0, 0, 0), 1), (1, (True, 0, 0), (0, 0, 0), 0),
                    (1, (1, 0), (0, 0, 0), 0)]:
        try:
            paired(*invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid partition accepted")
    for n in range(1, 13):
        tables = defined = narrower = spurious = hidden = 0
        for c in range(n+1):
            for a in range(n-c+1):
                for shared in splits(c):
                    for extra in splits(a):
                        result = paired(n, shared, extra, n-c-a)
                        tables += 1
                        b, u = shared[1:]
                        e, v = extra[1:]
                        hidden += int(10*(c+a) >= n and 0 < u+v < c+a and b+e == 0)
                        assert (result["full"] is None) == (c+a == 0)
                        assert (result["added"] is None) == (a == 0)
                        if not c:
                            assert result["control"] is None and result["delta"] is None
                            continue
                        defined += 1
                        possibilities = [F(b+e+i+j, c+a)-F(b+i, c)
                                         for i in range(u+1) for j in range(v+1)]
                        lo, hi = result["delta"]
                        left, right = result["separate"]
                        assert (lo, hi) == (min(possibilities), max(possibilities))
                        assert left <= lo <= hi <= right
                        narrower += (hi-lo < right-left)
                        spurious += (right > 0 and hi <= 0)
        print("AUDIT", n, tables, defined, narrower, spurious, hidden)
    for shared, extra in [((299, 0, 1), (100, 0, 0)), ((300, 0, 0), (99, 0, 1))]:
        print("Example", shared, extra, paired(4000, shared, extra, 3600))


def review_counts(values):
    # N, common G B U, added G B U, both withheld. Print exact ratios.
    if len(values) != 8 or not all(v.isascii() and v.isdecimal() and len(v) <= 15 for v in values):
        raise SystemExit("Expected eight nonnegative integer counts")
    v = list(map(int, values))
    try:
        result = paired(v[0], v[1:4], v[4:7], v[-1])
    except ValueError:
        raise SystemExit("Invalid partition") from None
    for name, value in result.items():
        parts = value if isinstance(value, tuple) else (value,)
        print(name, *("undefined" if k is None else str(k) for k in parts))
    print("Fixed counts only. No independence, clock or field approval inferred.")


# The sign of the path error is not an input. Units below are sixteenths.
PAIR_V = (-32, -16, -4, 4, 16, 32)


def catalogue():
    from math import isqrt
    for R in (1050, 1400, 2100, 4200, 8400):
        for sign in (-1, 1):
            for n in range(384, 1009):
                q = sign*n
                # 1024 times the squared distance. With denominator 48000
                # the remaining terms, including rounding, are integers.
                t = [isqrt(RATE**2*(1024*(R*R+x*x)+2*R*x*q))-32*R*RATE
                     for x in LINE]
                for i in range(-7, 8, 2):
                    yield R, q, i, tuple((a+3000*(i+8))//48000 for a in t)


def pair_marks(m, channel, change):
    shift = change if channel == 0 else 0
    return tuple(t+change*(j == channel)-shift for j, t in enumerate(m))


@lru_cache(maxsize=131072)
def pair_signs(m):
    model = late_fit(m, 32, F(0), F(0))
    assert model[2]  # Called only for keys in the direct/late catalogue.
    return tuple(late_call(model, F(v, 16)) for v in PAIR_V)


def check_match(m, v, y, early, valid):
    for (R, n, s, j), change, direction in [(early, -4, -y), (valid, 4, y)]:
        assert observed(R, F(n, 1024), F(s, 16), 32, F(0), F(0), None,
                        F(change), j) == m
        assert direction*F(v-s, 16) > E
    assert late_call(late_fit(m, 32, F(0), F(0)), F(v, 16)) == y


def pairs():
    late_checks()
    valid = {}
    total = calls = 0
    for R, n, i, marks in catalogue():
        for j in range(-1, 4):
            m = pair_marks(marks, j, 4)
            s = i-64*(j == 0)
            spec = (R, n, s, j)
            if m not in valid:
                valid[m] = [spec, spec]
            else:
                if s < valid[m][0][2]:
                    valid[m][0] = spec
                if s > valid[m][1][2]:
                    valid[m][1] = spec
            for v, y in zip(PAIR_V, pair_signs(m)):
                total += 1
                if y:
                    assert y*(v-s) >= 1  # At least 1/16, strictly beyond E.
                    calls += 1
    print("CONTROL", total, calls, total-calls, 0)
    rows = [[0]*4 for _ in LINE]
    examples = {}
    for R, n, i, marks in catalogue():
        for j, row in enumerate(rows):
            m = pair_marks(marks, j, -4)
            row[0] += len(PAIR_V)
            if m not in valid:
                continue
            row[1] += len(PAIR_V)
            s = i+64*(j == 0)
            for v, y in zip(PAIR_V, pair_signs(m)):
                # For earlier motion try the smallest valid origin, for
                # later motion the largest. All possible gaps avoid the guard.
                other = valid[m][int(v > s)]
                if (v-s)*(v-other[2]) >= 0:
                    continue
                row[2] += 1
                if y:
                    assert y*(v-s) < 0 and y*(v-other[2]) > 0
                    row[3] += 1
                    if j not in examples:
                        example = m, v, y, (R, n, s, j), other
                        check_match(*example)
                        examples[j] = example
    for j, row in enumerate(rows):
        print("EARLY", j, *row)
        if j in examples:
            print("WITNESS", j, *examples[j])


# The beacon list is an external input. Marks and movement share a clock.
BEACONS = {
    "far": ((1800, F(1, 2)), (2800, F(9, 16))),
    "near": ((1800, F(1, 2)), (1820, F(257, 512))),
    "same": ((1800, F(1, 2)), (1800, F(1, 2))),
}


@cache
def direct_ticks(R, q, x):
    if not x:
        return 0, 0
    l, h = -700000, 700000
    while h-l > 1:
        k = (l+h)//2
        if reached(R, q, x, F(k, 960)):
            l = k
        else:
            h = k
    assert reached(R, q, x, F(l, 960)) and not reached(R, q, x, F(h, 960))
    return l, h


@cache
def beacon_windows(sites, rho, jump):
    windows = []
    for R, q in sites:
        result = []
        for x in LINE:
            l, h = direct_ticks(R, q, x)
            b = 480+480*jump
            pad = 3840
            if x:
                b += ceil(960*rho*(34+F(x, 1500)))
                pad += ceil(960*rho*4/RATE)
            assert int(b) == b
            result.append((-h-int(b), -l+int(b), pad))
        windows.append(result)
    return windows


def beacon_fit(m, sites, rho, jump, bounded, trusted=True):
    if (not trusted or len(m) != 4 or None in m or len(sites) != 2 or
            rho is None or jump is None or not 0 <= rho < RATE or jump < 0):
        return ()
    pieces = []
    for label, offsets in enumerate(beacon_windows(sites, rho, jump)):
        for j in range(4):
            bins = []
            for i, (k, (l, h, pad)) in enumerate(zip(m, offsets)):
                if j == i and not bounded:
                    continue
                extra = pad if i == j else 0
                bins.append((960*k+l-extra, 960*k+h+extra))
            low = max(b[0] for b in bins)
            high = min(b[1] for b in bins)
            if low <= high:
                pieces.append((label, low, high))
    return tuple(pieces)


def beacon_decision(pieces, sites, v, margin):
    if not pieces:
        return 0, None, None
    labels = {p[0] for p in pieces}
    positions = {sites[k] for k in labels}
    y = 0
    if v is not None:
        if v+margin < min(p[1] for p in pieces):
            y = -1
        if v-margin > max(p[2] for p in pieces):
            y = 1
    return (y, next(iter(labels)) if len(labels) == 1 else None,
            next(iter(positions)) if len(positions) == 1 else None)


def beacons():
    from math import acos, degrees
    counts = defaultdict(lambda: [0]*11)
    gaps = [F(0)]+[k*y*E for k in (1, 64, 384, 896, 1536) for y in (-1, 1)]
    cases = [("direct", -1, 0)]
    cases += [(tag+str(i), i, shift) for tag, shift in (("early", -4), ("late", 4))
              for i in range(4)]
    for name, pair in BEACONS.items():
        for sign in (-1, 1):
            sites = tuple((R, sign*q) for R, q in pair)
            width = degrees(abs(acos(sites[0][1])-acos(sites[1][1])))
            for true, (R, q) in enumerate(sites):
                for arm, r, u, a, cut in schedules(-1, 1024, F(3, 2), 64):
                    rho, jump = abs(r), abs(a)
                    margin = 960*(E+rho*(34+E/RATE)+jump/2)
                    ref = int(cut is not None and cut <= 0)
                    for i in range(-2, 2):
                        s = F(16*i+3, 64)
                        mid = 960*(s+a*(F(1, 2)-ref))
                        movements = [960*(s+d+u*(34+d/RATE)
                                     +a*(int(cut is not None and d >= cut)-ref))
                                     for d in gaps]
                        for pick, bad, error in cases:
                            m = observed(R, q, s, 34, r, a, cut, error, bad)
                            for rule in ("any", "bound"):
                                row = counts[name, sign, true, arm, pick, rule]
                                args = sites, rho, jump, rule == "bound"
                                pieces = beacon_fit(m, *args)
                                assert not beacon_fit(m, *args, trusted=False)
                                assert not beacon_fit(m, sites, None, jump, args[-1])
                                masks = [beacon_fit(m[:j]+(None,)+m[j+1:], *args)
                                         for j in range(4)]
                                lost = not any(k == true and l <= mid <= h
                                               for k, l, h in pieces)
                                excluded = 2-len({p[0] for p in pieces})
                                for d, v in zip(gaps, movements):
                                    y, label, position = beacon_decision(pieces, sites, v, margin)
                                    stats = (1, bool(y), bool(y and y*d <= E),
                                             label is not None, label not in (None, true),
                                             position is not None, position not in (None, sites[true]),
                                             lost, excluded)
                                    for k, value in enumerate(stats):
                                        row[k] += value
                                    if not excluded:
                                        row[9] = max(row[9], width)
                                    for masked in masks:
                                        decision = beacon_decision(masked, sites, v, margin)
                                        row[10] += decision != (0, None, None)
    for key, row in sorted(counts.items()):
        assert row[0] == (44 if key[3] == "sync" else 1056)
        print("BEACON", *key, *row)


# Opposite-label witnesses on the two-beacon grid.
TWIN_CUTS = (45, 165, 296)


@cache
def twin_offsets(site):
    R, q = site
    sign = 1 if q > 0 else -1
    for i, x in enumerate(LINE):
        for split, cut in enumerate(TWIN_CUTS, 1):
            # Even the endpoints of the allowed error preserve this split.
            for error in (-4, 4):
                after = reached(R, q, x, sign*cut-error)
                assert after == ((i >= split) if sign > 0 else (i < split))
    # floor(floor(960 t)/15) = floor(64 t), also for negative t.
    return tuple(direct_ticks(R, q, x)[0]//15 for x in LINE)


@cache
def twin_witness(site, m, reset):
    R, q = site
    sign = 1 if q > 0 else -1
    lo = [64*k-32-t for k, t in zip(m, twin_offsets(site))]
    # A shift of p/64 gives the requested integer mark precisely when
    # lo <= p <= lo+63. An integer pick error shifts the bin by whole samples.
    for split in range(4, 0 if reset else 3, -1):
        for j in range(4):
            for error in range(-4, 5):
                lower = lo.copy()
                lower[j] -= 64*error
                left = max(-416, max(lower[:split]))
                right = min(416, min(lower[:split])+63)
                if left > right:
                    continue
                if split == 4:
                    origin, jump, cut = left, 0, None
                else:
                    # Prefix uses p, suffix uses p + sign*h, |h| <= 96.
                    l, h = max(lower[split:]), min(lower[split:])+63
                    origin = max(left, l-96)
                    if l > h or origin > min(right, h+96):
                        continue
                    jump = sign*(max(l, origin-96)-origin)
                    cut = sign*TWIN_CUTS[split-1]
                s, a = F(origin, 64), F(jump, 64)
                assert abs(a) <= (F(3, 2) if reset else 0)
                assert observed(R, q, s, 34, F(0), a, cut, error, j) == m
                return s, a, cut, j, error
    return None


def twin_grid(site, reset):
    R, q = site
    for arm, r, u, a, cut in schedules(-1, 1024, F(3, 2), 64):
        if (arm == "reset") != reset:
            continue
        ref = int(cut is not None and cut <= 0)
        for i in range(-2, 2):
            s = F(16*i+3, 64)
            readings = []
            for n in (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536):
                d = n*E
                v = s+d+u*(34+d/RATE)+a*(int(cut is not None and d >= cut)-ref)
                assert abs(v) < 8
                readings.append((d, v))
            for j in range(-1, 4):
                for error in ((0,) if j < 0 else (-4, 4)):
                    pick = "direct" if j < 0 else ("early" if error < 0 else "late")+str(j)
                    m = observed(R, q, s, 34, r, a, cut, error, j)
                    yield pick, m, readings, (s, r, u, a, cut, j, error)


def twins():
    counts = defaultdict(lambda: [0]*10)
    example = False
    for name, pair in BEACONS.items():
        for sign in (-1, 1):
            sites = tuple((R, sign*q) for R, q in pair)
            for arm in ("sync", "reset"):
                reset = arm == "reset"
                rho, jump = (F(1, 1024), F(3, 2)) if reset else (F(0), F(0))
                margin = 960*(E+rho*(34+E/RATE)+jump/2)
                grids = [list(twin_grid(site, reset)) for site in sites]
                keys = [{(m, v) for _, m, readings, _ in grid for _, v in readings}
                        for grid in grids]
                for label in (0, 1):
                    other = sites[1-label]
                    for pick, m, readings, original in grids[label]:
                        row = counts[name, sign, label, arm, pick]
                        alt = twin_witness(other, m, reset)
                        fits = [beacon_fit(m, sites, rho, jump, b) for b in (False, True)]
                        for d, v in readings:
                            g = (m, v) in keys[1-label]
                            z = g or (alt is not None and alt[1] == 0)
                            both = g or alt is not None
                            row[0] += 1
                            row[1] += g
                            row[2] += z
                            row[3] += both
                            if alt is not None:
                                s, a, cut, j, error = alt
                                gap = v-s
                                assert abs(gap) < 16
                                assert s+gap+a*(int(cut is not None and gap >= cut)
                                                -int(cut is not None and cut <= 0)) == v
                            for b, fit in enumerate(fits):
                                y, k, pos = beacon_decision(fit, sites, 960*v, margin)
                                assert not y or y*d > E
                                row[4+b] += bool(y)
                                row[6+b] += bool(y and both)
                                row[8+b] += k is not None
                                if both:
                                    assert k is None and (pos is None or sites[0] == sites[1])
                                    if alt is not None:
                                        assert not y or y*gap > E
                                if not example and name == "near" and both and not z and y:
                                    print("TWIN_EXAMPLE", sign, label, m, v, original, d,
                                          alt, gap, b, y)
                                    example = True
    assert len(counts) == 216
    for key, row in sorted(counts.items()):
        n, g, z, j = row[:4]
        assert 0 <= g <= z <= j <= n
        assert key[0] != "far" or j == 0
        assert key[0] != "same" or g == n
        assert key[3] != "sync" or z == j
        print("TWIN", *key, *row, n-j)


# A reset log marks actual picks, never movement or the direct reference.
SEG_RHO = F(1, 1024)
SEG_J = F(3, 2)
SEG_GUARD = 960*(E+SEG_RHO*(34+E/RATE))


@cache
def pick_bits(site, cut, bad, error):
    return tuple(int(reached(*site, x, cut-(error if i == bad else 0)))
                 for i, x in enumerate(LINE))


@cache
def logged_witness(site, marks, bits):
    # Refit, since the first unlogged witness need not have the requested split.
    sign = 1 if site[1] > 0 else -1
    lows = [64*k-32-t for k, t in zip(marks, twin_offsets(site))]
    for cut in (-1024, 1024, *(sign*x for x in TWIN_CUTS)):
        if pick_bits(site, cut, -1, 0) != bits:
            continue
        rel = tuple(b-int(cut <= 0) for b in bits)
        assert rel[0] == 0
        for bad in range(4):
            for error in range(-4, 5):
                assert pick_bits(site, cut, bad, error) == bits
                bins = lows.copy()
                bins[bad] -= 64*error
                same = [t for t, r in zip(bins, rel) if not r]
                rest = [t for t, r in zip(bins, rel) if r]
                p, end = max(-416, max(same)), min(416, min(same)+63)
                h = 0
                if rest:
                    l, u = max(rest), min(rest)+63
                    p, end = max(p, l-96), min(end, u+96)
                    if l > u:
                        continue
                    h = sign*(max(l, p-96)-p)
                if p <= end:
                    s, a = F(p, 64), F(h, 64)
                    assert abs(a) <= SEG_J
                    assert observed(*site, s, 34, F(0), a, cut, error, bad) == marks
                    return s, a, cut
    return None


def segment_join():
    rows = defaultdict(lambda: [0]*6)
    for name, pair in BEACONS.items():
        for sign in (-1, 1):
            sites = tuple((R, sign*q) for R, q in pair)
            grids = [list(twin_grid(site, True)) for site in sites]
            for label, site in enumerate(sites):
                other = sites[1-label]
                keys = {(m, v, pick_bits(other, *t[4:]))
                        for _, m, readings, t in grids[1-label] for _, v in readings}
                old = {(m, v) for m, v, _ in keys}
                for pick, m, readings, t in grids[label]:
                    bits = pick_bits(site, *t[4:])
                    alt = logged_witness(other, m, bits)
                    prev = twin_witness(other, m, True)
                    fit = beacon_fit(m, sites, SEG_RHO, SEG_J, True)
                    row = rows[name, sign, label, pick]
                    for d, v in readings:
                        j = prev is not None or (m, v) in old
                        k = alt is not None or (m, v, bits) in keys
                        assert not k or j
                        assert name != 'same' or k
                        assert name != 'far' or not j
                        y, which, pos = beacon_decision(fit, sites, 960*v, SEG_GUARD+720)
                        if k:
                            assert which is None and (pos is None or sites[0] == sites[1])
                            assert not y or d*y > E
                        if alt:
                            s, a, cut = alt
                            gap = v-s
                            assert abs(gap) < 16
                            assert s+gap+a*(int(gap >= cut)-int(cut <= 0)) == v
                            assert not y or gap*y > E
                        for i, x in enumerate((1, j, k, k and bool(y), k and which is not None,
                                               k and pos is not None)):
                            row[i] += x
    assert len(rows) == 108
    for key, row in sorted(rows.items()):
        assert row[0] == 1056
        print("JOIN", *key, *row, row[0]-row[2])


def flip_bit(bits, j):
    return tuple(int(k != (i == j)) for i, k in enumerate(bits))


@cache
def phase_pairs(marks, sites, bits, limits):
    # Ticks of 1/960. Empty groups impose no constraint until projection.
    L, U = limits
    pieces = []
    for label, offsets in enumerate(beacon_windows(sites, SEG_RHO, 0)):
        for bad in range(4):
            lo = [-float("inf")]*2
            hi = [float("inf")]*2
            for i, (k, b, (l, h, pad)) in enumerate(zip(marks, bits, offsets)):
                extra = pad if i == bad else 0
                lo[b] = max(lo[b], 960*k+l-extra)
                hi[b] = min(hi[b], 960*k+h+extra)
            l0, h0 = max(lo[0], lo[1]-U), min(hi[0], hi[1]-L)
            l1, h1 = max(lo[1], lo[0]+L), min(hi[1], hi[0]+U)
            if l0 <= h0 and l1 <= h1:
                pieces.append((label, l0, h0, l1, h1))
    return tuple(pieces)


@cache
def log_fit(m, sites, bits, rule, limits=(-1440, 1440)):
    if len(m) != 4 or None in m or len(sites) != 2:
        return ()
    if rule == "base":
        return tuple((k, l, h, l, h) for k, l, h in
                     beacon_fit(m, sites, SEG_RHO, SEG_J, True))
    if (len(bits) != 4 or any(b not in (0, 1) for b in bits)
            or not -1440 <= limits[0] <= limits[1] <= 1440):
        return ()
    assert rule in ("trust", "safe", "cal")
    variants = [bits] if rule == "trust" else [flip_bit(bits, i) for i in range(-1, 4)]
    return tuple(p for b in variants for p in phase_pairs(m, sites, b, limits))


@cache
def segment_readings(site, s, r, a, cut, error, bad):
    return observed(*site, s, 34, r, a, cut, error, bad)


def log_grid(site, test):
    for arm, r, u, step, cut in schedules(-1, 1024, SEG_J, 64):
        if arm != "reset":
            continue
        for mag in ((5, 6) if test == 4 else (6,)):
            a = F(mag if step > 0 else -mag, 4)
            for i in range(-2, 2):
                s = F(16*i+4*test-5, 64)
                p = s-a*int(cut <= 0)
                readings = []
                for n in (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536):
                    d = n*E
                    v = p+d+u*(34+d/RATE)+a*int(d >= cut)
                    readings.append((n, 960*v))
                for j in range(-1, 4):
                    for error in ((0,) if j < 0 else (-4, 4)):
                        pick = "direct" if j < 0 else ("early" if error < 0 else "late")+str(j)
                        m = segment_readings(site, s, r, a, cut, error, j)
                        b = pick_bits(site, cut, j, error)
                        yield pick, m, b, mag, int(960*p), int(960*(p+a)), readings


def log_score(m, sites, b, rule, limits, true, p0, p1, readings, width):
    pieces = log_fit(m, sites, b, rule, limits)
    if rule == "base":
        p0 = p1 = (p0+p1)//2
    assert limits[0] <= p1-p0 <= limits[1]
    lost = not any(k == true and l <= p0 <= h and a <= p1 <= z
                   for k, l, h, a, z in pieces)
    labels = {p[0] for p in pieces}
    positions = {sites[k] for k in labels}
    which = next(iter(labels)) if len(labels) == 1 else None
    pos = next(iter(positions)) if len(positions) == 1 else None
    for j in range(4):
        assert not log_fit(m[:j]+(None,)+m[j+1:], sites, b, rule, limits)
    order = [0]*len(readings)
    if pieces:
        guard = SEG_GUARD + (720 if rule == "base" else 0)
        left = min(min(q[1], q[3]) for q in pieces)-guard
        right = max(max(q[2], q[4]) for q in pieces)+guard
        order = [int(v > right)-int(v < left) for n, v in readings]
    errors = sum(bool(y) and n*y <= 1 for y, (n, v) in zip(order, readings))
    n = len(order)
    stats = (n, sum(map(abs, order)), errors, n*(which is not None),
             n*(which not in (None, true)), n*(pos is not None),
             n*(pos not in (None, sites[true])), n*lost, n*(2-len(labels)),
             n*(not pieces), n*4)
    return (order, which, pos), stats, (width if len(positions) == 2 else 0)


def segment_test(test):
    from math import acos, degrees
    rules = {2: ("base", "trust"), 3: ("base", "trust", "safe"),
             4: ("safe", "cal")}[test]
    rows = defaultdict(lambda: [0]*12)
    printed = False
    for name, pair in BEACONS.items():
        for sign in (-1, 1):
            sites = tuple((R, sign*q) for R, q in pair)
            width = degrees(abs(acos(sites[0][1])-acos(sites[1][1])))
            for true, site in enumerate(sites):
                other = sites[1-true]
                for pick, m, b, mag, p, q, readings in log_grid(site, test):
                    for flip in ((-1,) if test == 2 else range(4)):
                        bits = flip_bit(b, flip)
                        for rule in rules:
                            limits = (-1440, 1440)
                            if rule == "cal":
                                limits = (1200, 1440) if q > p else (-1440, -1200)
                            calls, stats, span = log_score(m, sites, bits, rule, limits,
                                                          true, p, q, readings, width)
                            key = name, sign, true, pick, flip, mag, rule
                            row = rows[key]
                            for i, value in enumerate(stats):
                                row[i] += value
                            row[-1] = max(row[-1], span)
                            if test == 3 and rule == "trust":
                                if not printed and name == "near" and stats[4]:
                                    print("BAD_LOG", *key, m, b, bits, calls[1])
                                    printed = True
                                continue
                            assert not any(stats[i] for i in (2, 4, 6, 7, 9))
                            if name == "same":
                                assert calls[1] is None and calls[2] == site
                            if test == 2 and logged_witness(other, m, b):
                                assert calls[1] is None and (calls[2] is None or site == other)
                            if rule == rules[0]:
                                old = calls
                            else:
                                assert all(not x or x == y for x, y in zip(old[0], calls[0]))
                                assert all(x is None or x == y for x, y in zip(old[1:], calls[1:]))
    for key, row in sorted(rows.items()):
        assert row[0] == 1056 and row[10] == 4224
        print("LOG", test, *key, *row)


def segment_edges():
    # Closed nuisance sets keep ties. Strict guards reject either boundary.
    site = BEACONS["near"][0]
    for shift in (-1, 0, 1):
        m = observed(*site, F(1, 2)+F(shift, 960), 34, F(0), F(0), None, 0, -1)
        assert m[0] == int(shift >= 0)
    sites = BEACONS["near"]
    bits = (0, 0, 0, 0)
    m = observed(*site, F(0), 34, F(0), F(0), None, 0, -1)
    for limits in ((-1440, -1200), (1200, 1440), (-1440, 1440)):
        # Only a genuinely unobserved side inherits the full step interval.
        for fixed, expected in ((bits, limits), ((1, 1, 1, 1), limits[::-1])):
            unobserved = phase_pairs(m, sites, fixed, limits)
            assert unobserved
            for _, l, h, a, b in unobserved:
                assert (a-l, b-h) == expected

        # A repaired bit can constrain both sides. Each pair of lower
        # endpoints and each pair of upper endpoints must still be feasible.
        pieces = log_fit(m, sites, bits, "cal", limits)
        variants = [bits]+[flip_bit(bits, j) for j in range(4)]
        assert set(pieces) == {p for v in variants for p in phase_pairs(m, sites, v, limits)}
        assert any((a-l, b-h) != limits for _, l, h, a, b in pieces)
        for _, l, h, a, b in pieces:
            assert l <= h and a <= b
            assert limits[0] <= a-l <= limits[1] and limits[0] <= b-h <= limits[1]
        left = min(min(q[1], q[3]) for q in pieces)-SEG_GUARD
        right = max(max(q[2], q[4]) for q in pieces)+SEG_GUARD
        deltas = [(-2, left-1), (-2, left), (2, right), (2, right+1)]
        calls = log_score(m, sites, bits, "cal", limits, 0, 0, limits[0], deltas, 0)[0]
        assert calls[0] == [-1, 0, 0, 1]
    assert not log_fit(m, sites, bits, "cal", (1441, 1442))
    assert not log_fit(m, sites, (0, 1, None, 0), "safe")
    print("LOG_EDGES", "ok")


def segments():
    segment_edges()
    segment_join()
    for test in (2, 3, 4):
        segment_test(test)


if __name__ == "__main__":
    check()
    if sys.argv[1:] == ["--segments"]:
        segments()
    elif sys.argv[1:] == ["--twins"]:
        twins()
    elif sys.argv[1:] == ["--beacons"]:
        beacons()
    elif sys.argv[1:] == ["--pairs"]:
        pairs()
    elif sys.argv[1:] == ["--audit"]:
        audit()
    elif sys.argv[1:2] == ["--counts"]:
        review_counts(sys.argv[2:])
    elif sys.argv[1:] == ["--oblique"]:
        oblique_controls()
        for grid, spec in GRIDS.items():
            oblique(grid, *spec)
    elif sys.argv[1:] == ["--late"]:
        late_checks()
        for grid, spec in LATE_GRIDS.items():
            late_run(grid, *spec)
    else:
        for grid, spec in GRIDS.items():
            run(grid, *spec)
