"""Recount with integer ticks and absolute clock readings. Python 3.11+."""
from itertools import product
from math import lcm

F = 9766
# Exact for path times, rate changes, movement times and the 78125/8 Hz bound.
T = lcm(960, 60*2048, 256*2048*F, 256*2048*78125)
E = T//256
X = (0, 25, 75, 100)
BASE = tuple(w*(T//960) for w in (480, 486, 498, 504))


def nearest(t):
    return (t + T//2)//T


def infer(marks, widths, path):
    if widths is None or None in marks or len(marks) != 4:
        return None
    c = [m*T - F*t for m, t in zip(marks, path)]
    return max(a-w for a, w in zip(c, widths)), min(a+w for a, w in zip(c, widths))


def call(v, span, pad):
    if span is None or pad is None or span[0] >= span[1]:
        return 0
    return int(v-pad > span[1]) - int(v+pad < span[0])


def recount(split, radius, age, den, phases, steps, gaps):
    path = [(abs(radius-x)-radius)*T//1500 for x in X]
    h0 = age*T
    h = E + h0//den + 8*E//(78125*den)
    smooth = [w + (T//960)*(-(-(h0-t)*960//(den*T))) if x else w
              for x, t, w in zip(X, path, BASE)]
    totals = [[0]*9 for _ in range(5)]
    worst = [None]*5
    # Step location in units of 1/120 s before arrival, amplitude in 1/16 sample.
    schedules = [(0, 0)] + [(p, sign*a) for p, sign, a in product((7, 4, 1), (-1, 1), steps)]
    for location, amplitude in schedules:
        cut, a = -location*T//120, amplitude*T//16
        before = [t < cut and a != 0 for t in path]
        assert sum(before) == {0: 0, 7: 1, 4: 2, 1: 3}[location]
        wide = [w + abs(a)*int(x != 0) for w, x in zip(smooth, X)]
        label = [w + abs(a)*b for w, b in zip(smooth, before)]
        rules = ((BASE, E+abs(a)), (smooth, h+abs(a)), (smooth, h), (wide, h), (label, h))
        counts = [[0]*9 for _ in rules]
        for s, r, u in product(phases, (-1, 1), (-1, 1)):
            # Start all clocks with the same fractional offset. Advance from alignment.
            origin = (s-a) % T

            def stamp(t, sign):
                return origin + F*(h0+t) + sign*((h0+t)//den) + (a if t >= cut else 0)

            raw = [nearest(stamp(t, sign)) for t, sign in zip(path, (0, r, -r, r))]
            m = tuple(value-raw[0] for value in raw)
            assert stamp(0, 0) - raw[0]*T == s
            spans = [infer(m, widths, path) for widths, _ in rules]
            for i, j in ((0, 1), (1, 2), (2, 4), (4, 3)):
                assert spans[j][0] <= spans[i][0] and spans[j][1] >= spans[i][1]
            for i, (low, high) in enumerate(spans):
                counts[i][0] += 1
                counts[i][1] += low >= high
                counts[i][2] += not low <= s < high
            for gap in gaps:
                dt = gap*E//F
                assert not a or dt >= cut
                v = stamp(dt, u) - raw[0]*T
                answers = []
                for i, (widths, pad) in enumerate(rules):
                    ans = call(v, spans[i], pad)
                    answers.append(ans)
                    wrong = ans != 0 and ans*gap <= 0
                    cert = False
                    if ans > 0 and gap <= 0:
                        # Independent triangle upper bound. Nonempty axis gives a witness.
                        bound = min(mk*T + w + F*x*T//1500 for mk, w, x in zip(m, widths, X))
                        cert = spans[i][0] < spans[i][1] and v-pad > bound
                        assert cert
                    if wrong and (worst[i] is None or abs(gap) > abs(worst[i][0])):
                        worst[i] = (gap, location, amplitude, s*64//T, r, u, m, ans)
                    row = counts[i]
                    row[3] += 1
                    row[4] += ans != 0
                    row[5] += ans == 0
                    row[6] += wrong
                    row[7] += ans != 0 and abs(gap) <= 1
                    row[8] += cert
                assert not answers[3] or answers[3] == answers[4]
                assert not answers[1] or answers[1] == answers[2]
                if not a:
                    assert len(set(answers[1:])) == 1
        for i, row in enumerate(counts):
            print("STRATUM", split, i+1, location, amplitude, *row)
            totals[i] = [x+y for x, y in zip(totals[i], row)]
    for i, row in enumerate(totals):
        assert row[0] == 3200 and row[3] == row[4]+row[5] == 41600
        print("TOTAL", split, i+1, *row)
        print("WORST", split, i+1, worst[i])
        if i >= 3:
            assert row[4] and not (row[2] or row[6] or row[7])


if __name__ == "__main__":
    assert nearest(-T//2) == 0 and nearest(T//2) == 1
    assert call(-9, (0, 1), 9) == call(10, (0, 1), 9) == 0
    assert call(100, (0, 0), 1) == call(100, (0, 1), None) == 0
    assert call(100, infer((0, 1, None, 2), BASE, X), 1) == 0
    assert call(100, infer((0, 1, 2, 3), None, X), 1) == 0
    print("Counts: acoustic empty excluded N D refused errors protected cert")
    print("Strata: time before arrival /120, step /16. Worst: gap /256, time, step, phase /64, r, u, marks, sign.")
    recount("primary", 1000, 16, 1024, [i*T//32 for i in range(-16, 16)],
            (2, 4, 8, 16), (0, 1, -1, 2, -2, 16, -16, 64, -64, 192, -192, 512, -512))
    recount("sensitivity", 2125, 48, 2048, [(2*i+1)*T//64 for i in range(-16, 16)],
            (3, 6, 12, 20), (0, 1, -1, 3, -3, 8, -8, 32, -32, 160, -160, 768, -768))
