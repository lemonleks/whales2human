"""Checks chosen AFTER the score. python3 -I after.py DATA_FOLDER"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402
import score as M  # noqa: E402

base = sys.argv[1].rstrip("/") + "/"
D, _ = P.read(base); M.add_blocks(D)
T, _ = P.pair_table(D, P.spoken(base, D["names"]))
S, X = D["sperm"], D["other"]
whale = np.zeros(len(S), bool)                       # a whale of no named kind, sperm whales not named that day
row = {(D["names"][s], int(d)): i for i, (s, d) in enumerate(zip(D["ship"], D["day"]))}
for r in P.rows(base + P.LOG):
    if r["Source"] in ("Maury", "CoML") and r["Species"] == "Whale" and r["Encounter"] in ("Sight", "Strike"):
        i = row.get((r["VoyageID"], P.day(r)))
        if i is not None:
            whale[i] = not S[i]
print("ship-days with an unnamed whale and no sperm whale", whale.sum())
BOTH = {"near": M.NEAR, "far": M.FAR}


def show(name, extra=None, R=S, A=S, lag=M.DAY, off=M.MONTH, bands=BOTH):
    for b, band in bands.items():
        q = M.Lift(D, T, band, lag, off, extra)
        print(M.line(D, f"{name}, {b}", q, q.value(A, R)), flush=True)


print("\n1. WEATHER: does the other ship meet anything else more often on such days?")
wide = {"0-200 km": (0, 200)}
show("sperm, then sperm", bands=wide)
show("sperm, then another kind", R=X, bands=wide)
show("sperm, then an unnamed whale", R=whale, bands=wide)
show("another kind, then sperm", R=S, A=X, bands=wide)
q = M.Lift(D, T, (0, 200), M.DAY, M.MONTH); a, b = q.value(S, S), q.value(S, X | whale)
s = M.spread(D, [(1, a[1]), (-1, b[1])]); d = np.log(a[0] / b[0])
print(f"   sperm against anything else (named or not): {b[0]:.2f}, ratio {a[0] / b[0]:.2f} ({np.exp(d - 1.96 * s):.2f} to {np.exp(d + 1.96 * s):.2f})")

print("\n2. ONE SPOT: far excess less the 8% of the near excess that position errors would carry there")
n, f = (M.Lift(D, T, x, M.DAY, M.MONTH).value(S, S) for x in (M.NEAR, M.FAR))
s = M.spread(D, [(f[0], f[1]), (-.08 * n[0], n[1])]); e = f[0] - 1 - .08 * (n[0] - 1)
print(f"   {e:+.2f} ({e - 1.96 * s:+.2f} to {e + 1.96 * s:+.2f})")

print("\n3. SHIPS IN COMPANY: without pairs of ships within 100 km of each other on 3 or more days in any 11")
n_ = len(D["names"]); p, q_ = D["ship"][T["a"]], D["ship"][T["b"]]
code = np.minimum(p, q_).astype(np.int64) * n_ + np.maximum(p, q_)
z = (T["lag"] == 0) & (T["ns"] < 100) & (p < q_)
near = {}
for c, t in zip(code[z], D["day"][T["a"][z]]):
    near.setdefault(int(c), []).append(int(t))
comp = {c for c, t in near.items() if len(t) > 2 and min(np.array(sorted(t))[2:] - np.array(sorted(t))[:-2]) <= 10}
print("   pairs of ships left out", len(comp), "of", len(near))
show("no company", ~np.isin(code, list(comp)))

print("\n4. OTHER COMPARISON DAYS: 8 to 14 days off")
show("over 8-14 days off", off=(8, 14))

print("\n5. LEAVE ONE OUT")
lat = np.floor((D["lat"] + 90) / 20).astype(int); lon = np.floor((D["lon"] + 180) / 30).astype(int)
ground = lat * 100 + lon
for b, band in BOTH.items():
    q = M.Lift(D, T, band, M.DAY, M.MONTH); full = q.value(S, S); k = np.flatnonzero(S[q.b] & S[q.a])
    for name, g in (("ground", ground), ("year", D["year"])):
        v = []
        cnt = Counter()
        for i in k[q.w[k] > 0]:
            cnt[int(g[q.a[i]])] += 1
        for u, m in cnt.most_common(12):
            keep = Lk = M.Lift.__new__(M.Lift); ok = (g[q.a] != u)
            Lk.a, Lk.b, Lk.w = q.a[ok], q.b[ok], q.w[ok]
            r = Lk.value(S, S); sd = M.spread(D, [(1, r[1])])
            v.append((round(r[0], 2), round(r[0] * np.exp(-1.96 * sd), 2), u, m))
        v.sort()
        print(f"   {b}, one {name} left out: lowest lift {v[0][0]} (lower limit {v[0][1]}), highest {v[-1][0]};",
              "biggest shares of joint meetings:", [(f"{u // 100 * 20 - 90}..{u // 100 * 20 - 70}N {u % 100 * 30 - 180}..{u % 100 * 30 - 150}E" if name == "ground" else u, m) for u, m in cnt.most_common(4)], "without the lowest:", v[0][2])
    c = Counter(np.concatenate([D["ship"][q.a[k[q.w[k] > 0]]], D["ship"][q.b[k[q.w[k] > 0]]]]).tolist())
    print(f"   {b}: ships with a joint meeting {len(c)}, largest share of one ship {max(c.values()) / sum(c.values()):.2f}, dates {len(set(D['day'][q.a[k[q.w[k] > 0]]].tolist()))}")

print("\n6. BOTH SHIPS MEET NOTHING AT ALL")
none = ~(S | X | whale)
show("nothing, then nothing", R=none, A=none)
print("\n7. NO DISTANCE CUT: 0-200 km by days apart, over 20-40 days off")
for lag in ((0, 0), (1, 1), (2, 3), (4, 7), (8, 14)):
    show(f"{lag[0]}-{lag[1]} days", lag=lag, bands=wide)
