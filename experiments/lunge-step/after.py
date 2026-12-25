"""Chosen after the score, to break it. Nothing here votes."""
import sys
import numpy as np
import rows as R
from step import test, sides, near, groups

F, N = sys.argv[1], int(sys.argv[2])
WIDE_LAGS = np.arange(-30, 30.01, 0.5)


def line(name, pairs, lags=np.arange(-5, 5.01, .5), wide=2.0):
    pairs = [p for p in pairs if len(p) >= 2]
    if not pairs:
        return
    o = test(pairs, N, np.random.default_rng(11), wide, lags)
    print("  %-34s dives %3d inner %4d real %.3f" % (name, o["dives"], o["total"], o["real"]),
          " ".join("%s %.3f tied %+.3f (%+.2f to %+.2f) p %.4f" % (k, o[k]["chance"], o[k]["tied"], o[k]["low"], o[k]["high"], o[k]["p"]) for k in ("order", "shape")), "lags", o["lags"], flush=True)


np.seterr(all="ignore")  # events with two or three dives have no usable limits
data, cache = R.load(F)
part = sys.argv[3].split(",") if len(sys.argv) > 3 else ["events", "curve", "wide", "dive", "apart", "size"]
if "events" in part:
    print("each event and pair alone, shift within 5 s")
    for e in data:
        line(e["event"] + " " + " ".join(x[2:] for x in e["names"]), [e["rows"]])
if "curve" in part:
    print("inner lunges with one of the other within 2 s, by shift of the second whale's clock (s), planned dives, no chance taken off")
    for e in data:
        if sum(len(r["a"]) + len(r["b"]) - 4 for r in e["rows"]) >= 60:
            a, b = sides(e["rows"])
            print("  " + e["event"], *("%g:%.2f" % (g, (((near(a.t, b.t + g) <= 2) & a.inner).sum() + ((near(b.t + g, a.t) <= 2) & b.inner).sum()) / (a.inner.sum() + b.inner.sum())) for g in np.arange(-20, 20.1, 2)))
if "wide" in part:
    print("the vote with the shift searched within 30 s")
    for g, p in sorted(groups(data).items()):
        line("group " + g, p, WIDE_LAGS)
if "size" in part:
    print("deep or shallow (mean depth of the lunges of the first whale), and at least 5 lunges each")
    for g, p in sorted(groups(data).items()):
        line("group %s, 30 m or deeper" % g, [[r for r in q if r["za"].mean() >= 30] for q in p])
        line("group %s, shallower" % g, [[r for r in q if r["za"].mean() < 30] for q in p])
        line("group %s, 5 lunges and more" % g, [[r for r in q if min(len(r["a"]), len(r["b"])) >= 5] for q in p])
if "dive" in part:
    for s, t in ((1.0, 30.0), (3.0, 30.0), (2.0, 10.0)):
        R.SURFACE, R.TOGETHER = s, t
        print("surface at %g m, dives begun within %g s" % (s, t))
        for g, p in sorted(groups(R.load(F)[0]).items()):
            line("group " + g, p)
    R.SURFACE, R.TOGETHER = 2.0, 30.0
if "apart" in part:
    print("control: whales with tags on at the same time outside every event, dives that begin within 30 s of each other")
    ev = [(R.clock(s), R.clock(s) + 60 * m, set(n.split())) for _, s, m, n in R.EVENTS]
    names = sorted(cache)
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            pairs, _, _ = R.pair_dives(cache[x], cache[y], 0, 1e12)
            rows = []
            for da, db in pairs:
                if any(x in n and y in n and lo - 600 <= da[0] <= hi + 600 for lo, hi, n in ev):
                    continue
                a, b = R.inside(cache[x], da)[0], R.inside(cache[y], db)[0]
                if min(len(a), len(b)) >= 3:
                    rows.append(dict(a=a, b=b))
            if sum(len(r["a"]) + len(r["b"]) - 4 for r in rows) >= 30:
                line(x[2:] + " " + y[2:], [rows])
                line("   the same, shift within 30 s", [rows], WIDE_LAGS)
