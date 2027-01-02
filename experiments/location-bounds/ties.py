"""Reconstruct the twelve equality-only marks without inferring a clock phase."""

from fractions import Fraction as F

from angles import envelope
from inventory import L, X


def boundary(edges):
    assert set(edges) == {(0, s-h, -h, s) for s in (-1, 1) for h in range(1, 7)}
    print("closed only: marks, metres, alpha degrees")
    for m, span in edges.items():
        h, sign = -m[2]*60, m[3]
        r = F(3*L*L + 16*h*h, 32*h)
        # Both opposite endpoint inequalities must tie, so z=L/2.
        assert span.near == span.far == r*r and not span.strict
        c = -L / (2*r)
        true = [30*sign, 30*sign-h, 30*sign-h, 30*sign]
        for x, t, mark in zip(X, true, m):
            assert (r + t - true[0])**2 == r*r + 2*r*c*x + x*x
            assert abs(60*mark-t) == 30
        assert true[0] == true[3] and m[0] != m[3]
        arc = envelope(m, 30, span)
        assert arc.contains(c)
        assert arc.high[1]-arc.low[0] <= 4
        print(*m, 100*r/L, f"{arc.degrees()[0]:.10f}")
