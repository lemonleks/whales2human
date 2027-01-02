"""Decompose the group-averaged loss, retaining within-group denominators."""
from math import isclose
from forecast import by, errors, score


def decompose(fit, rows):
    groups = by(rows)
    total = 0.0
    print("opening speed n events mass rate midpoint midpoint-minus-rate gain")
    for key, (base, split) in fit.items():
        cell = [r for r in rows if (r.sharp, r.quick) == key]
        if not cell:
            continue
        weights = [1 / (len(groups) * len(groups[r.group])) for r in cell]
        mass = sum(weights)
        rate = sum(r.seven * w for r, w in zip(cell, weights)) / mass
        midpoint = (base + split) / 2
        # The two losses cross at the midpoint of the two assigned probabilities.
        gain = 2 * mass * (split - base) * (rate - midpoint)
        direct = sum((x - y) * w for (x, y), w in
                     zip((errors(fit, r) for r in cell), weights))
        assert isclose(gain, direct, abs_tol=1e-14)
        print("sharp" if key[0] else "mild", "quick" if key[1] else "slow",
              len(cell), sum(r.seven for r in cell),
              "%.7f %.7f %.7f %+.7f %+.8f" % (mass, rate, midpoint, midpoint-rate, gain))
        total += gain
    assert isclose(total, score(fit, rows)[2], abs_tol=1e-14)
