"""Did American whalers meet more sperm whales at some phases of the moon?

python3 -I moon.py synthetic            made-up voyages, no data needed
python3 -I moon.py blind  LOGFILE       real tables with FALSE months only: noise, false alarms, power
python3 -I moon.py score  LOGFILE       the one score with the true moon

LOGFILE = aowl_20250916.txt, American Offshore Whaling Logbook Data, whalinghistory.org, CC BY 4.0
SHA-256 is checked. NumPy only. The method is written out in plan.md.
"""
import csv, hashlib, sys
from datetime import date
import numpy as np

SHA = "11a186efd72cc9d6dc2313c3e40c593ff0d5c0e0d86a57443567a8c62609676e"
SYN = 29.530588861
F0 = 365.25 / SYN                      # lunar months in a year, 12.369
BALEEN = {"Right", "Whale", "Finback", "Humpback", "Bowhead", "Gray", "Blue"}
SQUID = {"Pilot", "Grampus", "Killer"}
CHI95 = 9.4877                         # chi-square, 4 degrees of freedom
JD0 = 1721424.5                        # Julian date of ordinal 0, 0 h UT


def elongation(jd):
    """Moon minus sun in longitude, radians, growing without wrap (Meeus 1998, eq. 48.4)."""
    T = (jd - 2451545.0) / 36525.0
    r = np.pi / 180
    D = (297.8501921 + 445267.1114034 * T - 0.0018819 * T**2) * r
    M = (357.5291092 + 35999.0502909 * T) * r
    A = (134.9633964 + 477198.8675055 * T + 0.0087414 * T**2) * r
    s = np.sin
    return D + r * (6.289 * s(A) - 2.100 * s(M) + 1.274 * s(2 * D - A) + 0.658 * s(2 * D)
                    + 0.214 * s(2 * A) + 0.110 * s(D))


class Table:
    """One row per ship and day: voyage number, time (UT, Julian), sets of 0/1 outcomes."""

    def __init__(self, voyage, jd, y):
        o = np.lexsort((jd, voyage))
        self.v, self.t = np.asarray(voyage)[o], np.asarray(jd, float)[o]
        self.y = {k: np.asarray(a, float)[o] for k, a in y.items()}

    def fit(self, names, f=None, off=0.0, keep=None, parts=False):
        """Relative rate curve 1 + b.x, x = cos, sin, cos 2, sin 2 of the phase (0 = new, pi = full).

        Each voyage-month (new moon to new moon) is compared only with itself."""
        t = self.t
        if f is None:
            psi = elongation(t); month = SYN
        else:                          # false month: the same moon run at another speed
            month = 365.25 / f
            psi = elongation(2451545.0 + (t - 2451545.0) * SYN / month + off)
        turn = np.floor(psi / (2 * np.pi)).astype(np.int64)
        change = np.r_[True, (np.diff(self.v) != 0) | (np.diff(turn) != 0)]
        b = np.cumsum(change) - 1
        nb = b[-1] + 1
        n = np.bincount(b, minlength=nb).astype(float)
        X = np.stack([np.cos(psi), np.sin(psi), np.cos(2 * psi), np.sin(2 * psi)])
        mx = np.stack([np.bincount(b, x, nb) for x in X]) / n
        Z = X - mx[:, b]
        out = {}
        for k in names:
            y = self.y[k] if keep is None else self.y[k] * keep[k](psi)
            e = np.bincount(b, y, nb)
            ok = (n >= month / 2) & (e > 0)
            r = np.where(ok, e / n, 0.0)
            w = np.sqrt(r[b])
            I = (Z * w) @ (Z * w).T
            hit = (y > 0) & ok[b]
            U = (Z[:, hit] * y[hit]).sum(1)
            out[k] = (np.linalg.solve(I, U), int(hit.sum()), int(ok.sum()))
            if parts:
                vb = self.v[change]
                Ub = np.stack([np.bincount(b[hit], Z[j, hit], nb) for j in range(4)])
                out[k] += ((I, Ub, vb, turn[change], ok),)
        return out


def false_months(k):
    """k speeds between 9.4 and 15.4 months a year (38.9 to 23.7 days), away from the true month,
    the calendar month and the moon's own 27.3 and 27.6 day cycles."""
    f = np.linspace(9.4, 15.4, 4 * k)
    bad = (abs(f - F0) < .15) | (abs(f - 12) < .1) | (abs(f - 13.256) < .1) | (abs(f - 13.369) < .1)
    f = f[~bad]
    return f[np.linspace(0, len(f) - 1, k).astype(int)]


GRID = np.linspace(0, 2 * np.pi, 72, endpoint=False)
GX = np.stack([np.cos(GRID), np.sin(GRID), np.cos(2 * GRID), np.sin(2 * GRID)], 1)


def swing(b):
    c = GX @ b
    return c.max() - c.min()


def swing_limit(b, V):
    """Largest difference between any two phases allowed at 95% for all pairs together (Scheffe)."""
    d = GX[:, None] - GX[None]
    return float((d @ b + np.sqrt(CHI95 * np.einsum("ijk,kl,ijl->ij", d, V, d))).max())


def chi4(q):
    return float(np.exp(-q / 2) * (1 + q / 2))


def phi(z):
    from math import erfc, sqrt
    return .5 * erfc(z / sqrt(2))


class Noise:
    def __init__(self, B):
        self.B = B
        self.V = B.T @ B / len(B)      # about zero: the mean is known to be zero
        self.Q = np.einsum("ij,jk,ik->i", B, np.linalg.inv(self.V), B)

    def p(self, b, scale=1.0):
        q = b @ np.linalg.inv(self.V) @ b / scale
        return max(chi4(q), (1 + (self.Q >= q).sum()) / (1 + len(self.Q))), q

    def along(self, b, d, scale=1.0):
        """one-sided p that b points the way d does"""
        w = np.linalg.solve(self.V, d)
        return phi(w @ b / np.sqrt(w @ self.V @ w * scale))


def verdict(bs, bo, bt, Ns, Nd, Nt, limit, scale=(1, 1, 1)):
    p1, q = Ns.p(bs, scale[0])
    p2 = Nt.along(bt, bs, scale[1])
    p3 = Nd.along(bs - bo, bs, scale[2])
    if p1 < .05:
        v = "YES" if p2 < .05 and p3 < .02 else "HELD, WHALES OR CREW" if p2 < .05 else "FOUND, NOT HELD"
    else:
        v = "NO" if swing_limit(bs, Ns.V * scale[0]) < limit else "UNDECIDED"
    return v, p1, p2, p3


def load(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA:
        sys.exit("another version of the table: " + h)
    rows = {}
    skipped = 0
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["Source"] not in ("Maury", "CoML", "Townsend"):
            continue
        try:
            d = date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal()
        except ValueError:
            skipped += 1
            continue
        try:
            lon = float(r["Lon"])
        except ValueError:
            lon = None
        c = rows.setdefault(r["Source"], {}).setdefault(r["VoyageID"], {}).setdefault(d, [None, {}])
        if lon is not None and abs(lon) <= 180:
            c[0] = lon
        if r["Encounter"] != "NoEnc":
            c[1][r["Species"]] = max(c[1].get(r["Species"], 0), 2 if r["Encounter"] == "Strike" else 1)
    for v in rows["CoML"]:
        rows["Maury"].pop(v, None)
    for v in list(rows["Townsend"]):
        if v in rows["CoML"] or v in rows["Maury"]:
            del rows["Townsend"][v]
    info = {"undated rows": skipped}

    def table(srcs, fill):
        V, T, S, H = [], [], [], []
        n = 0
        for s in srcs:
            for v, days in sorted(rows[s].items()):
                n += 1
                lon = next((c[0] for c in (days[d] for d in sorted(days)) if c[0] is not None), 0.0)
                lo, hi = min(days), max(days)
                for d in (range(lo, hi + 1) if fill else sorted(days)):
                    c = days.get(d)
                    if c and c[0] is not None:
                        lon = c[0]
                    V.append(n)
                    T.append(JD0 + d - lon / 360)   # local midnight that opens the date
                    S.append(c[1] if c else ()); H.append(c[1] if c else ())
        y = {"sperm": [("Sperm" in s) for s in S], "baleen": [bool(BALEEN & set(s)) for s in S],
             "squid": [bool(SQUID & set(s)) for s in S]}
        K = [c.get("Sperm", 0) if isinstance(c, dict) else 0 for c in H]
        y["struck"] = [k == 2 for k in K]
        y["first day"] = [bool(a) and not (i and V[i - 1] == V[i] and T[i] - T[i - 1] < 1.5 and y["sperm"][i - 1])
                          for i, a in enumerate(y["sperm"])]
        info["+".join(srcs)] = (n, len(V), {k: int(sum(a)) for k, a in y.items()})
        return Table(V, T, y)

    return table(["Maury", "CoML"], False), table(["Townsend"], True), info, (table(["Maury"], False), table(["CoML"], False))


def noise(day, cat, k):
    fs = false_months(k)
    S, O, C = [], [], []
    for i, f in enumerate(fs):
        r = day.fit(("sperm", "baleen"), f, off=(i * 7.3) % SYN)
        S.append(r["sperm"][0]); O.append(r["baleen"][0])
        C.append(cat.fit(("sperm",), f, off=(i * 7.3) % SYN)["sperm"][0])
    S, O, C = map(np.array, (S, O, C))
    return fs, S, O, C


SHAPES = {"full moon": lambda a: np.array([-a, 0, 0, 0]),
          "new and full moon": lambda a: np.array([0, 0, a, 0]),
          "mixed": lambda a: np.array([-.6 * a, .35 * a, .35 * a, 0])}


def thinner(b, rng):
    c = GX @ b
    top = 1 + c.max()

    def g(psi):
        x = b[0] * np.cos(psi) + b[1] * np.sin(psi) + b[2] * np.cos(2 * psi) + b[3] * np.sin(2 * psi)
        return rng.random(len(psi)) < (1 + x) / top
    return g


def trials(day, cat, fs, S, O, C, limit, k, seed=1):
    """Whole rule on the real tables with a false month as the moon; events thinned to plant a curve."""
    rng = np.random.default_rng(seed)
    Ns, Nd, Nt = Noise(S), Noise(S - O), Noise(C)
    one = lambda psi: np.ones(len(psi), bool)
    print(f"{'planted':34s} {'swing':>5s}  first step   " + "  ".join(["YES", "HELD?", "FOUND", "NO", "UNDEC"]))
    # no curve: every false month as if it were the moon, noise measured without its neighbours
    c = {}
    first = 0
    for i, f in enumerate(fs):
        far = abs(fs - f) > .15
        v, p1, *_ = verdict(S[i], O[i], C[i], Noise(S[far]), Noise((S - O)[far]), Noise(C[far]), limit)
        c[v] = c.get(v, 0) + 1; first += p1 < .05
    show("nothing", 0, first, c, len(fs))
    plan = [(n, w, "sperm") for n in SHAPES for w in (.1, .15, .2, .25, .3)]
    plan += [("full moon", w, "all") for w in (.2, .3)]
    for name, w, who in plan:
        b = SHAPES[name](1.0); b = b * w / swing(b)
        c = {}; first = 0
        for _ in range(k):
            f = rng.choice(fs); off = rng.random() * SYN
            g = thinner(b, rng)
            r0 = day.fit(("sperm", "baleen"), f, off)
            r = day.fit(("sperm", "baleen"), f, off, {"sperm": g, "baleen": g if who == "all" else one})
            q0 = cat.fit(("sperm",), f, off)
            q = cat.fit(("sperm",), f, off, {"sperm": g})
            sc = (r0["sperm"][1] / r["sperm"][1], q0["sperm"][1] / q["sperm"][1], r0["sperm"][1] / r["sperm"][1])
            v, p1, *_ = verdict(r["sperm"][0], r["baleen"][0], q["sperm"][0], Ns, Nd, Nt, limit, sc)
            c[v] = c.get(v, 0) + 1; first += p1 < .05
        show(f"{name}, {'every whale (crew)' if who == 'all' else 'sperm whales only'}", w, first, c, k)


def spring(bs, bt, Ns, Nt, sc=(1, 1)):
    """Holm and Jonsgard 1959: more at new AND full moon. Coefficient of cos 2, both tables weighted."""
    vs, vt = Ns.V[2, 2] * sc[0], Nt.V[2, 2] * sc[1]
    e = (bs[2] / vs + bt[2] / vt) / (1 / vs + 1 / vt); sd = (1 / vs + 1 / vt) ** -.5
    p = phi(e / sd); up = e + 1.645 * sd
    v = "SUPPORTED" if p < .025 and bs[2] > 0 and bt[2] > 0 else "NOT SUPPORTED" if up < .04 and p >= .025 else "UNDECIDED"
    return v, e, sd, p, up


def spring_trials(day, cat, fs, S, C, k, seed=2):
    rng = np.random.default_rng(seed)
    Ns, Nt = Noise(S), Noise(C)
    vs = [spring(a, b, Ns, Nt)[0] for a, b in zip(S, C)]
    print("new-and-full-moon claim, nothing planted:", {v: round(vs.count(v) / len(vs), 3) for v in sorted(set(vs))})
    for a in (.02, .03, .04, .06):
        vs = []
        for _ in range(k):
            f = rng.choice(fs); off = rng.random() * SYN
            g = thinner(np.array([0, 0, a, 0]), rng)
            r0, r = day.fit(("sperm",), f, off)["sperm"], day.fit(("sperm",), f, off, {"sperm": g})["sperm"]
            q0, q = cat.fit(("sperm",), f, off)["sperm"], cat.fit(("sperm",), f, off, {"sperm": g})["sperm"]
            vs.append(spring(r[0], q[0], Ns, Nt, (r0[1] / r[1], q0[1] / q[1]))[0])
        print(f"  planted coefficient {a:.2f}:", {v: vs.count(v) / k for v in sorted(set(vs))}, flush=True)


def score(day, cat, parts, fs, S, O, C, limit):
    Ns, Nd, Nt, No = Noise(S), Noise(S - O), Noise(C), Noise(O)
    r = day.fit(("sperm", "baleen", "squid", "struck", "first day"), parts=True); q = cat.fit(("sperm", "baleen"))
    bs, bo, bt = r["sperm"][0], r["baleen"][0], q["sperm"][0]
    v, p1, p2, p3 = verdict(bs, bo, bt, Ns, Nd, Nt, limit)
    print("\nVERDICT", v)
    print(f"step 1, any curve in the daily logs: p {p1:.4f}; largest swing allowed at 95%: {100*swing_limit(bs, Ns.V):.1f}% (limit {100*limit:.0f}%)")
    print(f"step 2, same curve in the catch charts: p {p2:.4f}\nstep 3, more than in baleen whales: p {p3:.4f}")
    print("CLAIM OF 1959: %s, coefficient %+.4f, SD %.4f, p %.4f, upper limit %+.4f" % spring(bs, bt, Ns, Nt))
    print("false months with a larger Q than the true one:", (Ns.Q >= Ns.p(bs)[1]).mean())
    for n, x, N in (("sperm, daily logs", r["sperm"], Ns), ("baleen, daily logs", r["baleen"], No), ("sperm, catch charts", q["sperm"], Nt),
                    ("baleen, catch charts", q["baleen"], None), ("pilot, grampus, killer", r["squid"], None),
                    ("sperm struck", r["struck"], None), ("sperm, first day of a run", r["first day"], None)):
        b = x[0]; c = GX @ b
        line = f"{n:26s} events {x[1]:6d} months {x[2]:5d}  b {np.round(b, 4)}  swing {100*swing(b):.1f}%, most on moon day {GRID[c.argmax()]/2/np.pi*SYN:.1f}"
        if N is not None:
            line += f"  SD {np.round(np.sqrt(np.diag(N.V)), 4)} p {N.p(b)[0]:.4f} limit {100*swing_limit(b, N.V):.1f}%"
        print(line)
    I, U, vb, turn, ok = r["sperm"][3]
    for n, g in (("voyage", vb), ("lunar month", turn)):
        _, k = np.unique(g, return_inverse=True)
        s = np.stack([np.bincount(k, u) for u in U]); J = np.linalg.inv(I)
        print("sperm, daily logs, SD with the", n, "as unit:", np.round(np.sqrt(np.diag(J @ s @ s.T @ J)), 4))
    for n, t in zip(("Maury", "Census of Marine Life"), parts):
        x = t.fit(("sperm", "baleen")); print(n, {k: (np.round(a[0], 4), a[1]) for k, a in x.items()})
    mid = np.median(day.t[day.y["sperm"] > 0])
    for n, m in (("first half of the sightings", day.t <= mid), ("second half", day.t > mid)):
        x = Table(day.v[m], day.t[m], {"sperm": day.y["sperm"][m]}).fit(("sperm",))["sperm"]; print(n, np.round(x[0], 4), x[1])
    for h in (-1, 1):
        x = Table(day.v, day.t + h, day.y).fit(("sperm",))["sperm"]; print("dates moved by", h, "day:", np.round(x[0], 4))


def show(name, w, first, c, k):
    print(f"{name:34s} {100*w:4.0f}%  {100*first/k:8.1f}%  " + "  ".join(
        f"{100*c.get(v,0)/k:5.1f}" for v in ("YES", "HELD, WHALES OR CREW", "FOUND, NOT HELD", "NO", "UNDECIDED")), flush=True)


def made_up(seed, moon=0.0, crew=0.0, habit=0.0, ships=300):
    """Voyages with clumped encounters, seasons, gaps, shared dates; true moon and calendar habits planted."""
    rng = np.random.default_rng(seed)
    V, T, ys, yb = [], [], [], []
    for v in range(ships):
        a = date(1835, 1, 1).toordinal() + int(rng.integers(0, 5000)); n = int(rng.integers(200, 1200))
        d = np.arange(a, a + n); d = d[rng.random(n) > .05]
        jd = JD0 + d - rng.uniform(-.5, .5)
        e = elongation(jd)
        dom = np.array([date.fromordinal(int(x)).day for x in d])
        h = (1 + habit * ((dom == 1) | (dom >= 30))) * (1 - crew * np.cos(e))
        for ls, m in ((ys, 1 - moon * np.cos(e)), (yb, 1.0)):
            g = np.repeat(rng.gamma(.4, 2.5, n // 6 + 2), 6)[: len(d)]       # good and bad spells of 6 days
            season = 1 + .8 * np.sin(2 * np.pi * d / 365.25 + rng.random() * 6)
            ls.append(rng.random(len(d)) < np.clip(.035 * g * season * m * h, 0, .9))
        V.append(np.full(len(d), v)); T.append(jd)
    return Table(np.concatenate(V), np.concatenate(T),
                 {"sperm": np.concatenate(ys), "baleen": np.concatenate(yb)})


def synthetic():
    for t, want in ((2451550.26, 0), (2451564.70, 180),
                    (2394024.796, 0), (2397332.106, 0)):   # last two: solar eclipses of 8 July 1842 and 28 July 1851
        print("phase angle", t, round(np.degrees(elongation(np.array([t]))[0]) % 360, 1), "expected", want)
    fs = false_months(200)
    for name, kw in (("nothing", {}), ("moon 15%", {"moon": .15}), ("crew 15%", {"crew": .15}),
                     ("calendar habit 60% on days 30, 31, 1", {"habit": .6})):
        R = []
        for s in range(20):
            d, c = made_up(10 + s, **kw), made_up(500 + s, **kw, ships=200)
            _, S, O, C = noise(d, c, 200)
            r = d.fit(("sperm", "baleen")); q = c.fit(("sperm",))
            R.append((verdict(r["sperm"][0], r["baleen"][0], q["sperm"][0], Noise(S), Noise(S - O), Noise(C), .20),
                      r["sperm"][0]))
        vs = [x[0][0] for x in R]
        print(name, {v: vs.count(v) for v in set(vs)}, "first step", sum(x[0][1] < .05 for x in R), "of 20; mean curve",
              np.round(np.mean([x[1] for x in R], 0), 3), flush=True)


if __name__ == "__main__":
    np.set_printoptions(linewidth=150, suppress=True)
    LIMIT = .20
    if sys.argv[1] == "synthetic":
        synthetic()
    else:
        day, cat, info, parts = load(sys.argv[2])
        for k, v in info.items():
            print(k, v)
        fs, S, O, C = noise(day, cat, 600)
        for n, B in (("sperm, daily logs", S), ("baleen, daily logs", O), ("sperm minus baleen", S - O), ("sperm, catch charts", C)):
            print(n, "noise SD of cos, sin, cos2, sin2:", np.round(np.sqrt(np.diag(Noise(B).V)), 4), "mean", np.round(B.mean(0), 4))
        if sys.argv[1] == "blind":
            r = day.fit(("sperm", "baleen", "squid"), fs[0]); q = cat.fit(("sperm",), fs[0])
            print("used at one false month (events, voyage-months):", {k: v[1:] for k, v in r.items()}, q["sperm"][1:])
            spring_trials(day, cat, fs, S, C, 200)
            trials(day, cat, fs, S, O, C, LIMIT, 200)
        else:
            score(day, cat, parts, fs, S, O, C, LIMIT)
