"""Does the drift of an echo tell diving from rising? python -I check.py INPUT_DIR (numpy, scipy, about 10 seconds)
INPUT_DIR holds sw17_196a_dive.mat, sw17_196a_echo.mat, sw17_196a_data.mat of zenodo.org/records/3981161. The Gulf tables lie beside this file."""
import csv, hashlib, pathlib, sys
import numpy as np, scipy.io as sio
D = pathlib.Path(sys.argv[1]); C = 1500.; H = 1390.; rng = np.random.default_rng(3)
MD5 = {"dive": "a8aceca799230b24c58302068a4c26ea", "echo": "716885e270c6a5053376b8479639eec0", "data": "3b76632456cb96cd0aaa1cba1de280a0"}
def load(f, k):
    p = D / f"sw17_196a_{f}.mat"; assert hashlib.md5(p.read_bytes()).hexdigest() == MD5[f], p
    return sio.loadmat(p, squeeze_me=True, struct_as_record=False)[k]
dives, echoes, whale = load("dive", "diving"), load("echo", "echo"), load("data", "whale")
def trace(d):
    y = np.asarray(d.depth_data, float); x = d.dive_start + np.arange(len(y)) / d.depth_fs; g = np.isfinite(y); return lambda t: np.interp(t, x[g], y[g], left=np.nan, right=np.nan)
def slope(t, y):   # median slope of all pairs more than a quarter of the span apart
    i, j = np.triu_indices(len(t), 1); k = t[j] - t[i] > .25 * np.ptp(t); return np.median((y[j] - y[i])[k] / (t[j] - t[i])[k])
Z = [trace(d) for d in dives]
print("1. On the tag, pieces of 30 s with 8 or more marks")
for kind, sign in (("surface", 1), ("bottom", -1)):
    R = []
    for i, e in enumerate(echoes):
        A = [a for a in np.atleast_1d(getattr(e, kind)) if isinstance(a, np.ndarray) and a.ndim == 2 and a.shape[1] == 3]
        if not A: continue
        A = np.concatenate(A); A = A[np.argsort(A[:, 0])]
        for s in np.arange(A[0, 0], A[-1, 0], 30):
            a = A[(A[:, 0] >= s) & (A[:, 0] < s + 30)]
            if len(a) < 8 or np.ptp(a[:, 0]) < 10: continue
            z = Z[i](a[:, 0])
            if np.isfinite(z).all(): R.append((i + 1, sign * C / 2 * slope(a[:, 0], a[:, 1]), slope(a[:, 0], z)))
    R = np.array(R); m = np.abs(R[:, 2]) >= .3; ok = np.sign(R[:, 1]) == np.sign(R[:, 2]); dn = R[:, 2] > 0; at = np.flatnonzero(m)
    other = np.mean([[np.sign(R[i, 1]) == np.sign(R[rng.choice(at[R[at, 0] == R[i, 0]]), 2]) for i in at] for _ in range(200)])
    print(f"  {kind}: {len(R)} pieces; .3 m/s or more: down {ok[m & dn].sum()} of {(m & dn).sum()}, up {ok[m & ~dn].sum()} of {(m & ~dn).sum()}, on {len(set(R[m, 0]))} dives; another piece of the dive {other:.2f}; slower than .3 m/s {ok[~m].sum()} of {(~m).sum()}")
    print("   by dive (down, up):", {int(u): (int((m & dn & (R[:, 0] == u)).sum()), int((m & ~dn & (R[:, 0] == u)).sum())) for u in np.unique(R[m, 0])}, f"speed error {np.median(np.abs(R[m, 1] / 1.098 - R[m, 2])):.3f} m/s after the scale of T-2753, {np.median(np.abs(R[m, 1] - R[m, 2])):.3f} without")
print("2. Model: the same dives heard from a hydrophone 1,390 m down, straight rays, 60 s pieces with 20 or more regular clicks")
P = []
for w, d, z in zip(whale, dives, Z):
    c = np.sort(np.atleast_1d(np.asarray(w.CLreg, float)))
    for s in np.arange(d.dive_start, d.dive_end - 60, 60):
        g = np.linspace(s, s + 60, 61); y = z(g)
        if ((c >= s) & (c < s + 60)).sum() >= 20 and np.isfinite(y).all(): P.append(y)
P = np.array(P); t = np.arange(61) - 30.; v = np.array([slope(t, y) for y in P]); B = np.abs(v) >= .3; slow = B & (np.abs(v) < .6); print(f"  {len(P)} pieces, {B.sum()} at .3 m/s or more, {slow.sum()} of them under .6")
def right(ix, r, away, side, path="surface"):
    x = r[:, None] + np.outer(away, t); q = x**2 + np.outer(side, t)**2; z = P[ix]; far = H + z if path == "surface" else 3 * H + 20 - z
    tau = (np.sqrt(q + far**2) - np.sqrt(q + (H - z)**2)) / C; return np.sign((tau - tau.mean(1)[:, None]) @ t) == np.sign(v[ix])
for r in (.5, 1, 2, 3, 5, 8, 12, 15):
    ix = np.repeat(np.flatnonzero(B), 40); n = len(ix); a, s = rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 2, n); R = np.full(n, r * 1e3)
    j = np.flatnonzero(slow); o = np.zeros(len(j)); worst = min(right(j, o + r * 1e3, o + u, o).mean() for u in (-2, 2)); b = np.flatnonzero(B); o = np.zeros(len(b))
    print(f"  {r:>4} km: random level swimming up to 2 m/s {right(ix, R, s * np.cos(a), s * np.sin(a)).mean():.3f}; slow divers, 2 m/s straight to or from it {worst:.3f}; seabed-then-surface route, no swimming {right(b, o + r * 1e3, o, o, 'seabed').mean():.3f}")
table = lambda n: list(csv.DictReader(open(pathlib.Path(__file__).parent / n))); A, G = table("gulf_choice.csv"), table("gulf_lines.csv")
kept = lambda a: a["left_out"] != "day kept for another test" and not a["stretch"].startswith("dep03_s1") and float(a["sharp_sounds_per_s"]) < 12
key = lambda a: (a["stretch"], a["start_s"], a["delay_ms"]); assert sorted(map(key, filter(kept, A))) == sorted(map(key, G)) and len(A) == 998; route = {r["recorder"]: r["earliest_seabed_route_ms"] for r in table("recorders.csv")}; assert all(route[g["stretch"].rsplit("_", 1)[0]] == g["earliest_seabed_route_ms"] for g in G)
print(f"3. Choice: {len(A)} lines, left out", {w: sum(a["left_out"] == w for a in A) for w in sorted({a["left_out"] for a in A}) if w})
f = lambda k: np.array([float(g[k]) for g in G]); day = np.array([g["stretch"].rsplit("_", 1)[1][:8] for g in G])
sure = f("delay_ms") < f("earliest_seabed_route_ms"); steady = np.abs(f("sign_1") + f("sign_2") + f("sign_3")) == 3; m = sure & steady; up = f("drift_ms_per_s") > 0; gap = f("click_gap_s"); U = [np.flatnonzero(m & (day == d)) for d in np.unique(day[m])]
draw = [np.concatenate([U[i] for i in rng.integers(len(U), size=len(U))]) for _ in range(2000)]; diff = lambda i: np.median(gap[i[~up[i]]]) - np.median(gap[i[up[i]]]) if up[i].any() and (~up[i]).any() else np.nan; pc = lambda x: np.nanpercentile(x, [2.5, 97.5]).round(3)
print(f"   Gulf: {len(G)} lines, {sure.sum()} too early for a seabed route, {m.sum()} of these with one sign in three separate thirds of their clicks, {len(U)} days: delay growing {(m & up).sum()}, shrinking {(m & ~up).sum()}, share growing {up[m].mean():.2f} {pc([up[i].mean() for i in draw])}; click gap shrinking minus growing {diff(np.flatnonzero(m)):.3f} s {pc([diff(i) for i in draw])}")
