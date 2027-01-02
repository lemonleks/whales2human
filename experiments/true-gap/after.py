"""Checks after the score, no vote. See "Added after the score" in plan.md.

    python3 after.py both.csv.gz              checks 1 to 3 and 5 to 8, no download
    python3 after.py cap both.csv.gz          after the review: every decision with the cap on the error and without it
    python3 after.py clicks CLICKS            check 4, with the click lists of both.py
    python3 after.py learner both.csv.gz      check 9, needs scikit-learn, half an hour on one core. With depth, pace, always, close or above behind it only that"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "forecast")]
import both as B                                                                                  # noqa: E402
import score as S                                                                                 # noqa: E402
from score import F                                                                               # noqa: E402

two = lambda V, how: np.sqrt(V * (4 if how == "far" else 1))


class Loose(S.Gain):
    """as Gain, with errors that last (two minutes no better than one, the own error also in what came) or that two whales share by rho"""

    def fill(self, c):
        super().fill(c)
        w = F.weights(c)
        g = np.unique([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])], return_inverse=True)[1]
        self.lasting = np.bincount(g, w), np.bincount(g, w)
        self.both = dict(even=np.bincount(g, w * np.sqrt(c["ex"] * c["eo"])), far=np.bincount(g, w * np.sqrt(c["rx"] * c["ro"])))

    def loose(self, s, V, how, last=False, rho=0.):
        vx, vo = (V * q for q in (self.lasting if last else self.err[how]))
        co = rho * V * self.both[how]
        yx, yo = self.yx + s * (self.xx - vx - self.xo + co), self.yo + s * (self.xo - co - self.oo + vo)
        yy = self.yy + s * s * (self.xx - vx + self.oo - vo - 2 * self.xo + 2 * co) + 2 * s * (self.yx - self.yo + (vo if last else 0))
        gain = 0.
        for u in range(len(self.week)):
            k = np.arange(len(self.week)) != u
            oo, xo, xx, a, b = (q[k].sum() for q in (self.oo, self.xo, self.xx, yo, yx))
            p = a / oo
            q, r = np.linalg.solve([[oo, xo], [xo, xx]], [a, b])
            gain += -2 * p * yo[u] + p * p * self.oo[u] + 2 * q * yo[u] + 2 * r * yx[u] - q * q * self.oo[u] - r * r * self.xx[u] - 2 * q * r * self.xo[u]
        return 100 * gain / yy.sum()


def one():
    """do the published bearings run the same way round as those of T-2986?"""
    link = {(r["recording"], int(r["whale_2331"])): int(r["whale_2986"]) for r in csv.DictReader(open(HERE / "link.csv"))}
    ours = {(r["recording"], int(r["whale"]), int(r["minute"])): float(r["bearing"]) for r in csv.DictReader(gzip.open(B.WM / "minutes/BLE2018-384.csv.gz", "rt")) if r["bearing"]}
    p = [(r["recording"][8:], int(r["whale"]), int(r["minute"]), float(r["bearing"])) for r in csv.DictReader(gzip.open(B.FORECAST / "2018-2019.csv.gz", "rt")) if r["recording"][8:] >= "20191028" and r["recording"].startswith("AMAR384.")]
    q = np.array([(b, ours[r, link[r, w], m]) for r, w, m, b in p if (r, w) in link and (r, link[r, w], m) in ours])
    for s, say in ((1, "the same way round"), (-1, "the other way round")):
        d = np.exp(1j * np.radians(q[:, 0] - s * q[:, 1]))
        off = np.degrees(np.angle(d / d.mean() * abs(d.mean())))
        print(f"   {say}: half of {len(q)} whale-minutes within {np.median(abs(off)):.0f} degrees of a fixed turn")


def against(t, kind, sign):
    """published value, second lander, mean square of the range in km"""
    link = {(r["recording"], int(r["whale_2331"])): int(r["whale_2986"]) for r in csv.DictReader(open(HERE / "link.csv"))}
    place = {k: n for n, k in enumerate(zip(t["rec"].tolist(), t["whale"].tolist(), t["minute"].tolist()))}
    m = [(sign * q[0], t[f"{kind}_705"][place[a, link[a, w], n]], (q[1] ** 2 + t["range_705"][place[a, link[a, w], n]] ** 2) / 2e6, a[:8])
         for (a, w, n), q in S.published(kind).items() if (a, w) in link and (a, link[a, w], n) in place and np.isfinite(t[f"{kind}_705"][place[a, link[a, w], n]])]
    return tuple(np.array(z) for z in zip(*m))


def changes(t, kind):
    """for two neighbouring minutes: change on either lander, and the mean square of the range"""
    a, b, r = t[f"{kind}_384"], t[f"{kind}_705"], (t["range_384"] ** 2 + t["range_705"] ** 2) / 2e6
    place = {k: n for n, k in enumerate(zip(t["rec"].tolist(), t["whale"].tolist(), t["minute"].tolist()))}
    m = [(i, place[q]) for i in range(len(a)) for q in [(t["rec"][i], t["whale"][i], t["minute"][i] + 1)] if q in place and np.isfinite(a[i] + b[i] + a[place[q]] + b[place[q]])]
    i, j = np.array(m).T
    return a[j] - a[i], b[j] - b[i], (r[i] + r[j]) / 2, np.array([x[:8] for x in t["rec"][i]])


def draws(day, num, den, reps=4000, seed=0):
    u, i = np.unique(day, return_inverse=True)
    a, b = np.bincount(i, num), np.bincount(i, den)
    k = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    return a.sum() / b.sum(), a[k].sum(1) / b[k].sum(1)


def main(path):
    t = S.load(path)
    print("1. which way round")
    one()
    for kind in S.KINDS:
        G, how, f = Loose(kind), S.HOW[kind], S.FOUND[kind]
        k, d, r = S.differ(t, kind)
        day = np.array([q[:8] for q in t["rec"][k]])
        num, den = S.squares(kind, d, r)
        V, lo, hi = S.spread(day, num, den)
        both = lambda V: f"wrong by {two(V, how):.3g}, a fifth {G(.2, V, how):.1f}%, a tenth {G(.1, V, how):.1f}%"
        print(f"\n{S.NAME[kind].upper()}: found at most {f}%. As scored {both(V)}")
        if kind == "side":
            for sign in (1, -1):
                p, q, g, dd = against(t, kind, sign)
                v = max(((p - q) ** 2).sum() / g.sum() - V, 0)
                print(f"1. published values, sign {sign:+d}: likeness to the second lander {np.corrcoef(p, q)[0, 1]:+.2f} ({len(p)}), {both(v)}")
        print(f"2. without the cap: a fifth {S.verdict(G, kind, lo, hi, .2)}, a tenth {S.verdict(G, kind, lo, hi, .1)}, error {two(lo, how):.3g} to {two(hi, how):.3g}")
        if how == "even":
            g = [G.loose(s, v, how, last=True) for s in (.2, .1) for v in (V, lo, hi)]
            print(f"   errors that last: a fifth {g[0]:.1f}% ({g[2]:.1f} to {g[1]:.1f}), a tenth {g[3]:.1f}% ({g[5]:.1f} to {g[4]:.1f})")
        if kind in ("side", "rate"):
            p = S.published(kind)
            m = [(a[:8], (x[0] - y[0]) ** 2 / 2, (x[1] ** 2 + y[1] ** 2) / 2e6 if how == "far" else 1.) for (a, w, n), x in p.items() for y in [p.get((a, w, n + 1))] if y]
            D, Dr = draws(np.array([q[0] for q in m]), np.array([q[1] for q in m]), np.array([q[2] for q in m]))
            x, y, g, dd = changes(t, kind)
            R, Rr = draws(dd, x * y / 2, g if how == "far" else np.ones(len(x)), seed=1)
            E = np.percentile(Dr - Rr, [2.5, 97.5])
            print(f"3. published table, {len(m)} changes on {len({q[0] for q in m})} days: all of it {two(D, how):.3g}. Real part of its square, from {len(x)} changes on both landers, {R / D:.0%} ({np.percentile(Rr, 2.5) / D:.0%} to {np.percentile(Rr, 97.5) / D:.0%})."
                  f" So {both(D - R)}. Range {two(max(E[0], 0), how):.3g} to {two(E[1], how):.3g}: a fifth {G(.2, E[1], how):.1f} to {G(.2, max(E[0], 0), how):.1f}%, a tenth {G(.1, E[1], how):.1f} to {G(.1, max(E[0], 0), how):.1f}%")
        q = num / den
        o = q <= np.quantile(q, .95)
        print(f"5. without the largest twentieth: {both(num[o].sum() / den[o].sum())}")
        if kind == "side":
            own = t["range_384"][k] != t["range_705"][k]
            print(f"6. own range on both ({own.sum()}): {both(num[own].sum() / den[own].sum())}")
            for say, m in (("nearer than 2 km", r < 2), ("farther", r >= 2)):
                print(f"   {say} ({m.sum()}): {both(num[m].sum() / den[m].sum())}. In m/s where they are {np.sqrt(num[m].mean()):.2f}")
            print("7. shared errors of " + ", ".join(f"{rho:+.2f}: a fifth {G.loose(.2, V, how, rho=rho):.1f}%, a tenth {G.loose(.1, V, how, rho=rho):.1f}%" for rho in (-.12, .12)))
        new = dict(side=4.2, rate=0., depth=3.1).get(kind)
        if new is not None:
            say = lambda s: "STILL EXCLUDED" if G(s, hi, how) > new else "COULD HAVE HIDDEN" if G(s, lo, how) <= new else "CANNOT TELL"
            print(f"8. against {new}%, without the cap: a fifth {say(.2)}, a tenth {say(.1)}")


def cap(path):
    t = S.load(path)
    place = {k: n for n, k in enumerate(zip(t["rec"].tolist(), t["whale"].tolist(), t["minute"].tolist()))}
    for kind in S.KINDS[:3]:
        G, how, f = S.Gain(kind), S.HOW[kind], S.FOUND[kind]
        k, d, r = S.differ(t, kind)
        V, lo, hi = S.spread(np.array([q[:8] for q in t["rec"][k]]), *S.squares(kind, d, r))
        top, pairs = S.bound(kind)
        miss = dict(zip(k.tolist(), d))
        m = np.array([(miss[i], miss[j]) for i in miss for j in [place.get((t["rec"][i], t["whale"][i], t["minute"][i] + 1))] if j in miss])
        alike = (m[:, 0] * m[:, 1]).sum() / np.sqrt((m ** 2).sum(0).prod())
        print(f"{S.NAME[kind]}: error {two(V, how):.3g} ({two(lo, how):.3g} to {two(hi, how):.3g}), cap {two(top, how):.3g} from {pairs} pairs, neighbouring errors alike by {alike:+.2f}. " + ("CAP BROKEN, below the lower end" if top < lo else "cap above the lower end"))
        for share, word in ((.2, "a fifth"), (.1, "a tenth")):
            say = [f"{G(share, q, how):.1f} to {G(share, lo, how):.1f}% {S.verdict(G, kind, lo, q, share)}" for q in (max(min(hi, top), lo), hi)]
            print(f"  {word}, found at most {f}%: with the cap {say[0]} | without {say[1]}")


def clicks(folder):
    A, C = B.read(folder, B.ONE), B.read(folder, B.TWO)
    rows, strict, same = [], [], []
    for i, j, s in B.same_whales(A, C):
        x, y = B.ready(A[i]), B.ready(C[j])
        a, c = x["t"] + B.begin(i[0]), y["t"] + B.begin(j[0]) + s
        near = np.clip(np.searchsorted(c, a), 1, len(c) - 1)
        near = np.where(abs(c[near - 1] - a) < abs(c[near] - a), near - 1, near)
        hit = abs(c[near] - a) < .012
        over = min(((a >= c[0] - 1) & (a <= c[-1] + 1)).sum(), ((c >= a[0] - 1) & (c <= a[-1] + 1)).sum())
        good = hit.sum() >= 30 and hit.sum() >= .3 * over
        x2, y2 = dict(x, t=x["t"][hit], smooth=x["smooth"][hit]), dict(y, t=y["t"][near[hit]], smooth=y["smooth"][near[hit]])
        for m in range(20):
            p, q = 60. * m, 60 * m + B.begin(i[0]) - s - B.begin(j[0])
            r1, r2 = B.reach(x, p), B.reach(y, q)
            r1, r2 = r1 if np.isfinite(r1) else r2, r2 if np.isfinite(r2) else r1
            for out, u, v, ok in ((rows, x, y, True), (strict, x, y, good), (same, x2, y2, good)):
                if ok:
                    e = B.sideways(u["t"], u["smooth"], p, r1) - B.sideways(v["t"], v["smooth"], q, r2)
                    if np.isfinite(e):
                        out.append((i[0][:8], e ** 2 / 2, (r1 ** 2 + r2 ** 2) / 2e6, i))
    G = S.Gain("side")
    for say, out in (("as scored", rows), ("pairs that share 30 clicks and three in ten", strict), ("the same, and only the common clicks", same)):
        V, lo, hi = S.spread(np.array([q[0] for q in out]), np.array([q[1] for q in out]), np.array([q[2] for q in out]))
        print(f"4. {say}: {len(out)} whale-minutes of {len({q[3] for q in out})} tracks, wrong by {two(V, 'far'):.3g} ({two(lo, 'far'):.3g} to {two(hi, 'far'):.3g}), a fifth {G(.2, V, 'far'):.1f}%, a tenth {G(.1, V, 'far'):.1f}%")


def learner(path):
    import learn as L

    L.LEARNERS = ("true", "strange")
    t = S.load(path)
    size = {k: S.spread(np.array([q[:8] for q in t["rec"][S.differ(t, k)[0]]]), *S.squares(k, *S.differ(t, k)[1:]))[0] for k in S.KINDS}
    plain = F.table

    def rough(kind, name, seed=[0]):
        v, b, e, rec, site = plain(kind, name)
        seed[0] += 1
        g = np.random.default_rng(seed[0])
        far = S.table_of_ranges(name) / 1000 if kind == "side" else 1.
        return v + np.sqrt(size[kind]) * far * g.normal(size=v.shape), b, e, rec, site

    for kind, upper in (("depth", .1), ("pace", .9)):
        if {"depth", "pace"} & set(sys.argv[3:]) and kind not in sys.argv[3:]:
            continue
        names = F.FILES["development"][kind == "pace"]
        for share, rule in ((.2, "always"), (.4, "close"), (.4, "above")):
            if {"always", "close", "above"} & set(sys.argv[3:]) and rule not in sys.argv[3:]:
                continue
            out = []
            for noisy in (False, True) if kind == "depth" else (True,):            # the first takes long for the pace, and is published in ../forecast/corrected/learn-development.txt
                F.table = plain
                c = L.cases(kind, names, (share, rule))
                if noisy:
                    F.table = rough
                    c = dict(L.cases(kind, names), y=c["y"])
                g = L.cross(c)
                out.append(L.more(c, g["true"], g["strange"]))
            print(f"9. {kind}, {share:.0%} {rule}: {'as published ' + out[0] + ' | ' if len(out) > 1 else ''}error once more {out[-1]} | found at most {upper}%", flush=True)


if __name__ == "__main__":
    {"cap": lambda: cap(sys.argv[2]), "clicks": lambda: clicks(sys.argv[2]), "learner": lambda: learner(sys.argv[2])}.get(sys.argv[1], lambda: main(sys.argv[1]))()
