"""Two small counts made after the review. python3 -I readings.py xdata.txt"""
import importlib.util
import os
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("ape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ape.py"))
ape = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ape)
t = ape.Table(sys.argv[1])

print("mirror (yelp minus peep, change before the call), two readings of 'within 60 s'")
for name, limit in (("under 60 s, as in ape.py", 59.999), ("60 s included", 60)):
    t.prev[:] = -1
    for i in range(1, len(t.R)):
        if t.day[i] == t.day[i - 1] and t.caller[i] == t.caller[i - 1] and t.T[i - 1] < 120 \
                and abs((t.min[i] - t.min[i - 1]) * 60 - t.T[i - 1]) <= limit:
            t.prev[i] = i - 1
    r, p, X, Z, day = t.before()
    print("  pairs %d, scored %d" % ((t.prev >= 0).sum(), len(r)))
    ape.line(name, ape.Fit(X, Z, day)(t.out["change"][p]))

bout, ok = ape.bouts(t), t.ok
kinds = [set(t.kind[ok & (bout == b)]) for b in sorted(set(bout[ok]))]
print("ten-minute stretches: %d; with a yelp and a peep: %d; with a peep-yelp and a peep: %d" % (
    len(kinds), sum({"ye", "pe"} <= k for k in kinds), sum({"py", "pe"} <= k for k in kinds)))

size = np.array([np.ptp(t.min[ok & (bout == b)]) for b in sorted(set(bout[ok]))])
many = np.array([(ok & (bout == b)).sum() > 1 for b in sorted(set(bout[ok]))])
print("a stretch is a chain of calls with at most 10 minutes between neighbours. First to last call, stretches of two and more "
      "calls (%d): median %d minutes, 90%% up to %d, longest %d" % (many.sum(), np.median(size[many]), np.quantile(size[many], 0.9), size.max()))

print("without what the others were doing (8 terms after the 3 for the length of the follow), after and before the call")
t = ape.Table(sys.argv[1])
r, X, Z, day = t.after()
a = ape.Fit(X, np.delete(Z, np.arange(3, 11), 1), day)(t.out["change"][r])
r, p, X, Z, day = t.before()
b = ape.Fit(X, np.delete(Z, np.arange(3, 11), 1), day)(t.out["change"][p])
ape.line("after", a)
ape.line("before", b)
print("  the rule would say", ape.verdict(a, b))
