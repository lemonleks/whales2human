"""Independent integer recount. All times use 7680 ticks per sample."""
from collections import defaultdict
from itertools import product

T = 7680
E = T // 256
X = (0, 25, 75, 100)
WIDTH = (3840, 3888, 3984, 4032)
MODES = ("common", "offset", "jump", "both")


def marks(radius, origin, offset):
    # Source at +radius. All arrivals precede the jump.
    times = (origin + offset + (abs(radius-x)-radius)*9766*T//1500 for x in X)
    m = [(t + T//2)//T for t in times]
    return tuple(i-m[0] for i in m)


def limits(m):
    if not m or len(m) != 4 or None in m:
        return None
    # Phase >= -1/2. Delay >= -x*f/c, bounding the phase from above.
    # The axis attains all delays at their minima, including at the lower end.
    centers = [i*T + x*9766*T//1500 for i, x in zip(m, X)]
    lo = max(c-w for c, w in zip(centers, WIDTH))
    hi = min(c+w for c, w in zip(centers, WIDTH))
    assert lo == -T//2 and hi == -49*T//120
    return lo, hi  # [lo, hi)


def call(v, span, b=0, j=0):
    if span is None or span[0] >= span[1] or b is None or j is None:
        return 0
    margin = E + b + j
    return int(v > span[1]+margin) - int(v < span[0]-margin)


def recount(name, radius, phases, gaps, magnitudes):
    groups = defaultdict(list)
    keys = defaultdict(dict)
    amps = [s*m*E for m in magnitudes for s in (-1, 1)]
    for mode, s, gap, a in product(MODES, phases, gaps, amps):
        d = gap*E
        initial = a if mode == "common" else 0
        b = a if mode in ("offset", "both") else 0
        step = a if mode in ("jump", "both") else 0
        m = marks(radius, s-initial, initial)
        assert m == (0, -163, -489, -652)
        span = limits(m)
        assert span[0] <= s < span[1]

        def jump(t):
            return step if E <= t < 4*T else 0

        assert [jump(t) for t in (-1024*T, E-1, E, 4*T-1, 4*T, 1024*T)] == [
            0, 0, step, step, 0, 0]
        base = (s-initial) + d + initial + b
        v = base + jump(d)
        if abs(d) > E:
            keys[mode, s, a, m, v][d > 0] = d
        for rule, B, J in (("T3", 0, 0), ("T4", abs(b), abs(step))):
            decision = call(v, span, B, J)
            threshold = span[0] - base - E - B - J
            assert (decision < 0) == (jump(d) < threshold)
            assert call(base+threshold-1, span, B, J) == -1
            assert call(base+threshold, span, B, J) == 0
            assert call(span[1]+E+B+J, span, B, J) == 0
            error = decision != 0 and decision*d <= 0
            protected = decision != 0 and abs(d) <= E
            for amp in (a//E, "all"):
                groups[mode, rule, amp].append((bool(decision), error, protected, gap))

    collisions = [(*k, pair[False], pair[True]) for k, pair in keys.items() if len(pair) == 2]
    print(name, "amplitude and gaps in 1/256 samples")
    print("mode rule a N D refusals errors protected E/N E/D max_abs_wrong_gap collisions")
    for (mode, rule, amp), rows in groups.items():
        n = len(rows)
        count, err, band = (sum(col) for col in list(zip(*rows))[:3])
        worst = max((abs(g) for _, bad, _, g in rows if bad), default="-")
        ties = sum(k[0] == mode and amp in ("all", k[2]//E) for k in collisions)
        print(mode, rule, amp, n, count, n-count, err, band, f"{err}/{n}",
              f"{err}/{count}" if count else "NA", worst, ties)
        if rule == "T4":
            assert not err and not band and (amp != "all" or count > 0)
    example = next((k for k in collisions if k[0] == "jump"), None)
    print("collision (mode, phase, amplitude, marks, v, earlier, later) in ticks", example)


if __name__ == "__main__":
    old = [(1000, i*T//64) for i in range(-31, -27)]
    old += [(2125, i*T//128) for i in range(-63, -54, 2)]
    main = [i*T//256 for i in (-127, -123, -119, -115)]
    extra = [i*T//512 for i in (-253, -245, -237, -229, -225)]
    target = (0, -163, -489, -652)
    assert all(marks(r, s, 0) == target for r, s in old[:-1])
    assert old[-1][1] + 13*T//30 == 7*T//1920
    for s in (old[-1][1], -13*T//30):
        assert marks(2125, s, 0) == (0, -163, -489, -651)
    assert not set(main+extra).intersection(s for _, s in old)
    for r, phases in ((1000, main), (2125, extra)):
        assert all(marks(r, s, 0) == target for s in phases)
    print("Original gate failure reproduced. All nine replacement phases pass.")
    for v in (-T, T):
        assert call(v, limits((0, -163, None, -652))) == call(v, (0, 0)) == 0
        assert call(v, (-1, 1), None, 0) == call(v, (-1, 1), 0, None) == 0
    recount("primary", 1000, main,
            (-512, -192, -64, -2, -1, 0, 1, 2, 64, 192, 512), (16, 128, 384))
    recount("sensitivity", 2125, extra,
            (-768, -160, -32, -3, -1, 0, 1, 3, 32, 160, 768), (32, 192, 320))
