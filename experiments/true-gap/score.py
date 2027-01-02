"""Would the planned test of T-2331 have seen a whale that closes a fifth of the TRUE gap to its companion? See plan.md.

    python3 score.py replay               the planted gains as published, and the critical errors. Reads no second lander
    python3 score.py world                made-up whales that do follow the true gap: does the short cut in Gain give what the full program gives?
    python3 score.py design               made-up second landers with known errors: which verdict comes out how often
    python3 score.py fake OUT.csv.gz      a made-up table, to try the next line on
    python3 score.py score both.csv.gz    the planned score, once"""
import csv
import gzip
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forecast"))
import forecast as F                                                                              # noqa: E402

KINDS = ("side", "rate", "depth", "pace")
NAME = dict(side="sideways speed, m/s", rate="speed up or down, m/s", depth="depth, m", pace="click pace, log")
FOUND = dict(side=3.9, rate=.1, depth=2.4, pace=.7)         # upper end of "what another whale adds to its own", ../forecast/corrected/test.txt, in %
PLANTED = {.2: dict(side=9.0, rate=5.1, depth=8.8, pace=10.5), .1: dict(side=4.9, rate=.9, depth=3.5, pace=4.6)}    # ../forecast/corrected/plant.txt, in %
SHARES = np.round(np.arange(.05, 1.001, .05), 2)
REPS = 4000


def table_of_ranges(name):
    r = list(csv.DictReader(gzip.open(HERE.parent / "forecast" / f"{name}.csv.gz", "rt")))
    key = {}
    for x in r:
        key.setdefault((x["recording"], x["whale"]), len(key))
    out = np.full((len(key), 30), np.nan)
    for x in r:
        if int(x["minute"]) < 30:
            out[key[x["recording"], x["whale"]], int(x["minute"])] = float(x["range"])
    return out


def cases(kind):
    """The forecasts of F.cases on the development seasons, in the same order, and with them how much of the error of one minute stands in the two past values.
    ex, eo: factor of the squared error of one minute (m/s, m, log) if it is the same everywhere. rx, ro: if it grows with the range, per km squared"""
    names = F.FILES["development"][kind == "pace"]
    c = F.cases(kind, names)
    ex, eo, rx, ro = [], [], [], []
    for name in names:
        with np.errstate(all="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            v, b, e, rec, site = F.table(kind, name)
            far = table_of_ranges(name) / 1000 if kind != "pace" else np.ones_like(v)
            if kind in ("pace", "depth"):
                v = v - F.usual(v, F.stamp(rec), rec, site)[:, None]
            one = np.where(np.isfinite(v), 1., np.nan)
            n = np.nansum(F_stack(one), 0)
            past, nxt, part = F.window(v, -2, -1), F.window(v, 1, 2), 1 / np.maximum(n, 1)
            wide = np.nansum(F_stack(one * far ** 2), 0) / np.maximum(n, 1) ** 2
            bp, bn, whole, mid = F.window(b, -2, -1), F.window(b, 1, 2), np.nanmean(v, 1), np.nanmedian(b, 1)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                here = S[(rec[S] == rec[i]) & (S != i) & (abs(F.turn(mid[S] - mid[i])) >= F.APART)]
                for m in np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i])):
                    for j in here[np.isfinite(past[here, m])]:
                        q = np.cos(np.radians(bp[j, m] - bn[i, m])) ** 2 if kind == "side" else 1.
                        ex.append(q * part[j, m]), eo.append(part[i, m]), rx.append(q * wide[j, m]), ro.append(wide[i, m])
    c.update(ex=np.array(ex), eo=np.array(eo), rx=np.array(rx), ro=np.array(ro))
    assert len(ex) == len(c["y"])
    k = np.isfinite(c["another"] + c["own"])
    return {a: x[k] for a, x in c.items()}


def F_stack(v):
    """the two minutes before each minute"""
    w = np.pad(v, ((0, 0), (2, 0)), constant_values=np.nan)
    return np.stack([w[:, :-2], w[:, 1:-1]])


class Gain:
    """What another whale adds to the own past, in % of the squared error of naming the usual, if the whale closes a share of the true gap. The program of T-2331
    (forecast.py plant) plants y + share (x - o) with the measured x and o. Here the whale follows the true ones, and the forecast still has the measured ones. With
    errors that are independent of everything else only these mean products change: x y' and o y' and y' y'. Without errors it is his number to the last digit"""

    def __init__(self, kind):
        self.fill(cases(kind))

    def fill(self, c):
        w = F.weights(c)
        week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
        self.week, g = np.unique(week, return_inverse=True)
        B = lambda v: np.bincount(g, w * v)
        x, o, y = c["another"], c["own"], c["y"]
        self.n = len(y)
        self.xx, self.oo, self.xo, self.yx, self.yo, self.yy = B(x * x), B(o * o), B(x * o), B(y * x), B(y * o), B(y * y)
        self.err = dict(even=(B(c["ex"]), B(c["eo"])), far=(B(c["rx"]), B(c["ro"])))
        self.real = lambda V, how: 1 - min(V, self.most(how)) * self.err[how][0].sum() / self.xx.sum()

    def most(self, how):
        """no more than all that is seen can be error"""
        return min(self.xx.sum() / self.err[how][0].sum(), self.oo.sum() / self.err[how][1].sum())

    def __call__(self, share, V=0., how="even"):
        V = min(V, self.most(how))
        s, (vx, vo) = share, (V * q for q in self.err[how])
        yx, yo = self.yx + s * (self.xx - vx - self.xo), self.yo + s * (self.xo - self.oo + vo)
        yy = self.yy + s * s * (self.xx - vx + self.oo - vo - 2 * self.xo) + 2 * s * (self.yx - self.yo)
        gain = 0.
        for u in range(len(self.week)):                     # each week with the strengths of the others, as he did
            k = np.arange(len(self.week)) != u
            oo, xo, xx, a, b = (q[k].sum() for q in (self.oo, self.xo, self.xx, yo, yx))
            p = a / oo
            q, r = np.linalg.solve([[oo, xo], [xo, xx]], [a, b])
            gain += -2 * p * yo[u] + p * p * self.oo[u] + 2 * q * yo[u] + 2 * r * yx[u] - q * q * self.oo[u] - r * r * self.xx[u] - 2 * q * r * self.xo[u]
        return 100 * gain / yy.sum()

    def critical(self, found, how, share=.2):
        """the squared error of one minute at which the gain falls to the upper end that was found"""
        lo, hi = 0., self.most(how)
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self(share, m, how) > found else (lo, m)
        return lo


HOW = dict(side="far", rate="even", depth="even", pace="even")


def squares(kind, d, r):
    """per whale-minute: half the squared difference of the landers, and what it is divided by"""
    return d ** 2 / 2, (r ** 2 if HOW[kind] == "far" else np.ones_like(d))


def spread(day, num, den, seed=0):
    """ratio of sums, and the wider of two 95% ranges: days drawn again, and days left out in turn, with Student's t on the log"""
    u, i = np.unique(day, return_inverse=True)
    a, b = np.bincount(i, num), np.bincount(i, den)
    v = a.sum() / b.sum()
    if len(u) < 3:
        return v, 0., np.inf
    k = np.random.default_rng(seed).integers(len(u), size=(REPS, len(u)))
    lo, hi = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
    out = np.log((a.sum() - a) / (b.sum() - b))
    se = np.sqrt((len(u) - 1) / len(u) * ((out - out.mean()) ** 2).sum())
    n, z = len(u) - 1, 1.959964
    t = z + (z ** 3 + z) / (4 * n) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * n * n)            # Student's t for n degrees of freedom, good to 1% from n = 5 on
    return v, min(lo, v * np.exp(-t * se)), max(hi, v * np.exp(t * se))


def verdict(G, kind, lo, hi, share):
    """lo, hi: range of the squared error of one minute"""
    f, how = FOUND[kind], HOW[kind]
    return "STILL EXCLUDED" if G(share, hi, how) > f else "COULD HAVE HIDDEN" if G(share, lo, how) <= f else "CANNOT TELL"


def smallest(G, kind, V):
    """the smallest share from which on everything is excluded, None if not even the whole gap"""
    k = np.array([G(s, V, HOW[kind]) > FOUND[kind] for s in SHARES])
    return None if not k[-1] else float(SHARES[len(k) - np.argmin(k[::-1])]) if not k.all() else float(SHARES[0])


def bound(kind):
    """No second lander needed: half the mean squared change between neighbouring minutes of one whale in the published table of AMAR384. Real changes are in it too, so the error is no larger"""
    v = published(kind)
    s = np.array([(x[0] - y[0], (x[1] ** 2 + y[1] ** 2) / 2e6) for (a, w, n), x in v.items() for y in [v.get((a, w, n + 1))] if y])
    return (s[:, 0] ** 2 / 2).sum() / (s[:, 1].sum() if HOW[kind] == "far" else len(s)), len(s)


def world():
    """Row by row made-up forecasts on the real weights and weeks: true past of both, errors on top, and a whale that closes a fifth of the true gap"""
    for kind in KINDS[:3]:
        G, how = Gain(kind), HOW[kind]
        c = cases(kind)
        ex, eo = (c["rx"], c["ro"]) if how == "far" else (c["ex"], c["eo"])
        sx, g, got = np.sqrt(np.average(c["another"] ** 2, weights=F.weights(c))), np.random.default_rng(3), []
        V = .5 * G.critical(FOUND[kind], how)
        for _ in range(200):
            n = len(ex)
            X = sx * .8 * g.normal(size=n)
            O = .3 * X + sx * .8 * g.normal(size=n)
            y = .4 * O + .1 * X + sx * .8 * g.normal(size=n)
            x, o = X + np.sqrt(V * ex) * g.normal(size=n), O + np.sqrt(V * eo) * g.normal(size=n)
            full, short = Gain.__new__(Gain), Gain.__new__(Gain)
            for q, z in ((full, y + .2 * (X - O)), (short, y)):
                q.fill(dict(c, another=x, own=o, y=z))
            got.append((full(0.), short(.2, V, how), short(.2)))
        m, e = np.mean(got, 0), np.std(got, 0) / np.sqrt(len(got))
        print(f"{NAME[kind]}: true gap planted, full program {m[0]:.2f}%, short cut {m[1]:.2f}% (each +- {e[0]:.2f}). Planted on the measured gap, as published: {m[2]:.2f}%")


def fake(path):
    """the columns of both.csv.gz with made-up values where layout.csv says that there is one"""
    g, rows = np.random.default_rng(5), {}
    for r in csv.DictReader(open(HERE / "layout.csv")):
        rows.setdefault((r["day"], r["track"], r["minute"]), {})[r["kind"]] = float(r["km"] or "nan")
    size = dict(side=(.7, .5), rate=(.5, .2), depth=(200, 20), pace=(.25, .05))
    names = ["recording_384", "whale_384", "recording_705", "whale_705", "minute"] + [f"{k}_{n}" for k in ("side", "rate", "depth", "pace", "range") for n in (384, 705)]
    with gzip.open(path, "wt") as f:
        f.write(",".join(names) + "\n")
        for (day, track, minute), have in rows.items():
            out = [f"{day}T{int(track) // 4:06d}Z", track, "x", "0", minute]
            for k, (a, b) in size.items():
                v = a * g.normal()
                out += [f"{v + b * g.normal():.4f}" if k in have else "" for _ in range(2)]
            km = np.nanmax([*have.values(), 0.]) * 1000
            f.write(",".join(map(str, [*out, *([f"{km:.0f}"] * 2 if km else ["", ""])])) + "\n")


def load(path):
    rows = list(csv.DictReader(gzip.open(path, "rt")))
    num = lambda k: np.array([float(r[k]) if r[k] else np.nan for r in rows])
    t = {k: num(k) for k in rows[0] if k[-4:] in ("_384", "_705") and k.split("_")[0] in (*KINDS, "range")}
    t.update(rec=np.array([r["recording_384"] for r in rows]), whale=np.array([int(r["whale_384"]) for r in rows]), minute=np.array([int(r["minute"]) for r in rows]))
    return t


def differ(t, kind):
    """whale-minutes with a value on both landers: their number, the difference, the mean range in km. For the depth less the mean difference, since a depth is scored less the usual one"""
    a, b = t[f"{kind}_384"], t[f"{kind}_705"]
    k = np.flatnonzero(np.isfinite(a) & np.isfinite(b))
    d = a[k] - b[k]
    return k, d - d.mean() if kind == "depth" else d, np.sqrt((t["range_384"][k] ** 2 + t["range_705"][k] ** 2) / 2) / 1000


def published(kind):
    """value and range by recording, whale and minute of the table of T-2331 that the forecast learned from"""
    return {(r["recording"][8:], int(r["whale"]), int(r["minute"])): (float(r[kind]), float(r["range"])) for r in csv.DictReader(gzip.open(HERE.parent / "forecast/2018-2019.csv.gz", "rt"))
            if r["recording"].startswith("AMAR384.") and r[kind]}


def score(path):
    t = load(path)
    link = {(r["recording"], int(r["whale_2986"])): int(r["whale_2331"]) for r in csv.DictReader(open(HERE / "link.csv"))}
    place = {k: n for n, k in enumerate(zip(t["rec"].tolist(), t["whale"].tolist(), t["minute"].tolist()))}
    for kind in KINDS:
        G, how, f = Gain(kind), HOW[kind], FOUND[kind]
        k, d, r = differ(t, kind)
        day = np.array([q[:8] for q in t["rec"][k]])
        two = lambda V: np.sqrt(V * (4 if how == "far" else 1))
        V, lo, hi = spread(day, *squares(kind, d, r))
        most, pairs = bound(kind) if kind != "pace" else (np.inf, 0)
        line = lambda V, h=how, s=.2: f"{G(s, V, h):.1f}%"
        print(f"\n{NAME[kind].upper()}\n{len(k)} whale-minutes on both landers, {len({(a, b) for a, b in zip(t['rec'][k], t['whale'][k])})} tracks, {len(set(day))} days")
        print(f"  one minute is wrong by {two(V):.3g} ({two(lo):.3g} to {two(hi):.3g}){' at 2 km' if how == 'far' else ''}")
        if pairs:
            print(f"  without the second lander: by {two(most):.3g} at most, if every change from minute to minute in the published table were error ({pairs} pairs)")
        hi = max(min(hi, most), lo)
        print(f"  of the companion's mean square over two minutes {G.real(V, how):.0%} is real ({G.real(hi, how):.0%} to {G.real(lo, how):.0%})")
        for share, word in ((.2, "a fifth"), (.1, "a tenth")):
            print(f"  {word} of the gap closed, critical error {two(G.critical(f, how, share)):.3g}: true gap {line(V, s=share)} ({line(hi, s=share)} to {line(lo, s=share)}), measured gap, as published, {line(0, s=share)}. Found at most {f}%."
                  f" {verdict(G, kind, lo, hi, share)}")
        print(f"  smallest share still excluded: {smallest(G, kind, V)} (lower end of the error {smallest(G, kind, lo)}, upper end {smallest(G, kind, hi)}), as published {smallest(G, kind, 0.)}")
        attack(t, kind, G, k, d, r, day, V, two, line, place, link)


def attack(t, kind, G, k, d, r, day, V, two, line, place, link):
    """no vote"""
    how = HOW[kind]
    num, den = squares(kind, d, r)
    other = "even" if how == "far" else "far"
    if np.isfinite(r).all() and kind != "pace":
        q = num.sum() / (r ** 2 if other == "far" else np.ones_like(r)).sum()
        print(f"  - error {'the same everywhere' if other == 'even' else 'growing with the range'}: {line(q, other)}")
    print(f"  - all of the difference is the fault of one lander: {line(2 * V)}")
    g = np.unique(t["rec"][k], return_inverse=True)[1]
    w = 1 / np.bincount(g)[g]
    print(f"  - every recording alike: {line((w * num).sum() / (w * den).sum())}")
    u, c = np.unique(day, return_counts=True)
    out = [line(num[day != q].sum() / den[day != q].sum()) for q in u]
    print(f"  - one day left out: " + ", ".join(f"{q} {v}" for q, v in zip(u, out)))
    for label, m in (("to 4 November", day < "20191105"), ("from 5 November, when AMAR384 leaned more", day >= "20191105")):
        print(f"  - {label}: {line(num[m].sum() / den[m].sum())} ({m.sum()})")
    a, b = t[f"{kind}_384"], t[f"{kind}_705"]
    nxt = [(i, place[q]) for i in k for q in [(t["rec"][i], t["whale"][i], t["minute"][i] + 1)] if q in place and np.isfinite(a[place[q]] + b[place[q]])]
    i, j = np.array(nxt).T
    off = a - b - (np.nanmean(a - b) if kind == "depth" else 0)
    print(f"  - does the second lander see the same movement? Likeness of the two in the same minute {np.corrcoef(a[k], b[k])[0, 1]:+.2f}, one minute off {np.corrcoef(np.r_[a[i], a[j]], np.r_[b[j], b[i]])[0, 1]:+.2f} ({len(i)})")
    print(f"  - likeness of the errors of neighbouring minutes {(off[i] * off[j]).sum() / np.sqrt((off[i] ** 2).sum() * (off[j] ** 2).sum()):+.2f}")
    p = [(x, y) for n, x in enumerate(k) for y in k[n + 1:] if t["rec"][x] == t["rec"][y] and t["minute"][x] == t["minute"][y] and t["whale"][x] != t["whale"][y]]
    if p:
        i, j = np.array(p).T
        print(f"  - likeness of the errors of two whales in one minute {(off[i] * off[j]).sum() / np.sqrt((off[i] ** 2).sum() * (off[j] ** 2).sum()):+.2f} ({len(i)})")
    if kind == "pace":
        return
    back = {(a_, b_): w for (a_, w), b_ in link.items()}
    m = [(q, place[a_, back[a_, w_], n]) for (a_, w_, n), q in published(kind).items() if (a_, w_) in back and (a_, back[a_, w_], n) in place]
    m = [(q, n) for q, n in m if np.isfinite(b[n])]
    if m:
        e = np.array([q[0] - b[n] for q, n in m])
        e = e - e.mean() if kind == "depth" else e
        s = np.array([(q[1] ** 2 + t["range_705"][n] ** 2) / 2e6 for q, n in m]) if how == "far" else np.ones(len(e))
        v = max((e ** 2).sum() / s.sum() - V, 0)
        print(f"  - the published values themselves against the second lander, {len(e)} whale-minutes: wrong by {two(v):.3g}, a fifth {line(v)}, a tenth {line(v, s=.1)}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "replay"
    if mode == "world":
        world()
    if mode == "score":
        score(sys.argv[2])
    if mode == "fake":
        fake(sys.argv[2])
    for kind in KINDS if mode in ("replay", "design") else ():
        G, how = Gain(kind), HOW[kind]
        two = lambda V: np.sqrt(V * (4 if how == "far" else 1))
        if mode == "replay":
            print(f"{NAME[kind]}, {G.n} forecasts. Found at most {FOUND[kind]}%")
            for share, was in PLANTED.items():
                c = G.critical(FOUND[kind], how, share)
                print(f"  {share:.0%} of the measured gap adds {G(share):.1f}% (published {was[kind]}). Of the true gap it adds as little as was found if one minute is wrong by {two(c):.3g}"
                      f"{' at 2 km, growing with the range' if how == 'far' else ''}, when {G.real(c, how):.0%} of the companion's mean square is real")
            if kind != "pace":
                v, n = bound(kind)
                print(f"  the error of one minute is {two(v):.3g} at most ({n} pairs of neighbouring minutes)")
        else:
            rows = [r for r in csv.DictReader(open(HERE / "layout.csv")) if r["kind"] == kind]
            day, track, r = (np.array([x[k] or "nan" for x in rows]) for k in ("day", "track", "km"))
            r, tr, dy = r.astype(float), np.unique(track, return_inverse=True)[1], np.unique(day, return_inverse=True)[1]
            print(f"{NAME[kind]}: {len(rows)} whale-minutes, {tr.max() + 1} tracks, {dy.max() + 1} days")
            most = bound(kind)[0] if kind != "pace" else np.inf
            for wrong in dict(side=(.2, .3, .4, .5, .6, .65, .7), rate=(.1, .2, .3, .35, .4), depth=(10, 27), pace=(.05, .1, .2))[kind]:
                true, g, out = wrong ** 2 / (4 if how == "far" else 1), np.random.default_rng(7), []
                for _ in range(400):
                    size = np.exp(g.normal(0, .25, dy.max() + 1))[dy] * np.exp(g.normal(0, .35, tr.max() + 1))[tr] / np.exp(.25 ** 2 + .35 ** 2)      # days and tracks differ in how good they are
                    d = np.sqrt(2 * true) * (r if how == "far" else 1) * size * g.standard_t(5, len(rows)) / np.sqrt(5 / 3)
                    v, lo, hi = spread(day, *squares(kind, d, r))
                    out.append((v / true, lo <= true <= hi, *(verdict(G, kind, lo, max(min(hi, most), lo), s) for s in (.2, .1)), smallest(G, kind, v)))
                say = [", ".join(f"{w} {np.mean([o[2 + n] == w for o in out]):.0%}" for w in ("STILL EXCLUDED", "CANNOT TELL", "COULD HAVE HIDDEN")) for n in (0, 1)]
                print(f"  wrong by {wrong}: a fifth {say[0]} | a tenth {say[1]} | smallest share, truth {smallest(G, kind, true)}, found half of the time {np.nanmedian([o[4] or np.nan for o in out]):.2f}"
                      f" | found/true {np.median([o[0] for o in out]):.2f}, range holds the truth {np.mean([o[1] for o in out]):.0%}")
