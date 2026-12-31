"""T-5119. One persistent step, four drifting arrivals, exact axial intervals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import ceil, floor

X = (0, 25, 75, 100)
RATE = 9766
E = F(1, 256)
HALF = F(1, 2)
TIMES = tuple(-F(x, 1500) for x in X)
W0 = tuple(F(x, 960) for x in (480, 486, 498, 504))
GRIDS = (
    ("primary", 1000, 16, F(1, 1024), [F(i, 32) for i in range(-16, 16)],
     (2, 4, 8, 16), (1, 2, 16, 64, 192, 512)),
    ("sensitivity", 2125, 48, F(1, 2048), [F(2*i+1, 64) for i in range(-16, 16)],
     (3, 6, 12, 20), (1, 3, 8, 32, 160, 768)),
)


def schedules(steps):
    yield 0, F(0), ()
    for k, point in enumerate((F(175, 2), 50, F(25, 2)), 1):
        affected = tuple(i for i, t in enumerate(TIMES) if t < -point/1500)
        assert affected == tuple(range(4-k, 4))
        for sign, n in product((-1, 1), steps):
            yield k, F(sign*n, 16), affected


def generate(s, H, r, a, affected):
    phases = [s + RATE*t + rate*(H+t) - (a if i in affected else 0)
              for i, (t, rate) in enumerate(zip(TIMES, (0, r, -r, r)))]
    return tuple(floor(p + HALF) for p in phases)


def interval(m, w):
    if w is None or len(m) != 4 or None in m or None in w:
        return None
    centers = [k - RATE*t for k, t in zip(m, TIMES)]
    lo = max(c-h for c, h in zip(centers, w))
    hi = min(c+h for c, h in zip(centers, w))
    return (lo, hi) if lo < hi else None


def call(window, v, pad):
    if window is None or v is None or pad is None:
        return 0
    lo, hi = window
    return -1 if v+pad < lo else (1 if v-pad > hi else 0)


def rules(H, rho, a, affected):
    W = tuple(w + (F(ceil(960*rho*(H-t)), 960) if t else 0)
              for w, t in zip(W0, TIMES))
    h = E + rho*(H + E/F(78125, 8))
    def widen(indices):
        return tuple(w + (abs(a) if i in indices else 0) for i, w in enumerate(W))
    return ((W0, E+abs(a)), (W, h+abs(a)), (W, h),
            (widen((1, 2, 3)), h), (widen(affected), h))


def inside(inner, outer):
    return not inner or (outer and outer[0] <= inner[0] and inner[1] <= outer[1])


def boundaries():
    marks = (0, -163, -489, -652)
    assert floor(-HALF+HALF) == 0 and floor(HALF+HALF) == 1
    assert interval((0, -163, None, -652), W0) is None
    assert interval((0, 0, 0, 0), W0) is None
    assert interval(marks, None) is None
    w = interval(marks, W0)
    assert not call(None, 1, E) and not call(w, None, E) and not call(w, 1, None)
    for widths, pad in rules(16, F(1, 1024), HALF, (3,)):
        lo, hi = window = interval(marks, widths)
        assert not call(window, lo-pad, pad) and not call(window, hi+pad, pad)
        assert call(window, lo-pad-E, pad) == -1 and call(window, hi+pad+E, pad) == 1


def replay_example():
    # Selected after scoring to show a nonzero step and an actual reversal.
    s, d, a, rho = F(13, 32), -F(1, 128), F(1, 8), F(1, 1024)
    m = generate(s, 16, -rho, a, (1, 2, 3))
    v = s + d + rho*(16 + d/RATE)
    settings = rules(16, rho, a, (1, 2, 3))
    assert m == (0, -163, -488, -651)
    assert interval(m, W0) == (-F(7, 32), F(131, 480))
    assert v - E - a > F(131, 480)
    decisions = [call(interval(m, w), v, pad) for w, pad in settings]
    assert decisions == [1, 0, 1, 0, 0]
    print("Nonzero step example, d, marks, v, decisions", d, m, v, decisions)


def run(name, R, H, rho, phases, steps, sizes):
    assert all(F(abs(R-x)-R, 1500) == t for t, x in zip(TIMES, X))
    gaps = [F(0)] + [sign*n*E for sign, n in product((-1, 1), sizes)]
    assert min(gaps)/RATE > -F(25, 3000)
    summary = defaultdict(Counter)
    examples = {}
    for k, a, affected in schedules(steps):
        settings = rules(H, rho, a, affected)
        for s, r, u in product(phases, (-rho, rho), (-rho, rho)):
            m = generate(s, H, r, a, affected)
            assert m[0] == 0
            windows = [interval(m, widths) for widths, _ in settings]
            assert all(inside(windows[i], windows[j]) for i, j in ((0, 1), (2, 4), (4, 3)))
            readings = [(d, s+d+u*(H+d/RATE)) for d in gaps]
            assert all(isinstance(v, F) for _, v in readings)
            for i, ((widths, pad), win) in enumerate(zip(settings, windows), 1):
                c = Counter(A=1, empty=int(not win), excluded=int(not win or not win[0] <= s < win[1]))
                if i >= 4:
                    assert not c["excluded"]
                for d, v in readings:
                    y = call(win, v, pad)
                    c["N"] += 1
                    if not y:
                        c["refused"] += 1
                        continue
                    c["D"] += 1
                    c["protected"] += abs(d) <= E
                    if y*d <= 0:
                        c["errors"] += 1
                        c["ties"] += d == 0
                        c["worst"] = max(c["worst"], abs(d))
                        if y > 0:
                            # For any direction the path cannot shorten by more than x.
                            upper = min(z+w+F(RATE*x, 1500) for z, w, x in zip(m, widths, X))
                            assert upper == win[1] and v-pad > upper
                            c["cert"] += 1
                            if d < -E and (i not in examples or d < examples[i][0]):
                                examples[i] = (d, k, a, s, r, u, m, v, *win, pad)
                if i >= 4:
                    assert not c["errors"] and not c["protected"]
                for key in ("TOTAL", f"before={k}", f"a={a}"):
                    stats = summary[key, i]
                    stats["worst"] = max(stats["worst"], c["worst"])
                    stats.update({field: val for field, val in c.items() if field != "worst"})

    for (group, i), c in summary.items():
        fields = "A empty excluded N D refused errors protected cert".split()
        assert c["N"] == c["D"]+c["refused"] == len(gaps)*c["A"]
        if group == "TOTAL":
            assert c["D"] and c["A"] == len(phases)*4*(1+6*len(steps))
        print(group, name, i, *(c[f] for f in fields))
        if group == "TOTAL":
            print("errors/cases errors/decisions tied errors worst gap",
                  f"{c['errors']}/{c['N']}", f"{c['errors']}/{c['D']}", c["ties"], c["worst"])
    for i, row in examples.items():
        print("false later", name, i, "d k a s r u marks v L U pad", *row)


if __name__ == "__main__":
    boundaries()
    print("group grid rule A empty excluded N D refused errors protected cert")
    for design in GRIDS:
        run(*design)
    replay_example()
