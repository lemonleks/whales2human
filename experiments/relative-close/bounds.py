"""Post-score bound for two free factors on the verified private score table."""
import csv
import math
import sys
from collections import Counter

import numpy as np


def optimum(b, y, w, lo=0., hi=math.inf):
    # Fit the factor through the origin, then evaluate its actual error.
    mass = w @ (b*b)
    factor = min(hi, max(lo, (w @ (b*y))/mass)) if mass else 1.
    loss = w @ (factor*b-y)**2
    # Independent quadratic from three directly evaluated losses, centered on 1.
    left, center, right = (math.fsum(wi*(k*bi-yi)**2 for wi, bi, yi in zip(w, b, y))
                           for k in (0, 1, 2))
    slope = (right-left)/2
    cost = (right+left)/2-center
    delta = min(hi-1, max(lo-1, -slope/(2*cost))) if cost > 0 else 0.
    if not math.isclose(loss, center+delta*(slope+delta*cost), abs_tol=1e-12, rel_tol=1e-12):
        raise ValueError('Loss checks disagree')
    return factor, loss


def bound(rows, omit):
    cases = [r for r in rows if r['block'] != omit]
    counts = Counter(r['block'] for r in cases)
    w = np.array([1/(len(counts)*counts[r['block']]) for r in cases])
    b, y, d = (np.array([float(r[k]) for r in cases]) for k in ('b', 'y', 'D'))
    if set(d) != {-1, 1}:
        raise ValueError('Expected just the two observed signs')
    base = w @ (b-y)**2
    common, pooled = optimum(b, y, w)
    forecasts = []
    for limited in (True, False):
        factors, loss = [], 0.
        for sign, limits in [(1, (1., 2.)), (-1, (0., 1.))]:
            mask = d == sign
            factor, part = optimum(b[mask], y[mask], w[mask], *(limits if limited else ()))
            factors.append(factor)
            loss += part
        forecasts.extend([*factors, 100*(base-loss)/base])
    print(omit or 'all', len(cases), *(f'{x:.7f}' for x in
          [base, common, 100*(base-pooled)/base, *forecasts, 100*(pooled-loss)/base]))


if __name__ == '__main__':
    with open(sys.argv[1], newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    print('omit n MSE pooled-factor gain% directed+ directed- gain% free+ free- gain% extra%')
    for omit in [None, *sorted({r['block'] for r in rows})]:
        bound(rows, omit)
