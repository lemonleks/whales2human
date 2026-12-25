"""Checks chosen AFTER the score of plan.md was known.

    python3 -I experiments/goat-calls/posthoc.py FILE
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parent / "score.py")
S = importlib.util.module_from_spec(spec)
sys.modules["score"] = S
spec.loader.exec_module(S)
B = 300


def at(day, h, k, what):
    """How much narrower the herd is, or how much nearer caller and middle are, k steps later (same companions)."""
    P = day["P"]
    n, m, _ = P.shape
    out = np.full(len(h["t"]), np.nan)
    for i in range(n):
        rows = np.flatnonzero(h["i"] == i)
        o = [x for x in range(n) if x != i]
        t = h["t"][rows]
        ok = t + k < m
        rows, t = rows[ok], t[ok]
        a, b = P[o][:, t], P[o][:, t + k]
        both = ~np.isnan(a[:, :, 0]) & ~np.isnan(b[:, :, 0])
        a, b = np.where(both[:, :, None], a, np.nan), np.where(both[:, :, None], b, np.nan)
        ma, mb = S.V.mean(a, 0), S.V.mean(b, 0)
        if what == "spread":
            v = np.where(both, S.V.size(a - ma), -1).max(0) - np.where(both, S.V.size(b - mb), -1).max(0)
        else:
            v = S.V.size(P[i, t] - ma) - S.V.size(P[i, t + k] - mb)
        out[rows] = np.where(both.sum(0) >= S.OTHERS, v, np.nan)
    return out


def one(day, h, rng):
    """The way of one companion drawn by lot for each date and caller, instead of the herd's mean."""
    P = day["P"]
    out = np.full(len(h["t"]), np.nan)
    for i in range(S.N):
        r = np.flatnonzero(h["i"] == i)
        if not len(r):
            continue
        t = h["t"][r]
        o = [x for x in range(S.N) if x != i]
        gone = P[o][:, t + S.W] - P[o][:, t]
        q = np.where(np.isnan(gone[:, :, :1]), np.nan, P[o][:, t])
        gap = P[i, t] - S.V.mean(q, 0)
        u = gap / np.maximum(S.V.size(gap), 1e-9)[:, None]
        out[r] = (gone[rng.integers(len(o))] * u).sum(1)
    return out


def main():
    days = S.load(sys.argv[1])
    H, _ = S.prepare(days, False)
    real = [h["real"] for h in H]
    S.hazard(H, real)
    fakes = []
    for k in range(B):
        f = S.invent(H, days, "state", np.random.default_rng([S.SEED, 21, k]))
        fakes.append([S.fake_silence(x, h) for x, h in zip(f, H)])

    def line(name, y=None, sil=None, pick=None):
        """pick: which cases count."""
        use = (lambda r: r) if pick is None else pick
        r = use(S.herd_rows(H, sil or real, y)[0])
        u = np.array([S.extra(use(S.herd_rows(H, f, y)[0])) for f in fakes])
        lo, hi = np.nanpercentile(u, [2.5, 97.5])
        print(f"{name:66s} {len(r):4d} {S.extra(r):7.1f} | {np.nanmedian(u):6.1f} ({lo:.1f} to {hi:.1f}) | {S.above(S.extra(r), u):.3f}", flush=True)

    print(f"{B} made-up studies a row\n{'':66s} calls  extra | without a link           | p, at least as high")
    line("as planned")
    print("1. Other choices")
    for k in (5, 20, 40):
        S.K = k
        line(f"{k} silent moments for each call")
    S.K = 10
    w = S.WEIGHT.copy()
    S.WEIGHT = np.ones_like(w)
    line("every number counts once")
    S.WEIGHT = np.where(w > 1, 4.0, w)
    line("distance and the herd's way count four times")
    S.WEIGHT = w

    print("2. Clocks: every call moved")
    for s in (-30, -15, 15, 30):
        sil = [S.silence([(max(0, a + s), i) for a, i in d["C"]], h["m"]) for d, h in zip(days, H)]
        line(f"calls {s:+d} s", sil=sil)

    print("3. Silent moments that no earlier call can have touched: none in the last 10 minutes")
    old = [h["real"] for h in H]
    def far(sil, m):
        first, loud, later = sil
        x = loud.copy()
        for k in np.flatnonzero(loud):
            x[k:k + 48] = True
        return first, x, later
    keep = fakes[:]
    fakes[:] = [[far(x, h["m"]) for x, h in zip(f, H)] for f in fakes]
    line("silent for 10 minutes before", sil=[far(x, h["m"]) for x, h in zip(old, H)])
    fakes[:] = keep

    print("4. The paper's own measures: metres by which the herd is narrower, and caller and middle nearer")
    for k in (12, 30, 60, 90):
        line(f"narrower after {k // 6} minutes", y=[at(d, h, k, "spread") for d, h in zip(days, H)])
    for k in (12, 30, 60, 90):
        line(f"caller and middle nearer after {k // 6} minutes", y=[at(d, h, k, "gap") for d, h in zip(days, H)])

    print("5. The paper's far callers, at other limits")
    for a in (20, 30, 40, 50):
        line(f"caller at least {a} m from the middle", pick=lambda r: r[r[:, 5] >= a])
        line(f"caller nearer than {a} m", pick=lambda r: r[r[:, 5] < a])
    r = S.herd_rows(H, real)[0]
    print("   near minus far, limit 30 m: seen %.1f; made-up studies with at least as much either way: %.3f" % (
        (d0 := S.extra(r[r[:, 5] < 30]) - S.extra(r[r[:, 5] >= 30])),
        np.mean([abs(S.extra(q[q[:, 5] < 30]) - S.extra(q[q[:, 5] >= 30])) >= abs(d0) for q in (S.herd_rows(H, f)[0] for f in fakes)])))

    print("6. What the herd does around the calls: metres towards the caller's place in 120 s, seen and expected")
    r = S.herd_rows(H, real)[0]
    pre = np.array([H[int(d)]["z"][int(c), 6] for d, c in zip(r[:, 0], r[:, 6])])
    print(f"   120 s before {pre.mean():.1f} | after: seen {r[:, 3].mean():.1f}, expected {r[:, 4].mean():.1f}")
    print("   medians: before %.1f, after %.1f, expected %.1f" % (np.median(pre), np.median(r[:, 3]), np.median(r[:, 4])))
    x = r[:, 3] - r[:, 4]
    print(f"   calls with more than expected: {(x > 0).sum()} of {len(x)}; leaving out one date: "
          f"{min(S.extra(r[r[:, 0] != d]) for d in set(r[:, 0])):.1f} to {max(S.extra(r[r[:, 0] != d]) for d in set(r[:, 0])):.1f}")

    print("7. Which pulls still fit: made-up studies with a pull that show as little as seen")
    for metres in (2.5, 4, 5, 6, 7.5, 10):
        u = []
        for k in range(B):
            u.append(S.study(H, None, days, "state", metres, np.random.default_rng([S.SEED, 22, k]))[0])
        print(f"   pull {metres:4.1f} m: {np.mean(np.array(u) <= S.extra(r) + 1e-9):.1%}", flush=True)

    print("8. One companion instead of the herd's mean, as with two tags")
    u = []
    for k in range(B):
        g = np.random.default_rng([S.SEED, 23, k])
        q = S.herd_rows(H, fakes[k], [one(d, h, g) for d, h in zip(days, H)])[0]
        u.append((S.extra(q), len(q)))
    u = np.array(u)
    v = np.array([S.extra(S.herd_rows(H, f)[0]) for f in fakes])
    n1, n0 = u[:, 1].mean(), len(r)
    print(f"   spread of the mean: one companion {u[:, 0].std():.2f} m with {n1:.0f} calls ({u[:, 0].std() * n1 ** .5:.0f} m a call), herd {v.std():.2f} m ({v.std() * n0 ** .5:.0f} m a call)")


if __name__ == "__main__":
    main()
