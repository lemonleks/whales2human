"""Independent integer replay. No floating point or external inputs."""
from functools import lru_cache
from itertools import product
from math import lcm

F = 9766
T = lcm(960, 60*2048, 256*2048*F, 256*2048*78125)  # ticks per sample
E = T//256
X = (0, 25, 75, 100)
MASKS = (0, 1, 2, 4, 8, 16)  # receiver zero is the least significant bit


def nearest(t):
    return (t+T//2)//T


def stamps(radius, age, den, s, r, u, cut, a, d):
    """Run all five clocks from a common alignment, then subtract mark zero."""
    t = [(abs(radius-x)-radius)*F*T//1500 for x in X] + [d]
    labels = sum(1 << i for i, time in enumerate(t) if cut is not None and time >= cut)
    start = (s-a*(labels & 1)) % T
    y = []
    for i, rate in enumerate((0, r, -r, r, u)):
        elapsed = age*T + t[i]//F
        assert elapsed*F == age*T*F+t[i] and elapsed % den == 0
        y.append(start + F*elapsed + rate*(elapsed//den) + a*((labels >> i) & 1))
    origin = nearest(y[0])
    assert y[0]-origin*T == s
    return tuple(nearest(value)-origin for value in y[:4]), y[4]-origin*T, labels


def bounds(age, den):
    w = []
    for x, b in zip(X, (480, 486, 498, 504)):
        extra = -(-(age*1500+x)*960//(1500*den)) if x else 0
        w.append((b+extra)*(T//960))
    return tuple(w), E+age*T//den+8*E//(78125*den)


def relative(bits):
    return bits ^ (31 if bits & 1 else 0)


@lru_cache(maxsize=None)
def interval(marks, bits, J, w, h):
    rel = relative(bits)
    widths = [b + J*((rel >> i) & 1) for i, b in enumerate(w)]
    centers = [m*T+x*F*T//1500 for x, m in zip(X, marks)]
    lo = max(c-b for c, b in zip(centers, widths))
    hi = min(c+b for c, b in zip(centers, widths))
    return lo, hi, h + (J if rel & 16 else 0)


def consensus(v, hypotheses, blocked=False):
    valid = [(lo, hi, pad) for lo, hi, pad in hypotheses if lo < hi]
    vote = 0
    if valid and not blocked:
        # The union need not be connected. Keep the individual pads attached.
        if v < min(lo-pad for lo, _, pad in valid):
            vote = -1
        if v > max(hi+pad for _, hi, pad in valid):
            vote = 1
    return vote, valid


def infer(m, v, report, J, w, h, one_error_bound=True):
    if m is None or len(m) != 4 or None in m or v is None or w is None or h is None or J is None:
        return [(0, [])]*5
    blocked = bool(relative(report) & 16)
    trusted = interval(m, report, J, w, h)
    wide = interval(m, 30, J, w, h)  # all four comparisons get J
    repairs = [interval(m, report ^ flip, J, w, h) for flip in MASKS]
    return (consensus(v, [trusted], blocked), consensus(v, [(*wide[:2], h)], blocked),
            consensus(v, [trusted]), consensus(v, [wide]), consensus(v, repairs, not one_error_bound))


def run(name, radius, age, den, phases, edge, sizes, gaps):
    w, h = bounds(age, den)
    schedules = [(None, 0)] + [(c, sign*j*T//4) for c, sign, j in
                              product((-F*T//30, -edge*E, edge*E), (-1, 1), sizes)]
    rows = {key: [0]*8 for key in product(range(1, 6), range(6), range(2))}
    gained = 0
    for (cut, a), s, r, u, gap in product(schedules, phases, (-1, 1), (-1, 1), gaps):
        m, v, actual = stamps(radius, age, den, s, r, u, cut, a, gap*E)
        crossed = int(bool(relative(actual) & 16))
        if cut == gap*E:
            assert actual & 16
        if cut == -F*T//30:
            assert not crossed
        for index, mask in enumerate(MASKS):
            scores = infer(m, v, actual ^ mask, abs(a), w, h)
            for rule, (sign, valid) in enumerate(scores, 1):
                wrong = sign != 0 and gap*sign <= 0
                protected = sign != 0 and abs(gap) <= 1
                lost = not any(lo <= s < hi for lo, hi, _ in valid)
                row = rows[rule, index, crossed]
                for i, value in enumerate((1, sign != 0, sign == 0, wrong, protected, lost, not valid)):
                    row[i] += value
                if wrong:
                    row[7] = max(row[7], abs(gap))
                if not index or rule in (4, 5):
                    assert not (wrong or protected or lost)
            assert not scores[3][0] or scores[3][0] == scores[4][0]
            gained += bool(scores[4][0]) and not scores[3][0]
    for key, row in rows.items():
        assert row[0] == row[1]+row[2]
        print("ROW", name, *key, *row)
    decisions = [sum(v[1] for k, v in rows.items() if k[0] == rule) for rule in (4, 5)]
    assert decisions[1] > 0 and decisions[1]-decisions[0] == gained


def controls():
    assert nearest(-T//2) == 0 and nearest(T//2) == 1
    assert relative(1) == 30
    assert consensus(-1, [(0, 2, 1)])[0] == consensus(3, [(0, 2, 1)])[0] == 0
    assert consensus(8, [(0, 2, 1), (6, 8, 1)])[0] == consensus(8, [(1, 1, 0)])[0] == 0
    step = -3*(T+T//(1024*F))//2
    assert abs(step) <= 2*T
    worlds = [stamps(1250, 24, 1024, 0, 1, 1, 2*E, step, d) for d in (-3*T//4, 3*T//4)]
    m, v, bits = worlds[0]
    assert bits == 0 and worlds[1] == (m, v, 16)
    w, h = bounds(24, 1024)
    assert infer(m, v, 0, 2*T, w, h)[4][0] == 0
    for args in ((m, None, 0, 2*T, w, h), (m, v, 0, None, w, h), (m[:3], v, 0, 2*T, w, h)):
        assert all(not vote for vote, _ in infer(*args))
    assert infer(m, 100*T, 0, 2*T, w, h, False)[4][0] == 0


if __name__ == "__main__":
    controls()
    run("primary", 1250, 24, 1024, [i*T//16 for i in range(-8, 8)], 2, (2, 6),
        (0, -1, 1, -2, 2, -16, 16, -192, 192, -512, 512))
    run("sensitivity", 2375, 40, 2048, [(2*i+1)*T//32 for i in range(-8, 8)], 3, (1, 5),
        (0, -1, 1, -3, 3, -32, 32, -160, 160, -768, 768))
