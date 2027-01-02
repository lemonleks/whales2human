"""Forward positive controls on the published physical grid."""

from fractions import Fraction as F

from angles import fixed, envelope
from inventory import L, X, OLD


def controls(rows, w):
    count = 0
    distinct = set()
    for multiple in (10, 11, 20, 100):
        r = multiple * L
        for i in range(-100, 101):
            final = F(i*L, 100)
            c = ((r+final)**2 - r*r - L*L) / (2*r*L)
            assert -1 <= c <= 1
            for phase in range(0, 60, 6):
                raw = [OLD["round_mark"](r, final, j, phase) for j in (0, 1, 3, 4)]
                marks = tuple(t-raw[0] for t in raw)
                # Reconstruct each unrounded squared distance independently.
                for t, x in zip(raw, X):
                    centre = 60*t + r - phase
                    assert (centre-30)**2 <= r*r + 2*r*x*c + x*x < (centre+30)**2
                span = rows[marks]
                assert span.near <= r*r and (span.far is None or r*r <= span.far)
                assert fixed(marks, w, r*r).contains(c)
                assert envelope(marks, w, span).contains(c)
                count += 1
                distinct.add(marks)
    assert count == 8040
    print("w", w/60, "forward controls", count, "distinct tuples", len(distinct),
          "excluded angle or range", 0)
