"""Second check of T-2741 by a reviewing agent, written from plan.md alone, before score.py or check.py was opened
(the lines on scatter and on near callers were added afterwards).
python3 -I check2.py submitted_final_data.txt      (numpy; about a minute)
Recomputes the counts, the extra metres and a simple own null: calls replaced by
silent moments of the same goat and date (state not modelled)."""
import csv, datetime, sys
import numpy as np

T0 = datetime.datetime(2015, 9, 10)
CO = np.cos(np.radians(22.38))


def load(path):
    sec = {}
    pos, calls, bad = {}, set(), set()
    with open(path) as f:
        r = csv.reader(f, delimiter="\t")
        next(r)
        for x in r:
            s = sec.get(x[1])
            if s is None:
                s = sec[x[1]] = int((datetime.datetime.fromisoformat(x[1]) - T0).total_seconds())
            g = int(x[2]) - 1
            if x[5] == "Y":
                calls.add((s, g))
            if x[7] == "Y":
                bad.add(s)
            if x[3] != "NA" and x[4] != "NA":
                pos.setdefault(s // 86400, []).append((s, g, float(x[3]), float(x[4])))
    return pos, sorted(calls), bad


def day_grid(rows, bad, d, off=0):
    """place every 10 s, median of five seconds, three known"""
    a = np.array(rows)
    s = a[:, 0].astype(int) - d * 86400
    g = a[:, 1].astype(int)
    ok = ~np.isin(a[:, 0].astype(int), np.fromiter(bad, int)) if bad else np.ones(len(a), bool)
    S = np.full((86400 + 20, 16, 2), np.nan, np.float32)
    S[s[ok], g[ok], 0] = (a[ok, 2] - 15.76) * 111320 * CO
    S[s[ok], g[ok], 1] = (a[ok, 3] + 22.38) * 110574
    n = 8640
    st = np.stack([np.roll(S, k, axis=0)[off:off + n * 10:10] for k in (-2, -1, 0, 1, 2)])
    known = np.isfinite(st[..., 0]).sum(0)
    st = np.where(np.isfinite(st), st, np.nan)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        G = np.nanmedian(st, axis=0).astype(float)
    G[known < 3] = np.nan
    return G


def states(G, i, path=True):
    """state and act for goat i at every step; NaN rows where unknown"""
    n = len(G)
    ix = np.arange(30, n - 12)
    others = [j for j in range(16) if j != i]
    C = G[:, i]
    O = G[:, others]
    now, h30, h12, h6, nxt = O[ix], O[ix - 30], O[ix - 12], O[ix - 6], O[ix + 12]
    q = np.isfinite(now[..., 0]) & np.isfinite(h30[..., 0]) & np.isfinite(nxt[..., 0])
    cnt = q.sum(1)
    w = np.where(q, 1.0, np.nan)[..., None]
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mid = np.nanmean(now * w, axis=1)
        v = C[ix] - mid
        dist = np.hypot(v[:, 0], v[:, 1])
        u = v / dist[:, None]
        def toward(a, b):
            return np.nanmean(((b - a) * w * u[:, None, :]).sum(-1), axis=1)
        def plen(X, k):
            if path:
                st = np.hypot(*np.moveaxis(np.diff(X, axis=0), -1, 0))
                tot = np.zeros(X.shape[:-1]); tot[:] = np.nan
                cs = sum(st[ix - m - 1] for m in range(k))
                return cs
            return np.hypot(*np.moveaxis(X[ix] - X[ix - k], -1, 0))
        cw60, cw20 = plen(C, 6), plen(C, 2)
        ow = np.where(q, plen(O, 6), np.nan)
        cto = -((C[ix] - C[ix - 6]) * u).sum(1)
        wid = np.nanmax(np.where(q, np.hypot(now[..., 0] - mid[:, None, 0], now[..., 1] - mid[:, None, 1]), np.nan), axis=1)
        X = np.column_stack([np.sqrt(cw60), np.sqrt(cw20), cto, dist, wid, toward(h6, now), toward(h12, now), toward(h30, now),
                             np.sqrt(np.nanmean(ow, axis=1)), np.nanmean(np.where(np.isfinite(ow), ow > 5, np.nan), axis=1), ix * 10.0])
        y = toward(now, nxt)
    ok = (cnt >= 8) & (dist >= 5) & np.isfinite(X).all(1) & np.isfinite(y)
    return ix, X, y, ok


BOLD = np.array([1, 1, 1, 2, 1, 2, 2, 2, 1, 1, 1.0])


def study(data, path=True, off=0, square=False, ridge=10.0, k=10):
    pos, calls, bad = data
    ct = np.array(sorted({s for s, _ in calls}))
    firsts = [(s, g) for s, g in calls if not ((ct < s) & (ct >= s - 120)).any()]
    G = {d: day_grid(pos[d], bad, d, off) for d in pos}
    S = {(d, i): states(G[d], i, path) for d in G for i in range(16)}
    sil = {}
    for (d, i), (ix, X, y, ok) in S.items():
        t = d * 86400 + ix * 10 + off
        a = np.searchsorted(ct, t - 120); b = np.searchsorted(ct, t + 120, side="right")
        sil[d, i] = ok & (a == b)
    sd = np.concatenate([S[k_][1][sil[k_]] for k_ in S]).std(0)
    mu = np.concatenate([S[k_][1][sil[k_]] for k_ in S]).mean(0)
    beta = {}
    for d in G:
        Z = np.concatenate([(S[q][1][sil[q]] - mu) / sd for q in S if q[0] != d])
        Y = np.concatenate([S[q][2][sil[q]] for q in S if q[0] != d])
        A = np.column_stack([np.ones(len(Z)), Z, Z ** 2]); P = np.eye(A.shape[1]) * ridge; P[0, 0] = 0
        beta[d] = np.linalg.solve(A.T @ A + P, A.T @ Y)
    f = lambda d, X: np.column_stack([np.ones(len(X)), (X - mu) / sd, ((X - mu) / sd) ** 2]) @ beta[d]
    wt = np.sqrt(BOLD) if square else BOLD
    def expect(d, i, x):
        m = sil[d, i]; X = S[d, i][1][m]; y = S[d, i][2][m]
        o = np.argsort((((X - x) / sd * wt) ** 2).sum(1), kind="stable")[:k]
        return y[o].mean() + f(d, x[None])[0] - f(d, X[o]).mean()
    out = []
    for s, g in firsts:
        d = s // 86400
        n = (s - 2 - d * 86400 - off) // 10 - 30
        ix, X, y, ok = S[d, g]
        if ok[n] and sil[d, g].sum() >= 50:
            out.append((d, g, s, y[n], expect(d, g, X[n]), X[n]))
    return firsts, out, S, sil, expect


if __name__ == "__main__":
    data = load(sys.argv[1])
    print("distinct calls", len(data[1]))
    for name, kw in [("walk = path, double = distance x2", {}), ("walk = straight line", dict(path=False)),
                     ("double = squared distance x2", dict(square=True)), ("grid 5 s later", dict(off=5)),
                     ("no regression to speak of (penalty 1e12)", dict(ridge=1e12))]:
        firsts, out, S, sil, expect = study(data, **kw)
        y = np.array([o[3] for o in out]); e = np.array([o[4] for o in out]); d = np.array([o[0] for o in out])
        print(f"{name:42s} first calls {len(firsts)} usable {len(out)} silent {sum(v.sum() for v in sil.values())} "
              f"moments {sum(v[3].sum() for v in S.values())} | came {y.mean():.2f} expected {e.mean():.2f} extra {(y-e).mean():.2f} "
              f"SE by date {np.sqrt(sum(((y-e)[d==q]-(y-e).mean()).sum()**2 for q in set(d)))/len(y):.2f}", flush=True)
        if not kw:
            ex = y - e; keep = (firsts, out, S, sil, expect)
            D = np.array([ex[d == q].sum() for q in sorted(set(d))]); n = np.array([(d == q).sum() for q in sorted(set(d))])
            se = np.sqrt(((D - n * ex.mean()) ** 2).sum()) / len(ex)
            print(f"   scatter of the real calls {ex.std(ddof=1):.1f} m a call; 95% range from the calls themselves "
                  f"{ex.mean() - 2.02 * ex.std(ddof=1) / len(ex) ** .5:.1f} to {ex.mean() + 2.02 * ex.std(ddof=1) / len(ex) ** .5:.1f}, "
                  f"from the 9 dates {ex.mean() - 2.31 * se:.1f} to {ex.mean() + 2.31 * se:.1f}")
            x3 = np.array([o[5][3] for o in out])
            print(f"   caller to the middle: mean {x3.mean():.1f} m, nearer than 30 m {(x3 < 30).sum()} of {len(x3)}")
            for q in sorted(set(d)):
                print(f"   09-{10+q}: {(d==q).sum()} calls, extra {ex[d==q].mean():.1f}")
            print("   goats:", {int(g) + 1: int(sum(o[1] == g for o in out)) for g in sorted({o[1] for o in out})})
    firsts, out, S, sil, expect = keep
    r = np.random.default_rng(1); tot = []
    for _ in range(300):
        v = []
        for d, g, *_ in out:
            m = np.flatnonzero(sil[d, g]); n = r.choice(m)
            keepm = sil[d, g].copy(); near = abs(np.arange(len(keepm)) - n) <= 12
            sil[d, g] = keepm & ~near
            v.append(S[d, g][2][n] - expect(d, g, S[d, g][1][n])); sil[d, g] = keepm
        tot.append(np.mean(v))
    print("calls put at any silent moment of the same goat and date (300): middle %.2f, 95%% %.2f to %.2f, share as high %.2f"
          % (np.median(tot), *np.percentile(tot, [2.5, 97.5]), np.mean(np.array(tot) >= ex.mean())))
