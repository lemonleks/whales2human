"""Remove only the 75 m channel, without selecting cases on the smaller array."""

from functools import lru_cache

from angles import THREE, envelope
from degree import decision
from fixed import nested, summarize
from ranges import extent


@lru_cache(maxsize=20000)
def reduced(k, n, w):
    m = (0, k, 0, n)
    r = extent(m, w, THREE)
    return r, envelope(m, w, r, THREE)


def missing(rows, w, full, ends):
    arcs = {}
    unbounded = 0
    for m, span in rows.items():
        smaller, arcs[m] = reduced(m[1], m[3], w)
        assert smaller.near <= span.near
        if smaller.far is not None:
            assert span.far is not None and span.far <= smaller.far
        else:
            unbounded += 1
        nested(full[m], arcs[m])
        nested(arcs[m], ends[m])
    summarize("without 75 m", arcs)
    lost = [m for m in rows if decision(full[m]) and not decision(arcs[m])]
    print("unbounded", unbounded, "lost degree", len(lost), "first", lost[:1])
