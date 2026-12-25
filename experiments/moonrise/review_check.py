"""Reviewer's own count, written from the text of plan.md at bde259075. Shares no code with moonrise.py, sky.py or check.py.

python3 -I review_check.py ATLANTIC_DIR GULF_SPERM_ZIP GULF_DOLPHIN_ZIP

Sun and moon: low-precision formulas of the Astronomical Almanac (pages C24 and D46). NumPy only.
Part 1 repeats the planned numbers. Part 2 holds checks chosen by the reviewer after reading the result.
"""
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

RECORDERS = {
    "atlantic": dict(HZ=(41.06, -66.35), OC=(40.23, -67.98), NC=(39.83, -69.98), BC=(39.19, -72.23), WC=(38.37, -73.37), NFC=(37.16, -74.47),
                     HAT=(35.30, -74.88), GS=(33.67, -76.00), BP=(32.11, -77.09), BS=(30.58, -77.39), JAX=(30.28, -80.22)),
    "gulf": dict(MC=(28.85, -88.47), GC=(27.56, -91.17), DT=(25.53, -84.64))}
S = lambda x: np.sin(np.radians(x))
C = lambda x: np.cos(np.radians(x))


def heavens(day, lat, lon):
    """day: days since 1 January 2000 12:00 universal. Height of the sun, of the moon's upper edge (parallax, refraction), lit share"""
    T = day / 36525
    side = 280.46062 + 360.98564737 * day + lon

    def height(l, b):
        x, y, z = C(b) * C(l), .9175 * C(b) * S(l) - .3978 * S(b), .3978 * C(b) * S(l) + .9175 * S(b)
        # hour angle through the vector itself
        return np.degrees(np.arcsin(np.clip(S(lat) * z + C(lat) * (x * C(side) + y * S(side)), -1, 1)))
    g = 357.528 + .9856003 * day
    sun = 280.460 + .9856474 * day + 1.915 * S(g) + .020 * S(2 * g)
    l = (218.32 + 481267.881 * T + 6.29 * S(135.0 + 477198.87 * T) - 1.27 * S(259.3 - 413335.36 * T) + .66 * S(235.7 + 890534.22 * T)
         + .21 * S(269.9 + 954397.74 * T) - .19 * S(357.5 + 35999.05 * T) - .11 * S(186.5 + 966404.03 * T))
    b = (5.13 * S(93.3 + 483202.02 * T) + .28 * S(228.2 + 960400.89 * T) - .28 * S(318.3 + 6003.15 * T) - .17 * S(217.6 - 407332.21 * T))
    p = .9508 + .0518 * C(135.0 + 477198.87 * T) + .0095 * C(259.3 - 413335.36 * T) + .0078 * C(235.7 + 890534.22 * T) + .0028 * C(269.9 + 954397.74 * T)
    m = height(l, b)
    return height(sun, 0), m - p * C(m) + .2725 * p + 34 / 60, (1 - C(b) * C(l - sun)) / 2


def read_tables(folder, sperm, dolphin):
    """sea, recorder -> sperm, common dolphin or Stenella, all dolphins. NaN: no record"""
    out, names = {}, list(RECORDERS["atlantic"])
    t = [np.genfromtxt(Path(folder) / f"{k}_5minBin.csv", delimiter=",", skip_header=1, dtype=np.float32)[:, 1:]
         for k in ("SpermWhale", "ShortBeakedCommonDolphin", "RissoGg1", "RissoGg2", "ShortFinnedPilotWhale")]
    for j, s in enumerate(names):
        out["atlantic", s] = np.array([t[0][:, j], t[1][:, j], sum(x[:, j] for x in t[1:])])
    zero, n = np.datetime64("2010-05-01"), 2680 * 288
    slot = lambda stamps: np.rint((np.array([q[:19] for q in stamps], "M8[s]") - zero).astype(float) / 300).astype(int)
    a, b = zipfile.ZipFile(sperm), zipfile.ZipFile(dolphin)
    for s in RECORDERS["gulf"]:
        w = np.full(n, np.nan)
        for f in a.namelist():
            if f.startswith(s + "_Sperm") and f.endswith("xml"):
                x = a.read(f).decode().split("<OnEffort>")[1]
                t0, k, sec = (re.findall(p, x) for p in (r"<Start>(.*?)</Start>", r"<Count>(.*?)</Count>", r"<Bin_Effort_sec>(.*?)</"))
                assert len(t0) == len(k) == len(sec)
                ok = np.array(sec, float) >= 240
                w[slot(t0)[ok]] = np.array(k, float)[ok]
        kinds = []
        for kind in ("Ssp", "Gg", "Gmsp"):
            fs = [f for f in b.namelist() if f.startswith(f"XML2/{kind}_{s}_")]
            if fs:
                v = np.full(n, np.nan)
                for f in fs:
                    head, x = b.read(f).decode().split("<OnEffort>")
                    i, j = slot(re.findall(r"<Start>(.*?)</Start>", head)[:1] + re.findall(r"<End>(.*?)</End>", head)[:1])
                    v[i + 1:j] = np.nan_to_num(v[i + 1:j])
                    t0, k = slot(re.findall(r"<Start>(.*?)</Start>", x)), np.array(re.findall(r"<Count>(.*?)</Count>", x), float)
                    np.add.at(v, t0, k)                                     # NaN stays NaN outside the effort
                kinds.append(v)
        out["gulf", s] = np.array([w, kinds[0], sum(kinds)])
    return out


class Sky:
    def __init__(self, sea, s, n, off=0):
        """off: the moon as it stood so many days earlier, a false moon. Windows near a true rise or set are then closed"""
        first = {"atlantic": "2016-05-01", "gulf": "2010-05-01"}[sea]
        self.day = (np.datetime64(first + "T00") - np.datetime64("2000-01-01T12")) / np.timedelta64(24, "h") + np.arange(n + 1) / 288
        self.sun, self.moon, self.lit = heavens(self.day, *RECORDERS[sea][s])
        self.true = np.zeros(n + 1, int)
        if off:
            u = self.moon >= 0
            self.true = np.r_[0, np.cumsum(u[1:] != u[:-1])]
            _, self.moon, self.lit = heavens(self.day - off, *RECORDERS[sea][s])
        u = self.moon >= 0
        i = np.flatnonzero(u[1:] != u[:-1])
        x = np.rint(i + self.moon[i] / (self.moon[i] - self.moon[i + 1])).astype(int)
        self.rise, self.set = x[~u[i]], x[u[i]]
        cross = np.zeros(n + 1, int)
        cross[i] = 1
        self.moves = np.r_[0, np.cumsum(cross)]


GROUP = lambda b: np.digitize(b, [3, 6, 9, 12])                             # 0-2, 3-5, 6-8, 9-11, 12


def cases(sky, seen, rec, kind, light="dark", free=None, bright=True, reach=45, first=0, last=24, moon=None, value=None, dip=0.):
    """rows: day, recorded share after, expected share, lit. moon: 'up' or 'down' takes only such comparison nights.
    value: other outcome per piece (default: seen or not)"""
    n = len(seen)
    sunny = sky.sun[:n] < -15 if light == "dark" else sky.sun[:n] > 0
    free = np.ones(n, bool) if free is None else free
    hit, rec = seen & free & rec, rec & sunny
    if dip and kind == "rise":                                              # planted: this share of the pieces with clicks lost in the half hour after moonrise
        soon = np.zeros(n, bool)
        for k in range(6):
            q = sky.rise + k
            soon[q[q < n]] = True
        hit = hit & ~(soon & (np.random.default_rng(int(sky.lit.sum())).random(n) < dip))
    sums = lambda x: np.r_[0., np.cumsum(x)]
    H, R, F, V = sums(hit), sums(rec), sums(free), sums(hit if value is None else np.where(hit, value, 0))
    good = lambda t: (t >= 24) & (t + 36 <= n) if sky.true.any() else (t >= 12) & (t + 24 <= n)
    near = lambda t: sky.true[np.minimum(t + 36, n)] != sky.true[np.maximum(t - 24, 0)]
    rows = []
    for t in getattr(sky, kind):
        if not good(t) or R[t + 24] - R[t - 12] < 36 or (sky.lit[t] >= .3) != bright or near(t):
            continue
        b = H[t] - H[t - 12]
        if b < 3 or F[t + last] - F[t + first] < (last - first) / 2:
            continue
        side = []
        for d in (-np.arange(1, reach + 1), np.arange(1, reach + 1)):
            c = t + 288 * d
            c = c[(c >= 24) & (c + 24 <= n)]
            c = c[(R[c + 24] - R[c - 12] == 36) & (sky.moves[c + 24] == sky.moves[c - 24]) & (GROUP(H[c] - H[c - 12]) == GROUP(b))]
            c = c[(F[c + last] - F[c + first] >= (last - first) / 2) & ~near(c)]
            if moon:
                c = c[(sky.moon[c] >= 0) == (moon == "up")]
            if len(c):
                side.append(((V[c + last] - V[c + first]) / (F[c + last] - F[c + first])).mean())
        rows.append((sky.day[t], (V[t + last] - V[t + first]) / (F[t + last] - F[t + first]), np.mean(side) if side else np.nan, sky.lit[t]))
    return np.array(rows).reshape(-1, 4)


def level(sky, seen, rec):
    """hours with a bright (half lit), high (15 degrees) moon: pieces with the animal, and pieces expected from moonless pieces at the same hour within 15 nights"""
    n = len(seen)
    dark = rec & (sky.sun[:n] < -15)
    up, down = dark & (sky.moon[:n] > 15) & (sky.lit[:n] >= .5), dark & (sky.moon[:n] < 0)
    h = lambda q: q.reshape(-1, 24, 12).sum(2).astype(float)                # day x hour
    U, u, D, d = h(up & seen), h(up), h(down & seen), h(down)
    D, d = D * (d >= 6), d * (d >= 6)
    pad = lambda q: np.vstack([np.zeros((1, 24)), np.cumsum(q, 0)])
    lo, hi = np.maximum(np.arange(len(U)) - 15, 0), np.minimum(np.arange(len(U)) + 16, len(U))
    A, a = (pad(q)[hi] - pad(q)[lo] - q for q in (D, d))
    k = (u >= 6) & (a > 0)
    return np.array([U[k].sum(), (A[k] / a[k] * u[k]).sum()])


ratio = lambda x: x[:, 1].sum() / x[:, 2].sum() - 1
used = lambda x: x[~np.isnan(x[:, 2])]


def main(folder, sperm, dolphin):
    T = read_tables(folder, sperm, dolphin)
    K = {k: Sky(*k, T[k].shape[1]) for k in T}
    seas = {"atlantic": ["atlantic"], "gulf": ["gulf"], "both": ["atlantic", "gulf"]}

    def collect(animal, kind, sites=None, clean=False, **kw):
        out = {}
        for k, x in T.items():
            if sites and k not in sites:
                continue
            row = 1 if animal == "dolphin" else 0
            rec = ~np.isnan(x[0]) & ~np.isnan(x[row]) & (~np.isnan(x[2]) if clean else True)
            v = kw.pop("value", None)
            c = cases(K[k], np.nan_to_num(x[row]) > 0, rec, kind, free=np.nan_to_num(x[2]) == 0 if clean else None, value=v and v(np.nan_to_num(x[row])), **kw)
            if v:
                kw["value"] = v
            out.setdefault(k[0], []).append(c)
        return {s: np.concatenate(v) for s, v in out.items()}

    def tell(name, which=("atlantic", "gulf", "both"), **kw):
        kw = dict(dict(animal="sperm"), **kw)
        r, s = (collect(kind=q, **kw) for q in ("rise", "set"))
        for w in which:
            a, b = (np.concatenate([x[q] for q in seas[w]]) for x in (r, s))
            ua, ub = used(a), used(b)
            print(f"{name:34s} {w:8s} rises: there before {len(a):4d}, compared {len(ua):4d}, {100 * ratio(ua):+6.1f}% | sets {len(b):4d}, {len(ub):4d}, {100 * ratio(ub):+6.1f}% | "
                  f"turn {50 * (ratio(ua) - ratio(ub)):+6.1f}%", flush=True)
        return r, s
    print("1. The planned numbers, bright moon (thin moon where named)")
    R, _ = tell("sperm whales")
    for w in seas:
        x = used(np.concatenate([R[q] for q in seas[w]]))
        print(f"      {w}: share after {x[:, 1].mean():.3f}, expected {x[:, 2].mean():.3f}, dates {len(set(np.floor(x[:, 0] - .5)))}")
    tell("sperm whales, thin moon", bright=False)
    tell("sperm whales, by day (bright)", light="light")
    tell("sperm whales, by day (thin)", light="light", bright=False)
    tell("sperm whales, dolphin-free", clean=True)
    tell("common dolphins", ("atlantic",), animal="dolphin")
    print("\n2. Reviewer's checks, chosen after the result")
    tell("against moonlit nights only", moon="up")
    tell("against moonless nights only", moon="down")
    tell("dolphins, moonlit nights only", ("atlantic",), animal="dolphin", moon="up")
    tell("dolphins, moonless nights only", ("atlantic",), animal="dolphin", moon="down")
    tell("mean of log10(1 + clicks)", value=lambda x: np.log10(1 + x))
    # what the log measure would say if every piece after held half the clicks
    for w in ("atlantic", "gulf"):
        q = np.concatenate([x[0][(x[0] > 0) & np.isfinite(x[0])] for k, x in T.items() if k[0] == w])
        print(f"      {w}: if every piece with clicks held half as many, the log measure would move by {100 * (np.log10(1 + q / 2).mean() / np.log10(1 + q).mean() - 1):+.0f}%")
    halves = [(0, 6), (6, 12), (12, 18), (18, 24)]
    offs = [z * r for r in (*range(4, 12), *range(18, 26)) for z in (1, -1)]
    jobs = {("sperm", w, f"pieces {a + 1} to {b}"): dict(animal="sperm", first=a, last=b) for w in ("both", "atlantic") for a, b in [(0, 24)] + halves}
    jobs |= {("sperm", w, "planted dip"): dict(animal="sperm", dip=.35) for w in ("both", "atlantic")}
    jobs["dolphin", "atlantic", "pieces 1 to 24"] = dict(animal="dolphin")

    def numbers():
        out, memo = {}, {}
        for name, kw in jobs.items():
            m = str(kw)
            if m not in memo:
                memo[m] = [collect(kind=q, **kw) for q in ("rise", "set")]
            a, b = (ratio(used(np.concatenate([x[q] for q in seas[name[1]]]))) for x in memo[m])
            out[name] = np.array([a, (a - b) / 2])
        v = sum(level(K[k], np.nan_to_num(x[1]) > 0, ~np.isnan(x[1]) & ~np.isnan(x[0])) for k, x in T.items() if k[0] == "atlantic")
        out["level"] = v[0] / v[1] - 1
        return out
    real, false = numbers(), []
    for off in offs:
        for k in T:
            K[k] = Sky(*k, T[k].shape[1], off)
        false.append(numbers())
    rms = lambda f: np.sqrt(np.mean([f(x) ** 2 for x in false]))
    print("   change by half hours; error = scatter with the 32 false moons of the plan, made anew")
    for name in jobs:
        if name[2] != "planted dip":
            e = [rms(lambda x: x[name][i]) for i in (0, 1)]
            print(f"      {' '.join(name):34s} moonrise {100 * real[name][0]:+6.1f}% ({100 * (real[name][0] - 1.96 * e[0]):+.0f} to {100 * (real[name][0] + 1.96 * e[0]):+.0f}) | "
                  f"turn {100 * real[name][1]:+6.1f}% ({100 * (real[name][1] - 1.96 * e[1]):+.0f} to {100 * (real[name][1] + 1.96 * e[1]):+.0f})")
    e = {w: [rms(lambda x: x["sperm", w, "pieces 1 to 24"][i]) for i in (0, 1)] for w in ("both", "atlantic")}
    said, seen = [], []
    for x in false:
        b, a = x["sperm", "both", "planted dip"], x["sperm", "atlantic", "planted dip"]
        seen.append(b[0] - x["sperm", "both", "pieces 1 to 24"][0])
        said.append(abs(a[1]) < 1.96 * e["atlantic"][1] and abs(b[0]) + 1.96 * e["both"][0] < .2 and abs(b[1]) + 1.96 * e["both"][1] < .15)
    print(f"   planted: 35% of the pieces with clicks lost in the first half hour after a false moonrise. The two-hour number moves by {100 * np.mean(seen):+.1f}%, and the frozen rule says no in {sum(said)} of {len(said)} sets")
    c = .82                                                                  # trials.txt: 20% fewer dolphins planted gives a turn of -16.4%
    gap = lambda x: x["dolphin", "atlantic", "pieces 1 to 24"][1] - c * x["level"]
    print(f"   dolphins: bright moon up against no moon {100 * real['level']:+.1f}% (error {100 * rms(lambda x: x['level']):.1f}). As a quick drop it would give a turn of {82 * real['level']:+.1f}%. "
          f"Seen minus that: {100 * gap(real):+.1f}% (error {100 * rms(gap):.1f}, range {100 * (gap(real) - 1.96 * rms(gap)):+.0f} to {100 * (gap(real) + 1.96 * rms(gap)):+.0f})")
    print("   clock of the Atlantic table: hour with the middle of the common dolphins' pieces (circular mean) and hour of local midnight by the sun, universal time")
    for k, x in T.items():
        if k[0] == "atlantic":
            on = np.flatnonzero(np.nan_to_num(x[1]) > 0)
            h = np.angle(np.exp(2j * np.pi * on / 288).mean()) * 12 / np.pi % 24
            print(f"      {k[1]:4s} {h:5.1f} {-RECORDERS['atlantic'][k[1]][1] / 15:5.1f}   pieces {len(on)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
