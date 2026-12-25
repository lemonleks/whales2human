"""The published measure (a lunge of the other whale within 5 s, clocks as they are, all lunges of the event) on four steps:
apart: the other whale's record moved by 3 to 30 minutes; order and shape: dives kept, inner lunges by chance; real."""
import sys
import numpy as np
from rows import load, EVENTS, clock, LEAST
from step import Side, near


def world(t, dives, kind, rng):
    """All lunges of one whale, with the inner ones of every dive of three or more lunges replaced."""
    rows = [t[(t >= a) & (t <= b)] for a, b in dives]
    rows = [r for r in rows if len(r) >= LEAST]
    if len(rows) < 2:
        return t
    rest = np.setdiff1d(t, np.concatenate(rows))
    s = Side(rows, [0.0] * len(rows))
    new = getattr(s, kind)(rng) - 1e4 * s.row
    return np.sort(np.concatenate([rest, new]))


def both(ta, tb, wide):
    return (near(ta, tb) <= wide).sum() + (near(tb, ta) <= wide).sum()


if __name__ == "__main__":
    data, cache = load(sys.argv[1])
    n = int(sys.argv[2])
    rng = np.random.default_rng(5)
    when = {e: (clock(s), clock(s) + 60 * m) for e, s, m, _ in EVENTS}
    for wide in (5.0, 2.0, 1.0):
        table = {}
        for e in data:
            lo, hi = when[e["event"]]
            x, y = (cache[k] for k in e["names"])
            cut = lambda w, off=0.0: (w["t"] + off)[(w["t"] + off >= lo) & (w["t"] + off <= hi)]
            ta, tb = cut(x), cut(y)
            dive = lambda w: w["dives"][(w["dives"][:, 1] >= lo) & (w["dives"][:, 0] <= hi)]
            v = dict(real=[both(ta, tb, wide)], apart=[], order=[], shape=[])
            for _ in range(n):
                off = rng.uniform(180, 1800) * rng.choice([-1, 1])
                m = cut(y, off)
                v["apart"].append(both(ta, m, wide) * (len(ta) + len(tb)) / (len(ta) + len(m)) if len(m) > 1 else 0)
                for kind in ("order", "shape"):
                    v[kind].append(both(world(ta, dive(x), kind, rng), world(tb, dive(y), kind, rng), wide))
            for g in (e["group"], "all"):
                t = table.setdefault(g, dict(n=0, real=0, apart=0, order=0, shape=0))
                t["n"] += len(ta) + len(tb)
                for k in ("real", "apart", "order", "shape"):
                    t[k] += np.mean(v[k])
        print("within %g s: group, lunges, apart, order, shape, real" % wide)
        for g, t in sorted(table.items()):
            print("  ", g, t["n"], *("%.3f" % (t[k] / t["n"]) for k in ("apart", "order", "shape", "real")), flush=True)
