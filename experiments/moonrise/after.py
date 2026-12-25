"""Checks chosen AFTER the score. python3 -I after.py BINS

1 is the test blind to the moon? hours with a bright moon up against hours with it down, any night, no picking (what Cohen 2023 saw by phase)
2 a slow change: the third and fourth hour after a moonrise
3 number of clicks instead of pieces with clicks
4 do recorders differ more than chance?
Errors: 32 false moons, as in the plan."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moonrise as m
import sky

B = m.load(sys.argv[1])
SEAS = {sea: {s: B[sea, s] for s in m.SITES[sea]} for sea in m.SITES}
ROWS = {"sperm": 0, "near": 1}


def level(g, x, row, sea, site, shift):
    """per night: share of pieces with clicks with the moon up and bright, and with the moon down, same clock hour within 15 nights"""
    ok = (x[0] >= 0) & (x[row] >= 0)
    on = x[row] > 0
    la, lo = m.SITES[sea][site]
    d = sky.days(m.START[sea]) + np.arange(g.n) / m.DAY
    sun = sky.sky(d, la, lo)[0]
    dark = ok & (sun < m.DARK)
    if shift:
        dark &= g.fair
    up, down = dark & (g.moon > 15) & (g.lit >= .5), dark & (g.moon < 0)
    h = np.arange(g.n) // 12                                   # hours
    n = g.n // 12
    f = lambda q: np.stack([np.bincount(h, q & on, n), np.bincount(h, q, n)])
    U, D = f(up), f(down)
    a = e = 0.
    k = np.array([k for k in range(-15, 16) if k]) * 24
    i = np.flatnonzero(U[1] >= 6)
    T = i[:, None] + k
    q = (T >= 0) & (T < n)
    T = np.where(q, T, 0)
    q &= D[1][T] >= 6
    c = (D[1][T] * q).sum(1)
    w = c > 0
    return U[0][i][w].sum(), ((D[0][T] * q).sum(1)[w] / c[w] * U[1][i][w]).sum()


def everything(shift):
    out = {}
    for sea in SEAS:
        G = {s: m.Site(sea, s, shift) for s in SEAS[sea]}
        X = m.tables(G, SEAS[sea])
        for a, row in ROWS.items():
            if sea == "gulf" and a == "near":
                continue
            s = np.zeros(2)
            for site, g in G.items():
                g.moon = sky.sky(sky.days(m.START[sea]) + np.arange(g.n) / m.DAY - shift, *m.SITES[sea][site])[1]
                g.fair = np.ones(g.n, bool)
                s += level(g, SEAS[sea][site], row, sea, site, 0)
            out[sea, a, "1 moon up against down"] = s
        for a in ("sperm", "near"):
            if sea == "gulf" and a == "near":
                continue
            for name in ("rise", "set"):
                L = late(G, X[a], a, name)
                out[sea, a, f"2 third and fourth hour, moon{name}"] = np.array([L[2].sum(), L[3].sum()])
                L = m.gather(G, X[a], a, name)
                L = L[:, L[4] >= m.BRIGHT]
                out[sea, a, f"0 as planned, moon{name}"] = np.array([L[2].sum(), L[3].sum()])
                C = {s: np.log10(1 + np.maximum(SEAS[sea][s][ROWS[a]], 0)) for s in G}
                L = clicks(G, X[a], a, name, C)
                out[sea, a, f"3 log of clicks per piece, moon{name}"] = np.array([L[2].sum(), L[3].sum()])
                if a == "sperm":
                    for i, s in enumerate(G):
                        q = m.gather({s: G[s]}, X[a], a, name)
                        q = q[:, q[4] >= m.BRIGHT] if q.shape[1] else q
                        out[sea, a, f"4 {s} moon{name}"] = np.array([q[2].sum(), q[3].sum(), q.shape[1]])
    return out


def late(G, X, a, name):
    """the same cases and comparison windows, outcome two to four hours after. Windows without record or in daylight there are
    left out. The moon of a comparison night may rise or set in these two hours, which makes a difference look smaller"""
    out = []
    for i, (s, g) in enumerate(G.items()):
        e, T, ok, later = g.frame(a, X[s][1], name, "dark", m.WIDE)
        c = m.total(X[s][0])
        b = c[e] - c[e - 12]
        keep = (b >= 3) & (g.lit[e] >= m.BRIGHT)
        e, T, ok, b = e[keep], T[keep], ok[keep], b[keep].astype(int)
        edge = g.n - 48
        good = m.total(X[s][1] & (g.night))
        full = lambda t: (t < edge) & (good[np.minimum(t + 48, g.n)] - good[np.minimum(t + 24, g.n)] == 24)
        ok = ok & (m.CLASS[(c[T] - c[T - 12]).astype(int)] == m.CLASS[b][:, None]) & full(T)
        y = lambda t: (c[np.minimum(t + 48, g.n)] - c[np.minimum(t + 24, g.n)]) / 24
        n = np.stack([ok[:, ~later].sum(1), ok[:, later].sum(1)])
        z = y(T) * ok
        side = np.stack([z[:, ~later].sum(1), z[:, later].sum(1)]) / np.maximum(n, 1)
        two = (n > 0).sum(0)
        q = (two > 0) & full(e)
        out.append(np.stack([np.full(len(e), i), e, y(e), side.sum(0) / np.maximum(two, 1)])[:, q])
    return np.concatenate(out, 1)


def clicks(G, X, a, name, C):
    """as planned, outcome = mean over the 24 pieces of log10(1 + clicks)"""
    out = []
    for i, (s, g) in enumerate(G.items()):
        e, T, ok, later = g.frame(a, X[s][1], name, "dark", m.WIDE)
        c, z = m.total(X[s][0]), m.total(C[s])
        b = c[e] - c[e - 12]
        keep = (b >= 3) & (g.lit[e] >= m.BRIGHT)
        e, T, ok, b = e[keep], T[keep], ok[keep], b[keep].astype(int)
        ok = ok & (m.CLASS[(c[T] - c[T - 12]).astype(int)] == m.CLASS[b][:, None])
        y = lambda t: (z[t + 24] - z[t]) / 24
        n = np.stack([ok[:, ~later].sum(1), ok[:, later].sum(1)])
        w = y(T) * ok
        side = np.stack([w[:, ~later].sum(1), w[:, later].sum(1)]) / np.maximum(n, 1)
        two = (n > 0).sum(0)
        out.append(np.stack([np.full(len(e), i), e, y(e), side.sum(0) / np.maximum(two, 1)])[:, two > 0])
    return np.concatenate(out, 1)


_init = m.Site.__init__


def init(self, sea, site, shift=0.):
    _init(self, sea, site, shift)
    d = sky.days(m.START[sea]) + np.arange(self.n) / m.DAY
    self.night = sky.sky(d, *m.SITES[sea][site])[0] < m.DARK


m.Site.__init__ = init

true = everything(0)
false = [everything(s) for s in m.SHIFTS]
ch = lambda x: x[0] / max(x[1], 1e-9) - 1


def line(name, f):
    e = np.sqrt(np.mean([f(x) ** 2 for x in false]))
    v = f(true)
    print(f"{name:62s} {100 * v:+6.1f}%  ({100 * (v - 1.96 * e):+.1f} to {100 * (v + 1.96 * e):+.1f})   false moons: mean {100 * np.mean([f(x) for x in false]):+.1f}, scatter {100 * e:.1f}%")


for a in ROWS:
    seas = list(SEAS) if a == "sperm" else ["atlantic"]
    for what in ("0 as planned", "1 moon up against down", "2 third and fourth hour", "3 log of clicks per piece"):
        for group in [[s] for s in seas] + ([seas] if len(seas) > 1 else []):
            tag = f"{a} {'+'.join(group)} {what}"
            if what[0] == "1":
                line(tag, lambda x: ch(sum(x[s, a, what] for s in group)))
            else:
                r = lambda x, n: ch(sum(x[s, a, f"{what}, moon{n}"] for s in group))
                line(tag + ", moonrise", lambda x: r(x, "rise"))
                line(tag + ", turn", lambda x: (r(x, "rise") - r(x, "set")) / 2)
print("\n4 sperm whales, recorder by recorder, turn (moonrise - moonset) / 2, at least 10 cases of each")
z2 = []
for (sea, a, what) in true:
    if what.startswith("4") and what.endswith("rise"):
        f = lambda x: (ch(x[sea, a, what]) - ch(x[sea, a, what.replace("rise", "set")])) / 2
        n = [int(true[sea, a, w][2]) for w in (what, what.replace("rise", "set"))]
        if min(n) >= 10:
            line(f"{sea} {what[2:-9]}, cases {n[0]} and {n[1]}", f)
            e = np.sqrt(np.mean([f(x) ** 2 for x in false]))
            z2.append((f(true) / e) ** 2)
print(f"sum of (change / error) squared {sum(z2):.1f} over {len(z2)} recorders, about {len(z2)} expected if none changes")
