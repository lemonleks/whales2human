"""Rebuild the T-5041 panels and the relaxed static opportunities."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "race-update"))
from panel import Panel, setup
from repeats import candidates, rescan, aging


def eligibility(k, record):
    last = max(v.t for v in k.home.codas if not v.focal and v.t <= k.t+1)
    age = k.t + 1 - last
    assert float(age) == min(a for v, (a, _) in record[3].items() if v != 1)
    return max(Decimal(0), Decimal(".010")-age), min(Decimal(9), 15-age)


def tables(args):
    for name in ("original", "both", "s01-time"):
        with TemporaryDirectory() as tmp:
            p = Panel(args, Path(tmp), name)
            events = candidates(p)
            assert events == rescan(p)
            grids = p.clocks()
            ranges = {}
            tally = {date: Counter() for date in p.study.dates}
            for key, k in p.cases.items():
                a, b = ranges[key] = eligibility(k, p.rows_by_id[key])
                counts = tally[k.date]
                counts["first"] += 1
                if k.y is not None:
                    label = "joined" if k.cue else "plain"
                    counts[label] += 1
                    counts[label+"C"] += k.y
                e = events[key]
                if isinstance(e, str):
                    counts[e] += 1
                    continue
                other, r, _, support, *_ = e
                assert a <= r <= b
                for l, v in zip(grids[key], grids[other]):
                    aging(l, v, float(r)+1)
                counts["supported" if support else "end"] += 1
            yield p, grids, ranges, tally


def opportunities(grid, window, law, order):
    """W density, conditional on its rank column when using the published law."""
    lo, hi = map(float, window)
    if hi <= lo:
        return 0., 0.
    t, rates = grid
    cum = np.c_[np.zeros(2), np.cumsum(rates*np.diff(t), axis=1)]
    w, c = -np.expm1(-cum[:, -1])
    cuts = np.r_[lo, hi, t, t-1]
    if law is not None:
        weight, pi, free = law
        n = pi.shape[1]
        for shift, prob, curve in zip((0, 1), (w, c), cum):
            cut = np.interp(-np.log1p(-prob*np.arange(1, n)/n), curve, t)
            cuts = np.r_[cuts, cut-shift]
    cuts = np.unique(cuts[(cuts >= lo) & (cuts <= hi)])
    x, dx = cuts[:-1], np.diff(cuts)
    # Integration against the unconditional W density, with every non-return
    # of C counted in the static opportunity.
    nodes, weights = np.polynomial.legendre.leggauss(order)
    q = (x[:, None] + dx[:, None]*((1+nodes)/2)).ravel()
    h = np.interp(q, t, cum[0])
    g = np.interp(q+1, t, cum[1])
    rate = rates[0, np.searchsorted(t, x, side="right")-1]
    mass = np.exp(-h)*((rate*dx)[:, None]*(weights/2)).ravel()
    ind = mass @ np.exp(-g)
    # Direct integration with the sum of the two local rates.
    total = rate + rates[1, np.searchsorted(t-1, x, side="right")-1]
    initial = np.exp(-np.interp(x, t, cum[0])-np.interp(x+1, t, cum[1]))
    exact = initial @ (rate * np.divide(-np.expm1(-total*dx), total,
                                       out=np.zeros_like(dx), where=total > 0))
    assert abs(ind-exact) < 1e-10
    if law is None:
        return ind, 0.
    rows = np.clip(np.floor(-np.expm1(-h)*n/w).astype(int), 0, n-1)
    threshold = -np.expm1(-g)*n/c
    tail = weight @ np.clip(pi[:, rows]+1-threshold, 0., 1.)
    return ind, mass @ ((1-free)*(1-c)+c*tail)+free*ind


def totals(tally, omit):
    return sum((v for d, v in tally.items() if d != omit), Counter())
