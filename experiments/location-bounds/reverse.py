"""Compare every grid classification and shifted case to the earlier reverse elimination."""

from collections import Counter

from inventory import PRIOR, grid, observations
from ranges import extent


def reverse_check(w):
    rows, edges = {}, {}
    total = Counter()
    for m in grid(w):
        code = PRIOR["reverse"](observations(m), w)
        span = extent(m, w)
        assert code == (0 if span is None else 1 + span.strict), (m, code, span)
        if code:
            (rows if code == 2 else edges)[m] = span
        total[code] += 1
    print("w", w/60, "reverse order impossible/boundary/strict", *(total[j] for j in range(3)))
    if w == 30:
        for step in (-1, 1):
            values = Counter()
            for m in rows:
                changed = (0, m[1], m[2] + step, m[3])
                code = PRIOR["reverse"](observations(changed), w)
                span = extent(changed, w)
                assert code == (0 if span is None else 1 + span.strict)
                values[code] += 1
            print("shift", step, "reverse order", *(values[j] for j in range(3)))
    return rows, edges
