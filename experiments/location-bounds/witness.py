"""Check each angular endpoint against the original four timing boxes."""

from math import acos, degrees

from angles import ENDS, FOUR, THREE, P, envelope, fixed
from cartesian import SCALE, TOL, radius, violation
from degree import decision
from drop import reduced
from free import endpoint
from inventory import L, observations

assert P == SCALE


def witness(arc, near, far, m, w, use):
    for c, squared, sign in ((arc.low[0], near, -1), (arc.high[1], far, 1)):
        r = radius(squared) if squared is not None else None
        gap, _ = violation(r, c, m, w, use)
        assert gap <= TOL, (m, c, squared, gap)
        # One trillionth in cosine farther out must break a timing box
        # or leave the physical axis interval.
        other = c + sign * (SCALE // 10**12)
        if abs(other) <= SCALE:
            gap, direction = violation(r, other, m, w, use)
            assert gap > TOL and sign*direction < 0, (m, c, other)
    width = degrees(acos(arc.low[0]/P) - acos(arc.high[1]/P))
    assert abs(width-1) > 1e-8 and decision(arc) == (width < 1)
    return int(width < 1)


def check_angles(rows, w):
    from ranges import extent
    hits = 0
    known = [0, 0, 0]
    four = [0, 0, 0]
    pairs = {}
    for mark, span in rows.items():
        m = observations(mark)
        arc = envelope(mark, w, span)
        hits += witness(arc, span.near, span.far, m, w, FOUR)
        if mark[3] not in pairs:
            pairs[mark[3]] = extent(mark, w, ENDS)
        edge = pairs[mark[3]]
        witness(endpoint(mark[3], w), edge.near, edge.far, m, w, ENDS)
        if w != 30:
            continue
        fewer, short = reduced(mark[1], mark[3], w)
        witness(short, fewer.near, fewer.far, m, w, THREE)
        for j, k in enumerate((10, 20, 100)):
            q = (k*L)**2
            if span.near <= q and (span.far is None or q <= span.far):
                known[j] += 1
                four[j] += witness(fixed(mark, w, q), q, q, m, w, FOUR)
                witness(fixed(mark, w, q, ENDS), q, q, m, w, ENDS)
    print("w", w/60, "checked strict marks", len(rows), "four within degree", hits)
    if w == 30:
        print("fixed range counts", known, "four within degree", four)
