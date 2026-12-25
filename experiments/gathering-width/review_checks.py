"""AFTER the score and the review: what the review asked for, with the scorer of score.py.

python3 -I review_checks.py DATA_FOLDER TRIALS
1 the verdict "short" with and without ships that stayed together   2 days apart, over two years off
3 the same days apart on made-up sightings with nothing shared       4 how many different joint meetings
5 from which compilation the logs of a pair come
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402
import score as M  # noqa: E402
import synthetic as Y  # noqa: E402

base = sys.argv[1].rstrip("/") + "/"
D, _ = P.read(base); M.add_blocks(D)
met = P.spoken(base, D["names"])
T, _ = P.pair_table(D, met)
S, n = D["sperm"], len(D["names"])
p, q = D["ship"][T["a"]], D["ship"][T["b"]]
code = np.minimum(p, q).astype(np.int64) * n + np.maximum(p, q)
LAGS = [(0, 0), (1, 1), (2, 3), (4, 7), (8, 14), (20, 40)]


def together(km, days):
    """Pairs of ships less than km apart north-south (150 km east-west) on so many days within any 11."""
    z = (T["lag"] == 0) & (T["ns"] < km) & (p < q)
    t = {}
    for c, d in zip(code[z], D["day"][T["a"][z]]):
        t.setdefault(int(c), []).append(int(d))
    k = days - 1
    return [c for c, v in t.items() if len(v) > k and min(np.array(sorted(v))[k:] - np.array(sorted(v))[:-k]) <= 10]


def not_met_at_any_lag():
    """The other reading of the plan: a day near a logged meeting is dropped however far apart the two days are."""
    w = {(x * n + y, d + s) for x, y, d in met for s in range(-3, 4)}
    ok = np.ones(len(code), bool)
    for r in np.flatnonzero(np.isin(code, list({k for k, _ in w}))):
        c = int(code[r])
        ok[r] = (c, int(D["day"][T["a"][r]])) not in w and (c, int(D["day"][T["b"][r]])) not in w
    return ok


def short(keep):
    a = M.Lift(D, T, M.NEAR, M.DAY, M.YEARS, keep); b = M.Lift(D, T, M.NEAR, M.MONTH, M.YEARS, keep)
    x, y = a.value(S, S), b.value(S, S)
    low = x[0] * np.exp(-M.Z * M.spread(D, [(1, x[1])]))
    e = y[0] - 1 - .5 * (x[0] - 1); s = M.Z * M.spread(D, [(y[0], y[1]), (-.5 * x[0], x[1])])
    v = "no answer" if low <= 1 else "short" if e + s < 0 else "lasting" if e - s > 0 else "no answer"
    return (f"same day over years {x[0]:.2f} (lower limit {low:.2f}), met {x[2][0]:.0f}; month over years {y[0]:.2f}; "
            f"month - half of the day {e:+.2f} ({e - s:+.2f} to {e + s:+.2f}): {v}")


print("1. SHORT, by the frozen rule")
F = {"all pairs (the planned verdict)": None, "logged meetings dropped at every number of days apart": not_met_at_any_lag(),
     "without ships within 25 km on 6 days of any 11": ~np.isin(code, together(25, 6)),
     "without ships within 25 km on 3 days of any 11": ~np.isin(code, together(25, 3)),
     "without ships within 100 km on 3 days of any 11": ~np.isin(code, together(100, 3))}
for k, keep in F.items():
    print(f"{k}: {short(keep)}")
k = F["logged meetings dropped at every number of days apart"]
for name, band in (("near", M.NEAR), ("far", M.FAR)):
    l = M.Lift(D, T, band, M.DAY, M.MONTH, k); print("  the second reading,", M.line(D, name, l, l.value(S, S)))
l = M.Lift(D, T, M.NEAR, M.MONTH, M.YEARS, k); print("  the second reading,", M.line(D, "near, month over years", l, l.value(S, S)))

print("\n2. DAYS APART, 0-200 km, over two years off")
C = {}
for who, keep in (("all", None), ("without 25 km company", F["without ships within 25 km on 3 days of any 11"])):
    for lag in LAGS:
        l = M.Lift(D, T, (0, 200), lag, M.YEARS, keep); C[who, lag] = l if keep is None else None
        print(M.line(D, f"{lag[0]}-{lag[1]} days, {who}", l, l.value(S, S)))

print("\n4. DIFFERENT JOINT MEETINGS")
for name, band in (("near", M.NEAR), ("far", M.FAR)):
    l = M.Lift(D, T, band, M.DAY, M.MONTH); u = (l.w > 0) & S[l.a] & S[l.b]
    a, b = l.a[u], l.b[u]; d = {(min(i, j), max(i, j)) for i, j in zip(a.tolist(), b.tolist())}
    print(f"{name}: counted {u.sum()}, different {len(d)}, in {len(np.unique(D['block'][a]))} months and grounds")

print("\n5. COMPILATIONS")
num = {s: i for i, s in enumerate(D["names"])}; first = {}
for r in P.rows(base + P.LOG):
    if r["Source"] in ("Maury", "CoML") and r["VoyageID"] in num:
        first.setdefault((num[r["VoyageID"]], P.day(r)), r["Source"] == "Maury")
R = np.array([first[int(s), int(d)] for s, d in zip(D["ship"], D["day"])])
near = (T["ns"] < 50) & (np.abs(T["lag"]) <= 1)
for name, z in (("near pairs", near), ("near joint meetings", near & S[T["a"]] & S[T["b"]])):
    c = R[T["a"][z]].astype(int) + R[T["b"][z]]
    print(f"{name}: both logs from Maury {np.mean(c == 2):.0%}, one {np.mean(c == 1):.0%}, none {np.mean(c == 0):.0%}")
at = {(int(s), int(d)): i for i, (s, d) in enumerate(zip(D["ship"], D["day"]))}
v = [(R[at[a, d]] * 1 + R[at[b, d]], abs(D["lat"][at[a, d]] - D["lat"][at[b, d]]) * P.KM) for a, b, d in met if (a, d) in at and (b, d) in at]
for c in (0, 1, 2):
    x = [y for m, y in v if m == c]
    print(f"ships that spoke, {c} of the two logs from Maury: {len(x)}" + (f", north-south median {np.median(x):.0f} km, nine tenths within {np.quantile(x, .9):.0f}" if x else ""))

print("\n3. MADE-UP SIGHTINGS, nothing shared but ground, season and year; 0-200 km over two years off, 10/50/90%", flush=True)
del T, code, p, q, near
z = []
for r in range(int(sys.argv[2])):
    s, _ = Y.world(np.random.default_rng([78, r]), D, "none")
    z.append([C["all", lag].value(s, s)[0] for lag in LAGS])
w = np.nanpercentile(z, [10, 50, 90], axis=0).round(2)
for i, lag in enumerate(LAGS):
    real = C["all", lag].value(S, S)[0]
    print(f"{lag[0]}-{lag[1]} days: {'/'.join(map(str, w[:, i]))}; reached the real {real:.2f} in {np.mean(np.array(z)[:, i] >= real):.0%}")
