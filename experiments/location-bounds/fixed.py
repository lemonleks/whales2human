"""Known-range subsets. Every comparison uses identical four-mark cases."""

from collections import Counter
from statistics import median

from angles import ENDS, fixed, envelope
from degree import decision
from inventory import L


def summarize(label, arcs):
    tally = Counter(decision(arc) for arc in arcs.values())
    sides = Counter(arc.side() for arc in arcs.values())
    print(label, "N", len(arcs), "one degree yes/no/unresolved", tally[True],
          tally[False], tally[None], "side +/-/abstain", sides[1], sides[-1], sides[0])
    if not arcs:
        return
    widths = {m: a.width() for m, a in arcs.items()}
    key = max(widths, key=widths.get)
    print("width median/max", f"{median(widths.values()):.8f}", f"{widths[key]:.8f}",
          "example", *key, "degrees", *(f"{v:.8f}" for v in arcs[key].degrees()))


def nested(small, big):
    # Outer brackets must allow containment despite two units of enclosure.
    assert small.low[1] >= big.low[0] and small.high[0] <= big.high[1]


def known(rows, w):
    for radius in (10, 20, 100):
        squared = (radius * L)**2
        four, ends, free = {}, {}, {}
        for m, span in rows.items():
            if squared < span.near or span.far is not None and squared > span.far:
                continue
            four[m] = fixed(m, w, squared)
            ends[m] = fixed(m, w, squared, ENDS)
            free[m] = envelope(m, w, span)
            nested(four[m], ends[m])
            nested(four[m], free[m])
        print("known metres", 100*radius, "infeasible", len(rows)-len(four))
        summarize("fixed endpoints", ends)
        summarize("fixed four", four)
        summarize("free four on these marks", free)
        lost = [m for m in four if decision(four[m]) and not decision(free[m])]
        print("lost one degree by freeing range", len(lost), "first", lost[:1])
