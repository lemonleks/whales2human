"""How much more often does another ship meet sperm whales when a first ship has met them?

python3 -I score.py DATA_FOLDER            the one score
Lift = met / expected. Expected comes from ships in the same window around the same place on
other days (20 to 40 days off, or two years off). It is divided by the same ratio for all ship-days.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402

NEAR, MID, FAR, VERY = (0, 50), (50, 100), (100, 200), (200, 400)
DAY, MONTH, YEARS = (0, 1), (20, 40), (700, 760)     # days apart, either way
Z = 1.96
WIDE = 1.35    # far lift when the rate of whole regions swings 2.2 times up or down (world "wide 0.8")


class Lift:
    """One lift. Rows, weights and matching are fixed by positions and dates alone."""

    def __init__(self, D, T, band, lag, base, extra=None):
        al = np.abs(T["lag"].astype(np.int32))
        inb = (T["ns"] >= band[0]) & (T["ns"] < band[1])
        if extra is not None:
            inb &= extra
        one = np.flatnonzero(inb & (al >= lag[0]) & (al <= lag[1]))
        two = np.flatnonzero(inb & (al >= base[0]) & (al <= base[1]))
        n = len(D["day"])
        n1, n2 = np.bincount(T["a"][one], minlength=n), np.bincount(T["a"][two], minlength=n)
        ok = (n1 > 0) & (n2 > 0)                      # the index ship-day needs both kinds of partner
        one, two = one[ok[T["a"][one]]], two[ok[T["a"][two]]]
        r = np.concatenate([one, two])
        self.a, self.b = T["a"][r], T["b"][r]
        self.w = np.concatenate([np.ones(len(one)), -(n1 / np.maximum(n2, 1))[T["a"][two]]])
        self.index = ok
        self.pairs = len(one)

    def value(self, S, R):
        """S: index ship met; R: other ship met. Returns the lift and each row's pull on its logarithm."""
        k = np.flatnonzero(R[self.b])
        a, b, w, s = self.a[k], self.b[k], self.w[k], S[self.a[k]].astype(float)
        up = w > 0
        o1, e1 = (w * s)[up].sum(), -(w * s)[~up].sum()
        o0, e0 = w[up].sum(), -w[~up].sum()
        if min(o1, e1, o0, e0) <= 0:
            return np.nan, None, (o1, e1, o0 / e0 if e0 else np.nan)
        pull = np.where(up, w * (s / o1 - 1 / o0), w * (s / e1 - 1 / e0))
        return (o1 / e1) / (o0 / e0), (a, b, pull), (o1, e1, o0 / e0)


def spread(D, parts):
    """Standard error of a weighted sum of lifts: ships (each pair counts for both), or month and ground."""
    a = np.concatenate([p[0] for _, p in parts])
    b = np.concatenate([p[1] for _, p in parts])
    u = np.concatenate([c * p[2] for c, p in parts])
    n = len(D["names"])
    sa, sb = D["ship"][a], D["ship"][b]
    t = np.bincount(sa, u, n) + np.bincount(sb, u, n)
    c = np.unique(np.minimum(sa, sb) * n + np.maximum(sa, sb), return_inverse=True)[1]
    v = (t ** 2).sum() - (np.bincount(c, u) ** 2).sum()
    g = np.unique(D["block"][a], return_inverse=True)[1]
    return max(v, (np.bincount(g, u) ** 2).sum()) ** 0.5


def add_blocks(D):
    from datetime import date
    m = np.array([date.fromordinal(int(x)).month for x in D["day"]])
    D["block"] = ((D["year"] * 12 + m) * 1000 + np.floor((D["lat"] + 90) / 20).astype(int) * 20
                  + np.floor((D["lon"] + 180) / 30).astype(int))


def plan(D, T):
    return {
        "near": Lift(D, T, NEAR, DAY, MONTH), "far": Lift(D, T, FAR, DAY, MONTH),
        "near, years": Lift(D, T, NEAR, DAY, YEARS), "near, month over years": Lift(D, T, NEAR, MONTH, YEARS),
    }


def decide(D, Q, sperm, other):
    """The frozen rule. e = lift - 1."""
    out = {}
    for k, q in Q.items():
        out[k] = q.value(sperm, sperm)
    x = Q["far"].value(sperm, other)

    def con(*terms):
        """Sum of c * (lift - 1), with its 95% limits."""
        if any(v[1] is None for _, v in terms):
            return np.nan, -np.inf, np.inf
        m = sum(c * (v[0] - 1) for c, v in terms)
        s = spread(D, [(c * v[0], v[1]) for c, v in terms])
        return m, m - Z * s, m + Z * s

    def low(v, side=-1):
        if v[1] is None:
            return 0.0 if side < 0 else np.inf
        return np.exp(np.log(v[0]) + side * Z * spread(D, [(1, v[1])]))

    c = {"far - half near": con((1, out["far"]), (-.5, out["near"])),
         "far - far, other kinds": con((1, out["far"]), (-1, x)),
         "month - half of all": con((1, out["near, month over years"]), (-.5, out["near, years"]))}
    seen = low(out["near"]) > 1
    width = []
    if seen and c["far - half near"][2] < 0:
        width.append("narrow")
    if low(out["far"]) > 1 and c["far - far, other kinds"][1] > 0:
        width.append("reaches")
    if low(out["far"], 1) < WIDE:
        width.append("not wide")
    lasts = "no answer"
    if low(out["near, years"]) > 1:
        m = c["month - half of all"]
        lasts = "lasting" if m[1] > 0 else "short" if m[2] < 0 else "no answer"
    out["far, other kinds"] = x
    return out, c, "+".join(width) or "no answer", lasts


def line(D, name, q, v):
    if v[1] is None:
        return f"{name:44s} pairs {q.pairs:7d}  met {v[2][0]:6.0f}  expected {v[2][1]:7.1f}  no lift"
    s = spread(D, [(1, v[1])])
    return (f"{name:44s} pairs {q.pairs:7d}  met {v[2][0]:6.0f}  expected {v[2][1] * v[2][2]:7.1f}  "
            f"lift {v[0]:5.2f}  ({v[0] * np.exp(-Z * s):.2f} to {v[0] * np.exp(Z * s):.2f})")


def main():
    base = sys.argv[1].rstrip("/") + "/"
    D, lost = P.read(base)
    add_blocks(D)
    T, info = P.pair_table(D, P.spoken(base, D["names"]))
    S, X = D["sperm"], D["other"]
    print("ship-days", len(S), "ships", len(D["names"]), "with sperm whales", S.sum(), "with other named kinds", X.sum())
    print("left out", dict(lost)); print(info)
    print("Every pair is counted from both ships, so 'met' is twice the number of joint meetings.\n")
    Q = plan(D, T)
    out, c, w, l = decide(D, Q, S, X)
    print("PLANNED")
    for k, q in Q.items():
        print(line(D, k, q, out[k]))
    print(line(D, "far, partner met another kind", Q["far"], out["far, other kinds"]))
    for k, v in c.items():
        print(f"{k:44s} {v[0]:+.2f}  ({v[1]:+.2f} to {v[2]:+.2f})")
    print("VERDICT  width:", w, "| lasting:", l)
    print("\nPLANNED CURVES, no verdict")
    for name, base_ in (("20-40 days off", MONTH), ("two years off", YEARS)):
        for b in (NEAR, MID, FAR, VERY):
            q = Lift(D, T, b, DAY, base_)
            for who, R in (("sperm", S), ("other kinds", X)):
                print(line(D, f"0-1 day, {b[0]}-{b[1]} km, {who}, over {name}"[:60], q, q.value(S, R)))
            if base_ is YEARS:
                q = Lift(D, T, b, MONTH, YEARS)
                print(line(D, f"20-40 days, {b[0]}-{b[1]} km, over two years off", q, q.value(S, S)))
    for lag in ((0, 0), (1, 1), (2, 3), (4, 7), (8, 14)):
        for b in (NEAR, FAR):
            q = Lift(D, T, b, lag, MONTH)
            print(line(D, f"{lag[0]}-{lag[1]} days, {b[0]}-{b[1]} km", q, q.value(S, S)))
    for b in (NEAR, FAR):
        q = Lift(D, T, b, DAY, MONTH)
        print(line(D, f"other kinds with other kinds, {b[0]}-{b[1]} km", q, q.value(X, X)))
    for h, name in ((0, "even years"), (1, "odd years")):
        e = (D["year"][T["a"]] % 2 == h) & (D["year"][T["b"]] % 2 == h)
        for b in (NEAR, FAR):
            q = Lift(D, T, b, DAY, MONTH, e)
            print(line(D, f"{name}, {b[0]}-{b[1]} km", q, q.value(S, S)))


if __name__ == "__main__":
    main()
