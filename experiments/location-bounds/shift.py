"""One-sample displacement of just the third arrival, with no rematching."""

from collections import Counter

from angles import envelope
from ranges import extent


def displacement(rows, full):
    for step in (-1, 1):
        count = Counter()
        for m in rows:
            changed = (0, m[1], m[2] + step, m[3])
            span = extent(changed)
            if span is None:
                count["rejected"] += 1
                continue
            count["strict" if span.strict else "boundary"] += 1
            arc = envelope(changed, 30, span)
            if arc.high[1] < full[m].low[0] or full[m].high[1] < arc.low[0]:
                count["disjoint"] += 1
        assert sum(count[k] for k in ("rejected", "strict", "boundary")) == len(rows)
        print("third shift", step, "N", len(rows), "rejected strict boundary",
              count["rejected"], count["strict"], count["boundary"],
              "provably disjoint from original", count["disjoint"])
