"""Separate knowledge of the clock phase from knowledge of range."""

from fractions import Fraction as F
from math import cos, radians, sqrt

from angles import Arc, fixed, limits, envelope
from fixed import nested
from inventory import FLOOR, X
from ranges import extent


def phase_example():
    m = (0, 163, 488, 651)
    r = FLOOR
    # Fix the centre of receiver zero at +0.1 sample, with zero width.
    adjusted = (F(1, 10), *m[1:])
    phase = Arc(*limits(adjusted, 30, r*r, widths=(0, 30, 30, 30)))
    known = fixed(m, 30, r*r)
    free = envelope(m, 30, extent(m))
    nested(phase, known)
    nested(known, free)
    for alpha in (0.1, 2.5):
        times = [(6 + sqrt(r*r + 2*r*x*cos(radians(alpha)) + x*x) - r)/60 for x in X]
        assert all(abs(t-mark) < .5 for t, mark in zip(times, m))
        assert phase.degrees()[0] < alpha < phase.degrees()[1]
        print("known example", alpha, *(f"{t:.7f}" for t in times))
    for label, arc in (("range and phase", phase), ("range only", known), ("neither", free)):
        print(label, "degrees", *(f"{t:.10f}" for t in arc.degrees()))
