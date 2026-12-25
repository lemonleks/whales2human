"""Do sperm whales click more or less once the moon has risen? Rules: plan.md

python3 -I moonrise.py read ATLANTIC_DIR GULF_SPERM_ZIP GULF_DOLPHIN_ZIP OUT.npz    counts per 5 minutes, prints structure only
python3 -I moonrise.py count BINS                what can be used
python3 -I moonrise.py errors BINS               scatter with false moons, kept as results/errors.csv
python3 -I moonrise.py trials BINS N SEED ROW..  planted changes, tides and dolphins, see trials()
python3 -I moonrise.py score BINS CASES.csv      the one score
python3 -I moonrise.py again CASES.csv           the answer from the table of cases alone
"""
import os
import re
import sys
import zipfile

import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky

SITES = {"atlantic": {"HZ": (41.06, -66.35), "OC": (40.23, -67.98), "NC": (39.83, -69.98), "BC": (39.19, -72.23),
                      "WC": (38.37, -73.37), "NFC": (37.16, -74.47), "HAT": (35.30, -74.88), "GS": (33.67, -76.00),
                      "BP": (32.11, -77.09), "BS": (30.58, -77.39), "JAX": (30.28, -80.22)},
         "gulf": {"MC": (28.85, -88.47), "GC": (27.56, -91.17), "DT": (25.53, -84.64)}}
START = {"atlantic": np.datetime64("2016-05-01T00:00:00"), "gulf": np.datetime64("2010-05-01T00:00:00")}
SIZE = {"atlantic": 1095 * 288, "gulf": 2680 * 288}
FULL = 240                                       # seconds that must be recorded in a Gulf piece


def read(atl, sperm, dolphin, out):
    """rows: sperm = sperm whale clicks, near = common dolphin (Atlantic) or Stenella (Gulf), any = all dolphins listed. -1: no record"""
    o = {}
    names = ["SpermWhale", "ShortBeakedCommonDolphin", "RissoGg1", "RissoGg2", "ShortFinnedPilotWhale"]
    T = []
    for n in names:
        with open(os.path.join(atl, n + "_5minBin.csv")) as f:
            head = f.readline().strip().split(",")
            assert [h.split("_")[-1] for h in head[1:]] == list(SITES["atlantic"])
            assert f.readline().startswith("01-May-2016 00:00:00")
        x = np.genfromtxt(os.path.join(atl, n + "_5minBin.csv"), delimiter=",", skip_header=1, usecols=range(1, 12), dtype=np.float32)
        assert len(x) == SIZE["atlantic"], len(x)
        T.append(np.where(np.isnan(x), -1, x))
    for j, s in enumerate(SITES["atlantic"]):
        a = np.stack([t[:, j] for t in T])
        gone = (a < 0).any(0)
        print(s, "days recorded", round((~gone).sum() / 288), "smallest count above 0, sperm whale and common dolphin:",
              a[0][a[0] > 0].min(), a[1][a[1] > 0].min(), "one table without record where another has one:", int(((a < 0).any(0) & (a >= 0).any(0)).sum()))
        o["atlantic_" + s] = np.where(gone, -1, np.stack([a[0], a[1], a[1:].sum(0)])).astype(np.float32)
    S, V = zipfile.ZipFile(sperm), zipfile.ZipFile(dolphin)
    zero = START["gulf"]

    def piece(t):
        return int(((np.datetime64(t[:19]) - zero) / np.timedelta64(1, "s") + 150) // 300)
    row = re.compile(r"<Detection>\s*<Start>([^<]+)</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>", re.S)
    for s in SITES["gulf"]:
        w = np.full(SIZE["gulf"], -1.)
        for n in sorted(S.namelist()):
            if n.startswith(s + "_Sperm"):
                for t, c, rest in row.findall(S.read(n).decode()):
                    if float(re.search(r"<Bin_Effort_sec>([^<]*)<", rest).group(1)) >= FULL:
                        w[piece(t)] = float(c)
        A = []
        for code in ("Ssp", "Gg", "Gmsp"):
            files = sorted(n for n in V.namelist() if re.match(rf"XML2/{code}_{s}_\d+\.xml$", n))
            if not files:
                continue
            v = np.full(SIZE["gulf"], -1.)
            for n in files:
                text = V.read(n).decode()
                a, b = (piece(re.search(rf"<Effort>.*?<{k}>([^<]+)<", text, re.S).group(1)) for k in ("Start", "End"))
                v[a + 1:b] = np.maximum(v[a + 1:b], 0)
                for t, c, _ in row.findall(text):
                    i = piece(t)
                    if v[i] >= 0:
                        v[i] += float(c)
            A.append(v)
        near, al = A[0], np.where(np.min(A, 0) < 0, -1, np.sum(A, 0))
        print(s, "days recorded, sperm whales", round((w >= 0).sum() / 288), "Stenella", round((near >= 0).sum() / 288), "all dolphins", round((al >= 0).sum() / 288),
              "both", round(((al >= 0) & (w >= 0)).sum() / 288), "smallest count above 0", w[w > 0].min(), near[near > 0].min())
        o["gulf_" + s] = np.stack([w, near, al]).astype(np.float32)
    np.savez_compressed(out, **o)


DAY, BEFORE, AFTER = 288, 12, 24                 # pieces in a day; the hour before; the two hours after
CALM = 24                                        # comparison: the moon neither rises nor sets from 2 h before to CALM pieces after
NEAR, WIDE = 10, 45                              # comparison: the same clock time on nights up to so many days before and after
CLASS = np.array([0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5])   # pieces with clicks in the hour before: 0, 1-2, 3-5, 6-8, 9-11, 12
DARK = -15.


def total(x):
    return np.r_[0, np.cumsum(x)]


def span(c, a, b, n):
    """sum over pieces t+a .. t+b-1 for every t, and whether the window lies inside the record"""
    t = np.arange(n)
    ok = (t + a >= 0) & (t + b <= n)
    return np.where(ok, c[np.clip(t + b, 0, n)] - c[np.clip(t + a, 0, n)], 0), ok


class Site:
    """geometry of one recorder, for the true moon (shift 0) or for the moon as it stood `shift` days earlier"""

    def __init__(self, sea, site, shift=0.):
        self.n = n = SIZE[sea]
        la, lo = SITES[sea][site]
        d = sky.days(START[sea]) + np.arange(n + 1) / DAY
        self.d0 = d[0]
        hs, hm, lit, angle = sky.sky(d, la, lo)
        true = [sky.crossings(u, d, hm)[0] for u in (1, 0)]
        if shift:
            _, hm, lit, angle = sky.sky(d - shift, la, lo)
        up = np.where((hm > 0) & (hs < DARK), np.sin(np.clip(hm, 0, 90) * sky.R) * lit, 0)
        self.up = up[:n].astype(np.float32)                                     # a rough measure of moonlight, 0 to 1
        self.lit, self.angle = lit[:n].astype(np.float32), angle[:n].astype(np.float32)
        self.solar = ((d[:n] + .5 + lo / 360) % 1).astype(np.float32)           # local time of day, 0 = midnight
        self.ev, cross, real = {}, np.zeros(n + 1), np.zeros(n + 1)
        for u, name in ((1, "rise"), (0, "set")):
            i, x = sky.crossings(u, d, hm)
            cross[i] = 1
            self.ev[name] = np.round((x - d[0]) * DAY).astype(int)              # nearest border between two pieces
        for i in true:
            real[i] = 1
        c, ok = span(total(cross[:n]), -24, CALM, n)
        self.calm = ok & (c == 0)
        away = np.ones(n, bool)
        if shift:                                                               # blind trials never read a window with a true rise or set
            c, ok = span(total(real[:n]), -24, AFTER + 12, n)
            away = ok & (c == 0)
        low, ok = span(total(hs[:n] < DARK), -BEFORE, AFTER, n)
        high, _ = span(total(hs[:n] > 0), -BEFORE, AFTER, n)
        self.sky = {"dark": ok & away & (low == BEFORE + AFTER), "light": ok & away & (high == BEFORE + AFTER)}
        self.cache = {}

    def frame(self, key, rec, name, sun, reach, delay=0):
        """recorded moonrises or moonsets, their comparison windows and which of these are open"""
        q = (key, name, sun, reach, delay)
        if q not in self.cache:
            n = self.n
            good = (span(total(rec), -BEFORE, AFTER, n)[0] == BEFORE + AFTER) & self.sky[sun]
            e = self.ev[name] + delay
            e = e[(e >= BEFORE) & (e < n - AFTER)]
            e = e[good[e]]
            k = np.array([k for k in range(-reach, reach + 1) if k])
            T = e[:, None] + k * DAY
            ok = (T >= BEFORE) & (T < n - AFTER)
            T = np.where(ok, T, BEFORE)
            self.cache[q] = e, T, ok & good[T] & self.calm[T], k > 0
        return self.cache[q]


def windows(g, key, on, rec, name, sun="dark", free=None, least=3, after=(0, AFTER), reach=WIDE, delay=0):
    """on: pieces with clicks, rec: pieces recorded, free: pieces to look at (all, or those without dolphins). For every moonrise
    or moonset with the animal in at least `least` of the twelve pieces before: number of the piece, pieces with clicks before,
    share after, mean share after on earlier and on later nights of the same class, nights used on each side, recorded ones"""
    e, T, ok, later = g.frame(key, rec, name, sun, reach, delay)
    if free is not None:
        on = on & free
        f = total(free)
        size = lambda t: f[t + after[1]] - f[t + after[0]]
        need = (after[1] - after[0]) / 2                                        # at least half of the pieces after are free of dolphins
    c = total(on)
    b = c[e] - c[e - BEFORE]
    keep = b >= least
    if free is not None:
        keep &= size(e) >= need
    supply = len(e)
    e, T, ok, b = e[keep], T[keep], ok[keep], b[keep].astype(int)
    ok = ok & (CLASS[(c[T] - c[T - BEFORE]).astype(int)] == CLASS[b][:, None])
    div = after[1] - after[0]
    y, z = c[e + after[1]] - c[e + after[0]], c[T + after[1]] - c[T + after[0]]
    if free is None:
        y, z = y / div, z / div
    else:
        w = size(T)
        ok &= w >= need
        y, z = y / size(e), z / np.maximum(w, 1)
    z = z * ok
    used = np.stack([ok[:, ~later].sum(1), ok[:, later].sum(1)])
    side = np.stack([z[:, ~later].sum(1), z[:, later].sum(1)]) / np.maximum(used, 1)
    return dict(e=e, b=b, y=y, early=side[0], late=side[1], ne=used[0], nl=used[1], supply=supply)


def load(path):
    z = np.load(path)
    return {tuple(k.split("_")): z[k] for k in z.files}


def month(day):
    """number of the lunar month, from new moon to new moon"""
    return np.floor((day - 5.6) / 29.530589).astype(int)


def gather(G, X, key, name, sun="dark", sides=1, **kw):
    """one column per usable moonrise or moonset over the sites of G. X[site] = pieces with clicks, pieces recorded[, free of dolphins]"""
    out = []
    for i, (s, g) in enumerate(G.items()):
        w = windows(g, key, X[s][0], X[s][1], name, sun, *X[s][2:], **kw)
        two = (w["ne"] > 0).astype(int) + (w["nl"] > 0)
        ok = two >= sides
        exp = (w["early"] + w["late"]) / np.maximum(two, 1)
        out.append(np.stack([np.full(len(ok), i), g.d0 + w["e"] / DAY, w["y"], exp, g.lit[w["e"]], w["b"],
                             np.where(w["ne"] > 0, w["early"], -1), np.where(w["nl"] > 0, w["late"], -1)])[:, ok])
    return np.concatenate(out, 1)                                              # site, day, share after, expected, lit share, before


def change(L, keep=None):
    """relative change: share after the moonrise over the expected share, minus 1"""
    L = L if keep is None else L[:, keep]
    return L[2].sum() / L[3].sum() - 1 if L.shape[1] else np.nan


def boot(lists, rng, n=1000):
    """whole lunar months drawn anew, the same draw for every list of one sea. Sums of share and of expected share, lists x draws"""
    lists = [L for L in lists]
    ms = [month(L[1]) for L in lists]
    lo, hi = min(m.min() for m in ms if len(m)), max(m.max() for m in ms if len(m))
    m = hi - lo + 1
    d = rng.multinomial(m, np.full(m, 1 / m), n).T
    return np.array([[np.bincount(k - lo, L[2], m) @ d, np.bincount(k - lo, L[3], m) @ d] for k, L in zip(ms, lists)])


BRIGHT = .3                                      # lit share of the moon from which a moonrise counts as bright
RISE, TURN = .20, .15                            # a no needs ranges inside these limits, at moonrise and in the turn
PARTS = [(a, n, u) for a in ("sperm", "near", "clean") for n in ("rise", "set") for u in ("dark", "light", "thin")]


def tables(G, B):
    """sperm: sperm whales; near: the common dolphin; clean: sperm whales in pieces without any dolphin"""
    r = {s: x[0] >= 0 for s, x in B.items()}
    return {"sperm": {s: (x[0] > 0, r[s]) for s, x in B.items()},
            "near": {s: (x[1] > 0, r[s] & (x[1] >= 0)) for s, x in B.items()},
            "clean": {s: (x[0] > 0, r[s] & (x[2] >= 0), x[2] <= 0) for s, x in B.items()}}


def measure(G, B, parts=PARTS, **kw):
    """G: site -> geometry, B: site -> counts, both of one sea. Lists of cases by part"""
    X = tables(G, B)
    out = {}
    for a, n, u in parts:
        L = gather(G, X[a], a, n, "light" if u == "light" else "dark", **kw)
        out[a, n, u] = L if u == "light" else L[:, (L[4] < BRIGHT) == (u == "thin")]
    return out


def ranges(D, rng, n=1000):
    """D: sea -> lists by part. For each part and for Atlantic, Gulf and both: the change and its draws"""
    v, w = {}, {}
    for sea, P in D.items():
        keys = [k for k in P if P[k].shape[1]]
        b = boot([P[k] for k in keys], rng, n)
        for i, k in enumerate(keys):
            v[(sea,) + k], w[(sea,) + k] = np.array([P[k][2].sum(), P[k][3].sum()]), b[i]
    for k in {k[1:] for k in v}:
        s = [q for q in D if (q,) + k in v]
        v[("both",) + k], w[("both",) + k] = sum(v[(q,) + k] for q in s), sum(w[(q,) + k] for q in s)
    f = lambda x: x[0] / np.maximum(x[1], 1e-9) - 1
    v, w = {k: f(x) for k, x in v.items()}, {k: f(x) for k, x in w.items()}
    for sea in list(D) + ["both"]:
        for a in ("sperm", "near", "clean"):
            for u in ("dark", "light", "thin"):
                r, s = (sea, a, "rise", u), (sea, a, "set", u)
                if r in v and s in v:
                    v[sea, a, "turn", u], w[sea, a, "turn", u] = (v[r] - v[s]) / 2, (w[r] - w[s]) / 2
    return v, w


def errors():
    """scatter of each number with 32 false moons, results/errors.csv, written before the score"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "errors.csv")
    if not os.path.exists(f):
        return {}
    return {tuple(r.split(",")[:4]): float(r.split(",")[4]) for r in open(f).read().split()[1:]}


def limits(k, v, w, E):
    """95% range: the change give or take 1.96 errors. The error is the larger of two: lunar months drawn anew, and false moons"""
    x = 1.96 * max(np.nanstd(w[k]), E.get(k, 0))
    return v[k] - x, v[k] + x


def verdict(v, w, E, a="sperm"):
    """yes, no or undecided, and the reason. Numbers and order as in plan.md"""
    al = "both" if a == "sperm" else "atlantic"                                 # dolphins: the Atlantic alone, the Gulf has too few
    x = {(s, t, u): v[s, a, t, u] for s in ("atlantic", al) for t in ("rise", "set", "turn") for u in ("dark", "light")}
    q = {(s, t): limits((s, a, t, "dark"), v, w, E) for s in ("atlantic", al) for t in ("rise", "set", "turn")}
    clear = lambda r: r[0] * r[1] > 0
    if clear(q["atlantic", "turn"]):
        z = np.sign(x["atlantic", "turn", "dark"])
        why = []
        if not clear(q[al, "rise"]) or z * x[al, "rise", "dark"] <= 0:
            why.append("not seen at moonrise itself")
        if z * x[al, "set", "dark"] >= 0:
            why.append("moonset does not turn it")
        if a == "sperm" and (z * v["gulf", a, "turn", "dark"] <= 0 or not clear(q[al, "turn"])):
            why.append("not in the Gulf")
        if z * x[al, "turn", "light"] >= z * x[al, "turn", "dark"] / 2:
            why.append("there by day too")
        if a == "sperm" and z * v["both", "clean", "turn", "dark"] < z * x["both", "turn", "dark"] / 2:
            why.append("gone without dolphins")
        return ("yes", "") if not why else ("undecided", ", ".join(why))
    if max(map(abs, q[al, "rise"])) < RISE and max(map(abs, q[al, "turn"])) < TURN:
        return "no", ""
    return "undecided", "too wide"


def count(path):
    """how many moonrises and moonsets can be used. Prints nothing about the time after them"""
    B = load(path)
    for sea in SITES:
        G = {s: Site(sea, s) for s in SITES[sea]}
        X = tables(G, {s: B[sea, s] for s in G})
        for a in X:
            for sun in ("dark", "light"):
                for name in ("rise", "set"):
                    every = sum(((g.ev[name] >= BEFORE) & (g.ev[name] < g.n - AFTER)).sum() for g in G.values())
                    W = [windows(g, a, X[a][s][0], X[a][s][1], name, sun, *X[a][s][2:]) for s, g in G.items()]
                    e, l = (np.concatenate([w[k] for w in W]) for k in ("ne", "nl"))
                    print(f"{sea:8s} {sun:5s} {a:5s} moon{name}: of {every} at all recorders {sum(w['supply'] for w in W)} in full {sun} and recorded, animal there before {len(e)}, "
                          f"compared {((e > 0) | (l > 0)).sum()} (on both sides {((e > 0) & (l > 0)).sum()}, median nights {np.median((e + l)[(e + l) > 0]):.0f})")
                    L = gather(G, X[a], a, name, sun)
                    for u, q in (("bright", L[4] >= BRIGHT), ("thin", L[4] < BRIGHT)):
                        by = np.bincount(L[0, q].astype(int), minlength=len(G))
                        print(f"      {u}: {q.sum()} cases, {len(set(np.floor(L[1, q] - .5)))} dates, {len(set(month(L[1, q])))} lunar months | " + " ".join(f"{s} {c}" for s, c in zip(G, by) if c), flush=True)


SHIFTS = [z * r for r in list(range(4, 12)) + list(range(18, 26)) for z in (1, -1)]    # false moons: the true one, so many days off


def show(v, w, E, keys):
    for k in keys:
        if k in v:
            lo, hi = limits(k, v, w, E)
            print(f"   {' '.join(k):30s} {100 * v[k]:+6.1f}%  ({100 * lo:+.1f} to {100 * hi:+.1f})   months alone: scatter {100 * np.nanstd(w[k]):.1f}%, false moons {100 * E.get(k, np.nan):.1f}%")


HEAD = "sea,animal,event,time,site,day,after,expected,lit,before,earlier,later"


def score(path, out):
    """the one score. out: one line per case, enough to work out every number and the answer again"""
    B, E = load(path), errors()
    G = {sea: {s: Site(sea, s) for s in SITES[sea]} for sea in SITES}
    Y = {sea: {s: B[sea, s] for s in SITES[sea]} for sea in SITES}
    D = {sea: measure(G[sea], Y[sea]) for sea in SITES}
    with open(out, "w") as f:
        print(HEAD, file=f)
        for sea in D:
            for k, L in D[sea].items():
                for c in L.T:
                    print(sea, *k, list(SITES[sea])[int(c[0])], f"{c[1]:.4f}", *(f"{x:.4f}" for x in c[2:5]), int(c[5]), *(f"{x:.4f}" for x in c[6:]), sep=",", file=f)
    report(D, E)
    print("\nPlanned checks. Change after a moonrise in the dark, bright moon. Months: error from months drawn anew only")
    full = [("sperm", "rise", "dark"), ("sperm", "set", "dark"), ("near", "rise", "dark"), ("near", "set", "dark")]

    def line(name, D):
        rng = np.random.default_rng(3)
        v, w = ranges(D, rng, 1000)
        print(f"   {name:44s} " + " | ".join(f"{a} {t} {s} {100 * v[s, a, t, 'dark']:+.0f} ({100 * np.nanstd(w[s, a, t, 'dark']):.0f})" for a, seas in (("sperm", ("atlantic", "gulf", "both")), ("near", ("atlantic",)))
                                             for t in ("rise", "turn") for s in seas if (s, a, t, "dark") in v), flush=True)
    for name, kw in (("as planned", {}), ("within 10 days, both sides needed", dict(reach=NEAR, sides=2)), ("first hour after", dict(after=(0, 12))), ("second hour after", dict(after=(12, 24))),
                     ("whales there or not (no picking)", dict(least=0)), ("mirror: the same, 3 h before the moon", dict(delay=-36))):
        line(name, {sea: measure(G[sea], Y[sea], full, **kw) for sea in SITES})
    line("20 clicks or more needed", {sea: measure(G[sea], {s: np.where((x > 0) & (x < 20), 0, x) for s, x in Y[sea].items()}, full) for sea in SITES})
    for sea in SITES:
        for i, s in enumerate(SITES[sea]):
            if D[sea]["sperm", "rise", "dark"].shape[1] and (D[sea]["sperm", "rise", "dark"][0] == i).sum() >= 10:
                line("without " + s, {q: {k: (L[:, L[0] != i] if q == sea else L) for k, L in D[q].items()} for q in SITES})


def report(D, E):
    D = {sea: {k: L for k, L in P.items() if L.shape[1] >= 20} for sea, P in D.items()}     # fewer than 20 cases: not printed
    v, w = ranges(D, np.random.default_rng(1), 2000)
    for sea in D:
        for k in PARTS:
            L = D[sea].get(k, np.zeros((8, 0)))
            if L.shape[1]:
                print(f"{sea:8s} {' '.join(k):18s} cases {L.shape[1]:4d}, dates {len(set(np.floor(L[1] - .5)))}, lunar months {len(set(month(L[1])))}, share after {L[2].mean():.3f}, expected {L[3].mean():.3f}")
    for a, seas in (("sperm", ("atlantic", "gulf", "both")), ("near", ("atlantic", "gulf")), ("clean", ("atlantic", "gulf", "both"))):
        print({"sperm": "Sperm whales", "near": "Dolphins (common dolphin in the Atlantic, Stenella in the Gulf)", "clean": "Sperm whales, only pieces without dolphins"}[a])
        show(v, w, E, [(s, a, t, u) for u in ("dark", "light", "thin") for t in ("rise", "set", "turn") for s in seas])
    print("ANSWER sperm whales:", *verdict(v, w, E))
    print("ANSWER dolphins:", *verdict(v, w, E, "near"))


def again(cases):
    """works out the answer from the table of cases alone"""
    rows = [r.split(",") for r in open(cases).read().split()[1:]]
    D = {}
    for sea in SITES:
        D[sea] = {}
        for k in PARTS:
            q = [[list(SITES[sea]).index(r[4])] + [float(x) for x in r[5:]] for r in rows if (r[0], r[1], r[2], r[3]) == (sea,) + k]
            D[sea][k] = np.array(q).T if q else np.zeros((8, 0))
    report(D, errors())


def false_moons(path):
    """writes results/errors.csv: the scatter around 0 of every number when the moon is moved by 4 to 25 days"""
    B = load(path)
    got = {}
    rng = np.random.default_rng(0)
    for sh in SHIFTS:
        v, _ = ranges({sea: measure({s: Site(sea, s, sh) for s in SITES[sea]}, {s: B[sea, s] for s in SITES[sea]}) for sea in SITES}, rng, 10)
        for k, x in v.items():
            got.setdefault(k, []).append(x)
    print("sea,animal,event,time,scatter,mean,moons")
    for k in sorted(got):
        if k[1] == "near" and k[0] != "atlantic" and k[3] == "light":
            continue                                                            # almost no Stenella by day
        x = np.array(got[k])
        x = x[np.isfinite(x)]
        print(",".join(k) + f",{np.sqrt((x ** 2).mean()):.4f},{x.mean():.4f},{len(x)}")


def plant(on, light, q, rng):
    """q < 0: that share of the pieces with clicks is emptied at full light; q > 0: as many are added next to pieces with clicks"""
    if q < 0:
        return on & (rng.random(len(on)) >= -q * light)
    near = np.convolve(on, np.ones(7), "same") > 0
    room = near & ~on & (light > 0)
    p = q * (on * light).sum() / max((room * light).sum(), 1e-9)
    return on | (room & (rng.random(len(on)) < p * light))


def moonlight(g, shape):
    return (g.up > 0).astype(np.float32) if shape == "step" else np.minimum(g.up / .2, 1)


def ar(n, tau, rng):
    f = np.exp(-1 / tau)
    return lfilter([np.sqrt(1 - f * f)], [1, -f], rng.standard_normal(n + 3000))[3000:]


def made(g, x, rng, phase, night=(.3, 1.), tide=0., diurnal=0.):
    """made-up sperm whales and dolphins at one recorder: runs of 15 minutes, 3 hours and 36 hours, a rhythm of the night, seasons,
    tides of 12.42 h and 24.84 h locked to the moon's place in the sky, the same at all recorders (the hardest case); as common as the real ones, with the real gaps"""
    n = g.n
    t = np.arange(n)
    day = np.cos(2 * np.pi * g.solar)
    out = []
    for row, amp in ((0, night[0]), (1, night[1])):
        z = .67 * ar(n, 432, rng) + .63 * ar(n, 36, rng) + .39 * ar(n, 3, rng) + amp * day
        z += .5 * np.cos(2 * np.pi * (t / 105192 - rng.random()))
        z += tide * np.cos(2 * g.angle - phase) + diurnal * np.cos(g.angle - phase)
        r = x[row] >= 0
        out.append(z > np.quantile(z, 1 - (x[row][r] > 0).mean()))
    return out


def trials(path, N, seed, rows):
    """each row is world:whales:dolphins:light:hidden:tide:diurnal. world real = the tables with a false moon, made = made-up animals"""
    B, E = load(path), errors()
    todo = {}
    for name in rows:
        f = name.split(":")
        f += ["0", "0", "0", "step", "0", "0", "0"][len(f):]
        todo[name] = dict(world=f[0], qs=float(f[1]), qd=float(f[2]), shape=f[3], hide=float(f[4]), tide=float(f[5]), diurnal=float(f[6]),
                          rng=np.random.default_rng([seed] + [ord(c) for c in name]), res=[], est=[], cover=[])
    keep = {}
    for i in range(N):
        for world in ("real", "made"):
            if not any(t["world"] == world for t in todo.values()):
                continue
            sh = SHIFTS[i % len(SHIFTS)] if world == "real" else 0
            H = keep.get(sh) or {sea: {s: Site(sea, s, sh) for s in SITES[sea]} for sea in SITES}
            if world == "made":
                keep[0] = H
            for t in todo.values():
                if t["world"] == world:
                    one_trial(t, H, B, E)
    for name, t in todo.items():
        est = np.array(t["est"])
        print(f"== {name} ({N} sets)")
        for j, a in enumerate(("sperm whales", "dolphins")):
            c = [r[j] for r in t["res"]]
            why = {}
            for x, y in c:
                if x == "undecided":
                    why[y] = why.get(y, 0) + 1
            print(f"   {a}: yes {sum(x == 'yes' for x, _ in c)}, no {sum(x == 'no' for x, _ in c)}, undecided {sum(x == 'undecided' for x, _ in c)}", why)
        for k, m, s, c in zip(KEYS, est.mean(0), est.std(0), np.mean(t["cover"], 0)):
            print(f"      {' '.join(k):30s} mean {100 * m:+6.1f}%, scatter {100 * s:4.1f}%, range holds 0 in {100 * c:3.0f}%")


def one_trial(t, H, B, E):
    rng, D = t["rng"], {}
    phase = rng.random() * 2 * np.pi
    for sea in SITES:
        Y = {}
        for s, g in H[sea].items():
            x = B[sea, s]
            li = moonlight(g, t["shape"])
            if t["world"] == "real":
                a, d, o = x[0] > 0, x[1] > 0, x[2] > x[1]
            else:
                a, d = made(g, x, rng, phase, tide=t["tide"], diurnal=t["diurnal"])
                o = np.zeros(g.n, bool)
            a = plant(a, li, t["qs"], rng) if t["qs"] else a
            d = plant(d, li, t["qd"], rng) if t["qd"] else d
            if t["hide"]:
                a = a & ~((d | o) & (rng.random(g.n) < t["hide"]))
            Y[s] = np.stack([np.where(x[0] < 0, -1, a), np.where(x[1] < 0, -1, d), np.where(x[2] < 0, -1, d | o)]).astype(np.int8)
        D[sea] = measure(H[sea], Y)
    v, w = ranges(D, rng, 400)
    t["res"].append((verdict(v, w, E), verdict(v, w, E, "near")))
    t["est"].append([v[k] for k in KEYS])
    q = [limits(k, v, w, E) for k in KEYS]
    t["cover"].append([x[0] <= 0 <= x[1] for x in q])


KEYS = [("atlantic", "sperm", "rise", "dark"), ("gulf", "sperm", "rise", "dark"), ("both", "sperm", "rise", "dark"), ("both", "sperm", "set", "dark"), ("atlantic", "sperm", "turn", "dark"),
        ("gulf", "sperm", "turn", "dark"), ("both", "sperm", "turn", "dark"), ("both", "sperm", "turn", "light"), ("both", "clean", "turn", "dark"), ("both", "sperm", "rise", "thin"),
        ("atlantic", "near", "rise", "dark"), ("atlantic", "near", "turn", "dark"), ("atlantic", "near", "turn", "light")]


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(*sys.argv[2:6])
    if sys.argv[1] == "count":
        count(sys.argv[2])
    if sys.argv[1] == "errors":
        false_moons(sys.argv[2])
    if sys.argv[1] == "score":
        score(*sys.argv[2:4])
    if sys.argv[1] == "again":
        again(sys.argv[2])
    if sys.argv[1] == "trials":
        trials(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:])
