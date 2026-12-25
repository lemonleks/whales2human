"""Checks chosen AFTER the score. They try to break the result. They change no verdict.
usage: python3 -I after.py BRYDES_CSV BOINGS_CSV      (numpy; cross.py must lie in the same folder)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cross as c


def day(y, m, d):
    return int((np.datetime64(f"{y}-{m:02d}-{d:02d}") - np.datetime64("1970-01-01")).astype(int))


def both(q, rng, o=(0, 10)):
    """ratio in the two windows and their difference, days drawn again"""
    u, k = np.unique(q[:, 2], return_inverse=True)
    W, E, D = (np.bincount(k, q[:, z]) for z in (*o, 1))
    M = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), 2000).astype(float)
    x = np.percentile((M @ W - M @ E) / np.maximum(M @ D, 1e-9), [2.5, 97.5])
    return f"whale {ratio3(W, D)}, recorders {ratio3(E, D)}, difference {(W.sum() - E.sum()) / D.sum():.2f} ({x[0]:.2f} to {x[1]:.2f}), due {D.sum():.0f}, days {len(u)}"


def ratio3(a, b):
    return f"{a.sum() / b.sum():.2f}"


def curves(Q, m, rng, step=10, lo=-60, hi=70, boot=200):
    """Ratio by seconds since the call reached the RECORDERS and by seconds since it reached the WHALE. Then both at once:
    seen = due x f(whale's lag) x g(recorders' lag), fitted by proportional steps; f and g are each 1 on average over the lags shown."""
    a = np.arange(lo, hi, step)
    q0 = c.rows(Q, m, m)
    lead, days = q0[:, 11], q0[:, 2]
    I, J, K, D = (z for z in Q[:4])
    print("  by the recorders' clock, 10 s steps", a[0], "to", a[-1])
    for x, y in ((0, 5), (10, 20), (20, 60)):
        k = (lead >= x) & (lead < y)
        rec = [c.rows(Q, m, m, win=(s, s + step))[k, 10].sum() / (q0[k, 1].sum() * step / 20) for s in a]
        print(f"    recorders {x} to {y} s ahead:", ", ".join(f"{s}: {r:.2f}" for s, r in zip(a, rec)))
    # cells: whale's lag i, recorders' lag j = whale's lag + lead, in steps of 5 s
    h = 5
    w = np.arange(-60, 60, h)
    u, dk = np.unique(days, return_inverse=True)
    n = len(w) + 24
    O, E = np.zeros((len(u), len(w), n)), np.zeros((len(u), len(w), n))
    b = np.clip((lead + h / 2) // h, 0, 23).astype(int)
    for i, s in enumerate(w):
        x = c.rows(Q, m, m, win=(s, s + h))
        np.add.at(O, (dk, i, i + b), x[:, 0])
        np.add.at(E, (dk, i, i + b), x[:, 1])

    def fit(o, e):
        f, g = np.ones(len(w)), np.ones(n)
        for _ in range(200):
            f = o.sum(1) / np.maximum((e * g).sum(1), 1e-9)
            g = o.sum(0) / np.maximum((e * f[:, None]).sum(0), 1e-9)
            z = np.exp(np.mean(np.log(np.maximum(g[:len(w)], 1e-3))))
            g /= z
        f = o.sum(1) / np.maximum((e * g).sum(1), 1e-9)
        return np.r_[f / f.mean(), g[:len(w)] / g[:len(w)].mean()]
    r = fit(O.sum(0), E.sum(0))
    B = np.array([fit(np.tensordot(z, O, 1), np.tensordot(z, E, 1)) for z in rng.multinomial(len(u), np.full(len(u), 1 / len(u)), boot).astype(float)])
    p = np.percentile(B, [2.5, 97.5], axis=0)
    for name, off in (("whale's clock, recorders' held", 0), ("recorders' clock, whale's held", len(w))):
        print(f"  both at once, {name}:", ", ".join(f"{s}: {r[off + i]:.2f} ({p[0, off + i]:.2f}-{p[1, off + i]:.2f})" for i, s in enumerate(w)))


def main(pb, pm):
    B, M = c.Flat(c.load(pb, c.SHA_B)), c.Flat(c.load(pm, c.SHA_M))
    b, m, rng = c.Now(B), c.Now(M), np.random.default_rng(7)
    P, G = c.pairs(B, M, False), c.groups(b, m)
    q = c.rows(P, b, m)
    print("PART 1, Bryde's whale after a minke call, 10 to 30 s after arrival")
    april = (q[:, 2] >= day(2017, 4, 3)) & (q[:, 2] <= day(2017, 4, 6))
    print(f"  3 to 6 April 2017 (one group): {c.f(q[april])}; all other days: {c.wide(q[~april], G, rng)}")
    print(f"  nearer than 20 km, 3 to 20 km: {c.wide(c.rows(P, b, m, (3, 20)), G, rng)}")
    alone = []
    ok = (P[3] >= 3) & (P[3] < 45)
    A = np.sort(P[0][ok] * c.BIG + m.t[P[2][ok]] + P[3][ok] / c.C)                      # every minke arrival at every listener
    r = np.zeros(len(q))
    I, J, K, D = P
    k = (D >= 10) & (D < 45)
    t = m.t[K] + D / c.C
    # same filter as cross.rows, to know the arrival time of each row
    f = lambda z: b.F(I, z)
    g = m.F(J, m.t[K] + c.EDGE) - m.F(J, m.t[K] - c.EDGE) < 9
    k &= (t - c.EDGE >= b.first[I]) & (t + c.EDGE <= b.last[I]) & (f(t + c.EDGE) - f(t - c.EDGE) < 8) & g
    z = I[k] * c.BIG + t[k]
    assert k.sum() == len(q)
    for gap in (30, 60, 90):
        lone = np.searchsorted(A, z - .01) - np.searchsorted(A, z - gap) == 0
        print(f"  no other minke call had arrived in the {gap} s before: {c.wide(q[lone], G, rng)}, arrivals {lone.sum()}")
    print(f"  0 to 60 s after arrival: {c.wide(c.rows(P, b, m, win=(0, 60)), G, rng)}; 5 to 35 s: {c.wide(c.rows(P, b, m, win=(5, 35)), G, rng)}")
    O = c.rows(c.pairs(B, B, True), b, b)
    s = np.isin(O[:, 2], np.unique(q[:, 2]))
    print(f"  own kind, only on the 18 days of part 1: {c.f(O[s])}; own kind, same listeners on those days: {c.f(O[s & np.isin(O[:, 7], q[:, 7])])}")
    both_ways = np.intersect1d(O[:, 7], q[:, 7])
    print(f"  the {len(both_ways)} listeners that heard both kinds: own kind {c.f(O[np.isin(O[:, 7], both_ways)])}, minke {c.f(q[np.isin(q[:, 7], both_ways)])}")

    print("PART 2, minke whales")
    Q = c.pairs(M, M, True, recorders=True, km=c.KM)
    q = c.rows(Q, m, m, lead=20)
    print("  as planned:", both(q, rng))
    old, c.BIG = c.BIG, 2e9                                  # finer clock: the big number eats 4 thousandths of a second
    x = c.rows(Q, c.Now(M), c.Now(M), lead=20)
    c.BIG = old
    print(f"  with a finer clock inside the program: {x[:, 0].sum():.0f} and {x[:, 10].sum():.0f} calls")
    y = np.array([str(np.datetime64(int(d), "D"))[:7] for d in q[:, 2]])
    sea = np.array([int(z[:4]) + (int(z[5:]) >= 8) for z in y])
    for u in np.unique(sea):
        print(f"  winter ending {u}:", both(q[sea == u], rng))
    for a, z in ((10, 20), (20, 30), (30, 45)):
        print(f"  {a} to {z} km:", both(q[(q[:, 4] >= a) & (q[:, 4] < z)], rng))
    w = np.bincount(np.unique(q[:, 7], return_inverse=True)[1], q[:, 1])
    lack = np.bincount(np.unique(q[:, 7], return_inverse=True)[1], q[:, 0] - q[:, 10])
    print(f"  listeners with 3 or more calls due: {np.sum(w >= 3)}; fewer in the whale's window {np.sum(lack[w >= 3] < 0)}, fewer in the recorders' {np.sum(lack[w >= 3] > 0)}")
    print("  another idea of the recorders' moment: fewer than n recorders still have the listener's call first")
    for n in (4, 8, 12, 24, 40):
        R = c.pairs(M, M, True, recorders=True, need=n, km=c.KM)
        print(f"    n = {n}:", both(c.rows(R, m, m, lead=20), rng))
    z = c.rows(Q, m, m)
    for a, e in ((0, 5), (5, 20), (20, 60)):
        k = (z[:, 11] >= a) & (z[:, 11] < e) & (z[:, 4] >= 30)
        print(f"  30 to 45 km only, recorders {a} to {e} s ahead, 10 to 30 s after arrival at the whale: {ratio3(z[k, 0], z[k, 1])}, due {z[k, 1].sum():.0f}")
    x = c.rows(Q, m, m, lead=20, win=(-10, 10))              # the listener's call would be at the recorders together with the neighbour's
    print("  the two calls within 10 s of each other at the recorders, recorders 20 s or more ahead:", c.wide(x[:, [10, 1, 2, 3, 4, 5, 6, 7]], c.groups(m, m), rng))
    x = c.rows(Q, m, m, win=(-10, 10), fast=True, lead=20)
    print("  the same with fast neighbours:", c.wide(x[:, [10, 1, 2, 3, 4, 5, 6, 7]], c.groups(m, m), rng))
    curves(Q, m, rng)
    print("  fast callers as neighbours:", both(c.rows(Q, m, m, lead=20, fast=True), rng))
    print("  usual level from the whole 300 s either side:", both(c.rows(Q, m, m, lead=20, base=(0, 300)), rng))
    v = {}
    for _ in range(40):
        s = c.shifts(M, rng)
        w = c.Now(M, s)
        x = c.rows(Q, w, w, lead=20)
        v.setdefault("w", []).append(c.ratio(x)); v.setdefault("e", []).append(c.ratio(x, 10, 1))
    print(f"  link cut, 40 worlds: whale {min(v['w']):.2f} to {max(v['w']):.2f}, recorders {min(v['e']):.2f} to {max(v['e']):.2f}")

    print("BRYDE'S WHALES AMONG THEMSELVES, between the recorders' moment (6 recorders) and the whale's; few calls, only a look")
    for km in ((10, 45), (3, 45)):
        R = c.pairs(B, B, True, recorders=True, need=6, km=km)
        for late in (0, 5):
            I, J, K, D, E = R
            t = b.t[K] + D / c.C
            e = b.t[K] + E / c.C
            f = lambda z: b.F(I, z)
            k = (t - c.EDGE >= b.first[I]) & (t + c.EDGE <= b.last[I])
            pace = (f(t + 300) - f(t + 120) + f(t - 120) - f(t - 300)) / 360
            seen, due = (f(t + late) - f(e + late))[k].sum(), (pace * (t - e))[k].sum()
            print(f"  {km[0]}-{km[1]} km, both moments {late} s later: seen {seen}, due {due:.1f}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
