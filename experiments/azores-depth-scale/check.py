"""Do the marked echoes of tag sw17_196a agree with its depth? python -I check.py INPUT_DIR (needs numpy, scipy)
INPUT_DIR holds sw17_196a_dive.mat, sw17_196a_echo.mat, sw17_196a_data.mat of zenodo.org/records/3981161."""
import hashlib, pathlib, sys
import numpy as np, scipy.io as sio
D = pathlib.Path(sys.argv[1]); C = 1500.; rng = np.random.default_rng(1)
MD5 = {"dive": "a8aceca799230b24c58302068a4c26ea", "echo": "716885e270c6a5053376b8479639eec0", "data": "3b76632456cb96cd0aaa1cba1de280a0"}
def load(f, k):
    p = D / f"sw17_196a_{f}.mat"; assert hashlib.md5(p.read_bytes()).hexdigest() == MD5[f], p
    return sio.loadmat(p, squeeze_me=True, struct_as_record=False)[k]
dives, echoes, whale = load("dive", "diving"), load("echo", "echo"), load("data", "whale")
def trace(d):
    y = np.asarray(d.depth_data, float); x = d.dive_start + np.arange(len(y)) / d.depth_fs; g = np.isfinite(y); return lambda t: np.interp(t, x[g], y[g], left=np.nan, right=np.nan)
def marks(kind):   # dive, track, time, delay, mean depth at click and arrival, the same 60 s away
    R = []
    for i, (d, e) in enumerate(zip(dives, echoes)):
        z = trace(d)
        for j, a in enumerate(x for x in np.atleast_1d(getattr(e, kind)) if isinstance(x, np.ndarray) and x.ndim == 2 and x.shape[1] == 3):
            s = 60 if j % 2 else -60; R += [(i + 1, j, t, dl, (z(t) + z(t + dl)) / 2, (z(t + s) + z(t + dl + s)) / 2) for t, dl, _ in a]
    R = np.array(R, float); return R[np.isfinite(R).all(1)]
def boot(f, dive):
    ix = [np.flatnonzero(dive == u) for u in np.unique(dive)]; return np.percentile([f(np.concatenate([ix[q] for q in rng.integers(len(ix), size=len(ix))])) for _ in range(1000)], [2.5, 97.5])
med = lambda x: float(np.median(np.abs(x)))
S = marks("surface"); S = S[S[:, 4] > 20]; dv, half, z, far = S[:, 0], S[:, 3] / 2, S[:, 4], S[:, 5]
print(f"Surface marks deeper than 20 m: {len(S)} on dives {({int(d): int((dv == d).sum()) for d in np.unique(dv)})}")
print(f"At {C:.0f} m/s, no fit: echo depth - tag depth, median size {med(half * C - z):.1f} m; 60 s away {med(half * C - far):.1f} m")
r = half * C / z; print(f"Echo depth / tag depth: {np.median(r):.3f}; by dive", {int(d): round(float(np.median(r[dv == d])), 3) for d in np.unique(dv)}, "; by depth", {f"{a}-{b} m": round(float(np.median(r[(z >= a) & (z < b)])), 3) for a, b in ((20, 100), (100, 200), (200, 400), (400, 900))})
b, a = np.polyfit(z, half * C, 1); print(f"Straight line: echo depth = {a:.1f} m + {b:.3f} x tag depth. Ratio at other speeds:", {c: round(float(np.median(half * c / z)), 3) for c in (1450, 1500, 1520, 1550)})
k = {d: np.median(half[dv != d] * C / z[dv != d]) for d in np.unique(dv)}; K = np.array([k[d] for d in dv]); e, f = np.abs(half * C / K - z), np.abs(half * C / K - far)
print(f"One scale from the other dives: error median {np.median(e):.2f} m, 90% under {np.percentile(e, 90):.2f} m; 60 s away {np.median(f):.1f} m")
q = [np.nanmedian(np.asarray(w.CLreg_depth, float)[m] / trace(d)(np.asarray(w.CLreg, float))[m]) for w, d in zip(whale, dives) if np.shape(w.CLreg) == np.shape(w.CLreg_depth) and np.size(w.CLreg) > 9 for m in [np.asarray(w.CLreg_depth, float) > 50]]
print(f"The release's other depth table / this one: {np.median(q):.4f}, {min(q):.4f} to {max(q):.4f} over {len(q)} dives")
# Seabed: water depth from one marked track predicts the next, on dives other than those with surface marks too
B = marks("bottom"); P = []
for d in np.unique(B[:, 0]):
    T = sorted((B[(B[:, 0] == d) & (B[:, 1] == j)] for j in np.unique(B[B[:, 0] == d, 1])), key=lambda x: x[:, 2].min())
    for u, v in zip(T, T[1:]):
        gap = v[:, 2].min() - u[:, 2].max(); dz = v[:, 4] - np.median(u[:, 4])
        if 10 <= gap <= 600 and abs(np.median(dz)) >= 20: P.append((d, gap, np.median(dz), np.median(v[:, 3]) - np.median(u[:, 3])))
P = np.array(P); grid = np.arange(.8, 1.4, .002)
def best(ix): return grid[np.argmin([np.median(np.abs(P[ix, 3] + 2 * g * P[ix, 2] / C)) for g in grid])]
new = ~np.isin(P[:, 0], np.unique(dv))
for lab, m in (("all", np.ones(len(P), bool)), ("dives without surface marks", new)):
    ix = np.flatnonzero(m); lo, hi = np.percentile([best(np.concatenate([ix[P[ix, 0] == u] for u in rng.choice(np.unique(P[ix, 0]), len(np.unique(P[ix, 0])))])) for _ in range(300)], [2.5, 97.5])
    err = lambda g: 1e3 * med(P[ix, 3] + 2 * g * P[ix, 2] / C); print(f"Next seabed track, whale 20 m or more higher or lower, {lab}: {len(ix)} pairs, {len(np.unique(P[ix, 0]))} dives. Median error ms: same delay {1e3 * med(P[ix, 3]):.1f}, model with tag depth {err(1):.1f}, with depth x 1.098 {err(1.098):.1f}. Best scale {best(ix):.3f} [{lo:.3f}, {hi:.3f}]")
