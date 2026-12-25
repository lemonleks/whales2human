"""Written after two reviews of the first result.   python3 again.py FOLDER [worlds of part 1] [worlds of part 3]

1. The published measure (a lunge of the other whale within 5 s, all lunges of the events) on five steps, with the clocks as they are and
   with one shift per pair and event, the best of up to 5 s or up to 30 s in steps of 0.5 s, searched in every chance world too:
     apart  the second whale's record moved by 3 to 30 minutes
     start  only the start of every dive is real: its lunges are those of another dive of the same whale (one of the ten nearest in number)
     order  first and last lunge of every dive are real, the pauses between stand in another order
     shape  the same, with the pattern of another dive stretched between them
     real
2. All pairs of whales that dived together outside their listed times: when, how far apart in depth.
3. The planned count of step.py with a gap of exactly 2.0 s counted as within 2 s, with and without the shift, and the events of group 4 alone."""
import sys
import numpy as np
import rows as R
from ladder import world
from step import near, test, groups, LAGS

data, cache = R.load(sys.argv[1])
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
m = int(sys.argv[3]) if len(sys.argv) > 3 else 4999
rng = np.random.default_rng(2749)
WITHIN = 5.001  # times stand on a grid of 0.1 s: a gap of exactly 5 s counts, whatever the rounding
SEARCH = {"as they are": np.array([0.]), "up to 5 s": np.arange(-5, 5.01, .5), "up to 30 s": np.arange(-30, 30.01, .5)}
KINDS = ("apart", "start", "order", "shape", "real")


def hits(a, b):
    """Share of all lunges with one of the other whale near, for the best shift of each search."""
    if min(len(a), len(b)) < 2:
        return np.zeros(3)
    c = np.array([(near(a, b + s) <= WITHIN).sum() + (near(b + s, a) <= WITHIN).sum() for s in SEARCH["up to 30 s"]])
    return np.array([c[60], c[50:71].max(), c.max()]) / (len(a) + len(b))


def start(t, dives):
    """Every dive keeps its start and gets the lunges of another dive of the same whale."""
    r = [(a, t[(t >= a) & (t <= b)]) for a, b in dives]
    r = [q for q in r if len(q[1])]
    if len(r) < 2:
        return t
    size, out = np.array([len(q[1]) for q in r]), [np.setdiff1d(t, np.concatenate([q[1] for q in r]))]
    for k, (a, _) in enumerate(r):
        o = [j for j in np.argsort(np.abs(size - size[k]) + rng.random(len(r)) * .5) if j != k][:10]
        j = o[rng.integers(len(o))]
        out.append(r[j][1] - r[j][0] + a)
    return np.sort(np.concatenate(out))


when = {e: (R.clock(s), R.clock(s) + 60 * w) for e, s, w, _ in R.EVENTS}
table, stay, everyone = {}, 0, 0
for e in data:
    lo, hi = when[e["event"]]
    x, y = (cache[k] for k in e["names"])
    cut = lambda w, off=0.: (w["t"] + off)[(w["t"] + off >= lo) & (w["t"] + off <= hi)]
    dive = lambda w: w["dives"][(w["dives"][:, 1] >= lo) & (w["dives"][:, 0] <= hi)]
    a, b, da, db = cut(x), cut(y), dive(x), dive(y)
    v = {k: np.zeros(3) for k in KINDS}
    v["real"] = hits(a, b)
    for _ in range(n):
        v["apart"] += hits(a, cut(y, rng.uniform(180, 1800) * rng.choice([-1, 1]))) / n
        v["start"] += hits(start(a, da), start(b, db)) / n
        for k in ("order", "shape"):
            v[k] += hits(world(a, da, k, rng), world(b, db, k, rng)) / n
    for t, d in ((a, da), (b, db)):
        inner = sum(max(0, ((t >= p) & (t <= q)).sum() - 2) for p, q in d)
        stay, everyone = stay + len(t) - inner, everyone + len(t)
    for g in (e["group"], "all"):
        s = table.setdefault(g, dict(n=0, **{k: np.zeros(3) for k in KINDS}))
        s["n"] += len(a) + len(b)
        for k in KINDS:
            s[k] = s[k] + v[k] * (len(a) + len(b))
print("1. a lunge of the other whale within 5 s, all lunges;", n, "worlds")
print("   lunges that the worlds 'order' and 'shape' leave where they were: %d of %d" % (stay, everyone))
for i, name in enumerate(SEARCH):
    print("  clocks", name, "| group, lunges,", ", ".join(KINDS))
    for g, s in sorted(table.items()):
        print("   ", g, s["n"], *("%.3f" % (s[k][i] / s["n"]) for k in KINDS))

print("2. common dives with 3 or more lunges of both whales, more than 10 minutes outside their listed company, pairs with 30 or more inner lunges")
listed = [(R.clock(s), R.clock(s) + 60 * k, set(w.split())) for _, s, k, w in R.EVENTS]
names = sorted(cache)
for i, p in enumerate(names):
    for q in names[i + 1:]:
        own = [(lo, hi) for lo, hi, w in listed if p in w and q in w]
        r = []
        for u, v in R.pair_dives(cache[p], cache[q], 0, 1e12)[0]:
            if any(lo - 600 <= u[0] <= hi + 600 for lo, hi in own):
                continue
            (ta, za), (tb, zb) = R.inside(cache[p], u), R.inside(cache[q], v)
            if min(len(ta), len(tb)) >= 3:
                r.append((u[0], len(ta) + len(tb) - 4, abs(za.mean() - zb.mean()), abs(v[0] - u[0])))
        if sum(k[1] for k in r) < 30:
            continue
        r = np.array(r)
        gap = np.array([min([max(lo - t, t - hi) for lo, hi in own] or [np.nan]) for t in r[:, 0]]) / 60
        print("  ", p[2:], q[2:], "| dives", len(r), "inner lunges", int(r[:, 1].sum()), "| over %.1f h |" % (np.ptp(r[:, 0]) / 3600),
              "minutes from listed company: %.0f to %.0f" % (gap.min(), gap.max()) if own else "never listed together",
              "| median distance in mean depth of the lunges %.1f m | starts of the two dives apart: median %.1f s, at most %.1f s" % (np.median(r[:, 2]), np.median(r[:, 3]), r[:, 3].max()))

print("3. the planned count, a gap of exactly 2.0 s counts;", m, "worlds")
part = [("group " + g, p) for g, p in sorted(groups(data).items()) if g in "3456"]
part[2:2] = [("  event " + v, [e["rows"] for e in data if e["event"] == v and len(e["rows"]) >= 2]) for v in "DEF"]
for title, lags in (("best shift up to 5 s", LAGS), ("no shift", np.array([0.]))):
    print("  " + title)
    for name, p in part:
        o = test(p, m, np.random.default_rng(2749), 2.001, lags)
        print("    %-9s dives %3d inner %4d real %.3f |" % (name, o["dives"], o["total"], o["real"]),
              " | ".join("%s %.3f tied %+.4f (%+.3f to %+.3f) p %.4f" % (k, o[k]["chance"], o[k]["tied"], o[k]["low"], o[k]["high"], o[k]["p"]) for k in ("order", "shape")), flush=True)
