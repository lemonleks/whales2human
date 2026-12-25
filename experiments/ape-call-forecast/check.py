"""Checks chosen AFTER the score. python3 -I check.py xdata.txt [tries]"""
import collections
import importlib.util
import os
import sys

import numpy as np
from scipy import stats

spec = importlib.util.spec_from_file_location("ape", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ape.py"))
ape = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ape)
t = ape.Table(sys.argv[1])
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
r, X, Z, day = t.after()
rb, pb, Xb, Zb, dayb = t.before()
y = t.out["change"][r]
bout = ape.bouts(t)


def show(name, X, Z, day, y, extra=""):
    f = ape.Fit(X, Z, day)(y)
    print("%-52s n %3d | yelp %+.3f p %.3f | peep-yelp %+.3f (%+.3f to %+.3f) p %.3f | all kinds p %.3f %s" % (
        name, len(y), f["b"][0], f["p"][0], f["b"][1], f["lo"][1], f["hi"][1], f["p"][1], f["omnibus"], extra))
    return f


def sub(name, m, z=None):
    return show(name, X[m], (Z if z is None else z)[m], day[m], y[m])


print("== raw counts by kind and length of follow (others change / follows)")
for k in ["pe"] + ape.KINDS:
    s = t.kind[r] == k
    out = []
    for lo, hi in ((0, 10), (10, 30), (30, 119.5), (119.5, 999)):
        a = s & (t.T[r] >= lo) & (t.T[r] < hi)
        out.append("%2d/%2d" % (y[a].sum(), a.sum()))
    print("  %-6s" % k, "  ".join(out), " all %d/%d" % (y[s].sum(), s.sum()))

print("== other cuts")
T = t.T[r]
sub("as planned", np.ones(len(r), bool))
sub("follows of 10 s and more", T >= 10)
sub("follows of 30 s and more", T >= 30)
sub("full 120 s only", T == 120)
sub("follows under 120 s only", T < 120)
bins = np.column_stack([(T >= a) & (T < b) for a, b in zip((0, 3, 5, 10, 15, 20, 30, 45, 60, 90, 120), (3, 5, 10, 15, 20, 30, 45, 60, 90, 120, 121))][1:]).astype(float)
show("length in 11 steps instead of a curve", X, np.column_stack([bins, Z[:, 3:]]), day, y)
na = 8
show("without what the others were doing", X, np.column_stack([Z[:, :3], Z[:, 3 + na:]]), day, y)
num = np.array([float(x["Number_call"]) for x in t.R])[r]
show("number of calls in the series held equal", X, np.column_stack([Z, np.log(num)]), day, y)
prev = t.prev[r]
pk = np.column_stack([(prev >= 0), np.where(prev >= 0, t.out["change"][prev], 0), np.where(prev >= 0, np.log(t.T[prev]), 0)])
show("the follow just before held equal", X, np.column_stack([Z, pk]), day, y)
show("outside any nest building or nest", *(lambda m: (X[m], Z[m], day[m], y[m]))(t.context[r][:, 3] + t.context[r][:, 11] == 0))
show("no encounter", *(lambda m: (X[m], Z[m], day[m], y[m]))(t.context[r][:, 8 + 7 + 4] == 0))
order = sorted(range(len(r)), key=lambda i: (t.day[r[i]], t.min[r[i]]))
seen, first = set(), np.zeros(len(r), bool)
for i in order:
    first[i] = bout[r[i]] not in seen
    seen.add(bout[r[i]])
sub("only the first call of each 10-minute bout", first)
half = day <= sorted(set(day))[30]
sub("first 31 days", half)
sub("last 30 days", ~half)
for g in ("EKK", "FKK", "KKL"):
    sub("community " + g, np.array([t.R[i]["Group"] == g for i in r]))

print("== leaving one out")
for name, u in (("day", day), ("caller", t.caller[r])):
    res = []
    for d in sorted(set(u)):
        m = u != d
        f = ape.Fit(X[m], Z[m], day[m])(y[m])
        res.append((f["omnibus"], f["p"][1], f["b"][1], f["p"][0], f["b"][0], d))
    a = max(res)
    b = max(res, key=lambda q: q[1])
    c = [q for q in res if q[3] < 0.05]
    print("  one %s less: all kinds, worst p %.3f (%s); peep-yelp worst p %.3f, %+.3f (%s); yelp p<.05 in %d of %d" % (
        name, a[0], a[-1], b[1], b[2], b[-1], len(c), len(res)))

print("== shuffling the kinds among calls of the same caller, or of the same day (all else stays)")
rng = np.random.default_rng(7)
fit = ape.Fit(X, Z, day)
H = np.column_stack([Z, np.ones(len(r))])
res = y - H @ np.linalg.lstsq(H, y, rcond=None)[0]


def gain(k, res):
    D = t.dummies(k)
    D = D - H @ (Hp @ D)
    c = D.T @ res
    return c @ np.linalg.pinv(D.T @ D) @ c


def shuffle_p(u, res, n):
    groups = [np.flatnonzero(u == d) for d in sorted(set(u))]  # sorted: a bare set of text labels changes order from run to run
    groups = [g for g in groups if len(set(t.kind[r][g])) > 1]
    real, hit = gain(t.kind[r], res), 0
    for _ in range(n):
        k = t.kind[r].copy()
        for g in groups:
            k[g] = k[g[rng.permutation(len(g))]]
        hit += gain(k, res) >= real
    return (hit + 1) / (n + 1)


Hp = np.linalg.pinv(H)
for name, u in (("caller", t.caller[r]), ("day", day), ("10-minute bout", bout[r])):
    print("  within %-15s p %.3f" % (name, shuffle_p(u, res, N)))
mixed = sum((bout[r] == b).sum() for b in set(bout[r]) if len(set(t.kind[r][bout[r] == b])) > 1)
print("  calls in bouts with more than one kind: %d of %d" % (mixed, len(r)))

print("== forecast on unseen days, bits per call")
ex = t.exposure(r)
for k in ("change", "move", "voice"):
    v = t.out[k][r]
    for name, A in (("nothing", np.zeros((len(r), 0))), ("length of follow", ex), ("circumstances", t.context[r]), ("length and circumstances", np.column_stack([ex, t.context[r]]))):
        a, b = ape.forecast(A, v, day)[0], ape.forecast(np.column_stack([A, X]), v, day)[0]
        g = a - b
        D = np.array([g[day == d].sum() for d in sorted(set(day))])
        print("  %-7s given %-25s %.3f -> %.3f with kind, gain %+.4f (se %.4f)" % (k, name, a.mean(), b.mean(), g.mean(), np.sqrt(len(D) * D.var(ddof=1)) / len(g)))

print("== could these checks have seen it? the measured gaps planted in made-up outcomes, before AND after the call")
eff = dict(zip(ape.KINDS, fit(y)["b"]))
fitb = ape.Fit(Xb, Zb, dayb)
fh = [(m, ape.Fit(X[m], Z[m], day[m])) for m in (half, ~half)]
M0 = np.column_stack([ex, t.context[r]])
M1 = np.column_stack([M0, X])
rng = np.random.default_rng(11)
for label, on in (("gaps planted", 1), ("nothing planted", 0)):
    c, gains = collections.Counter(), []

    def plant(base, add):
        add = add * on
        up, down = rng.random(len(base)) < add / 0.54, rng.random(len(base)) < -add / 0.46
        return np.where(up, 1.0, np.where(down, 0.0, base))

    gap = np.array([eff.get(k, 0.0) for k in t.kind])
    for i in range(N):
        ya = plant(ape.world(t, rng, bout)[r], gap[r])
        yb = plant(ape.world(t, rng, bout)[pb], gap[rb])
        A, B = fit(ya), fitb(yb)
        c["after, all kinds"] += A["omnibus"] < 0.05
        c["after, peep-yelp"] += A["p"][1] < 0.05
        c["before, all kinds"] += B["omnibus"] < 0.05
        c["before, peep-yelp"] += B["p"][1] < 0.05
        for (m, g), n in zip(fh, ("first", "last")):
            c[n + " half, all kinds"] += g(ya[m])["omnibus"] < 0.05
        c["shuffle within bout"] += shuffle_p(bout[r], ya - H @ (Hp @ ya), 99) <= 0.05
        c["shuffle within day"] += shuffle_p(day, ya - H @ (Hp @ ya), 99) <= 0.05
        gains.append((ape.forecast(M0, ya, day)[0] - ape.forecast(M1, ya, day)[0]).mean())
    print("  %s, %d tries a row" % (label, N))
    for k, v in c.items():
        print("    %-22s p<.05 in %5.1f%%" % (k, 100 * v / N))
    print("    forecast gain: middle %+.4f bits, 5%% to 95%% of tries %+.4f to %+.4f" % (np.median(gains), *np.quantile(gains, [0.05, 0.95])))
m = fitb(t.out["change"][pb])
for i, k in enumerate(ape.KINDS):
    print("  real mirror %-6s %+.3f (%+.3f to %+.3f) p %.3f" % (k, m["b"][i], m["lo"][i], m["hi"][i], m["p"][i]))

print("== the paper's own way: kind against all other calls, no circumstances (hypergeometric p, only the others' columns)")
full = np.array([x["Combination"] for x in t.R])
for k in ("ye", "pe", "py"):
    s = full == k
    out = []
    for col in [c for c in t.head if "audience" in c]:
        v = np.array([x[col] == "yes" for x in t.R])
        n, K, x = s.sum(), v.sum(), (v & s).sum()
        p = 2 * min(stats.hypergeom.cdf(x, len(v), K, n), stats.hypergeom.sf(x - 1, len(v), K, n)) - stats.hypergeom.pmf(x, len(v), K, n)
        if K and p < 0.05:
            out.append("%s %d%% (all %d%%)" % (col.replace("Behaviour_audience_2_min_", ""), 100 * x / n, 100 * K / len(v)))
    print("  %s: %s" % (k, "; ".join(out)))
