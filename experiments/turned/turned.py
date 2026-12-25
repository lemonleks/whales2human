"""Is one whale ever read as two, because it turned? See plan.md.

    python3 turned.py read FOLDER NAME [...] > parts.csv      FOLDER from pull.py. The spacing in parts of every track
    python3 turned.py limit                                   how many misread pairs would make the link between whales of #2310
    python3 turned.py score NAME [...]                        NAME: a season of who.py, or "test" for all but 2022"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "who"), str(HERE.parent / "adeon")]
import who as W

LEAST, ALONE = 50, 25.0                                      # clicks in a part; degrees free of any other whale
SHORT, FEW = "under_0.3", 0.05                               # one whale on the bearing: fewer than 5% of the gaps between clicks below 0.3 s, see gaps.py
QUARTER, HALF = 0.099, 0.196                                 # r that makes a quarter and half of the link, from limit()
SPLITS = "time", "loudness", "mixed"
SEASONS = "2022", "2023", "2024"


def peaks(c, q):
    """who.py, table(): place (ms) and height of the peaks of a mean cepstrum"""
    from scipy.ndimage import median_filter
    from scipy.signal import find_peaks

    m = c - median_filter(c, int(1.2 / (q[1] - q[0])) | 1)
    flat = (q > 7) & (q < 11)
    s = 1.48 * np.median(abs(m[flat] - np.median(m[flat])))
    i, a = find_peaks(m / s, prominence=3)
    ok = (q[i] > 4) & (q[i] < 9.3)
    return sorted(zip(a["prominences"][ok], q[i][ok]), reverse=True)


def parts(t, s):
    """Two parts of a third of the clicks each: first and last, quietest and loudest, and two thirds dealt in turn"""
    n = len(t) // 3
    a, b = np.argsort(t, kind="stable"), np.argsort(s, kind="stable")
    return {"time": (a[:n], a[-n:]), "loudness": (b[:n], b[-n:]), "mixed": (a[0::3][:n], a[1::3][:n])}


def read(folder, names):
    import length
    q = length.LAG[length.KEEP] * 1e3
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("season recording whale clicks split part from to loudness peaks".split())
    for name in names:
        for path in sorted((Path(folder) / name).glob("*.npz")):
            with np.load(path) as z:
                for k in sorted((x[1:] for x in z.files if x[0] == "t"), key=int):
                    t, s, c = z["t" + k], z["s" + k], z["c" + k].astype("f4")
                    if len(t) // 3 < LEAST:
                        continue
                    for split, two in parts(t, s).items():
                        for n, i in enumerate(two):
                            w.writerow((name, path.stem, k, len(t), split, n, f"{t[i].min():.0f}", f"{t[i].max():.0f}", f"{np.median(s[i]):.1f}",
                                        " ".join(f"{x:.3f}/{p:.1f}" for p, x in peaks(c[i].mean(0), q))))


def best(p):
    """who.py, load(): the spacing if it is clear, else nan"""
    k = p[(p[:, 0] > W.LOW) & (p[:, 0] < W.HIGH)]
    return k[0] if len(k) and k[0, 1] >= W.STRONG and (len(k) < 2 or k[0, 1] >= W.LEAD * k[1, 1]) else np.full(2, np.nan)


def kind(p, q):
    """who.py, relate(): 1 one whale, -1 two whales, 0 neither, None if one of the two spacings is not clear"""
    a, b = best(p), best(q)
    if np.isnan(a[0] + b[0]):
        return None
    gap = abs(a[0] - b[0])
    if gap < W.SAME:
        return 1
    return -1 if gap > W.OTHER and not W.shows(p, a[1], b[0]) and not W.shows(q, b[1], a[0]) else 0


def turn(a, b):
    return abs((a - b + 180) % 360 - 180)


def alone(d):
    """whales with no other within ALONE degrees in the same recording"""
    out = np.ones(len(d["t"]), bool)
    for r in np.unique(d["rec"]):
        i = np.flatnonzero(d["rec"] == r)
        out[i] = (turn(d["bearing"][i][:, None], d["bearing"][i]) + 999 * np.eye(len(i)) > ALONE).all(1)
    return out


def table(names):
    """The seasons, {(season, recording, whale): alone, bearing, hour, clear as a whole}, {the same: one whale on the bearing}, and the readings of the parts of every track"""
    D = {n: W.load(n) for n in names}
    free = {}
    for n, d in D.items():
        rows = [r for r in csv.DictReader(open(HERE.parent / "aeon" / W.PACE[n][0])) if r["station_day"][:-8] == W.PACE[n][1]]
        for k, (r, ok) in enumerate(zip(rows, alone(d))):
            free[n, r["recording"], str(int(float(r["whale"])))] = (ok, d["bearing"][k], d["t"][k], bool(np.isfinite(d["best"][k, 0])))
    few = {(r["season"], r["recording"], r["whale"]): float(r[SHORT]) < FEW for r in csv.DictReader(open(HERE / "gaps.csv"))}
    P = {}
    for r in csv.DictReader(gzip.open(HERE / "parts.csv.gz", "rt")):
        if r["season"] in names:
            p = np.array([[float(v) for v in x.split("/")] for x in r["peaks"].split()]).reshape(-1, 2)
            P.setdefault((r["season"], r["recording"], r["whale"]), {}).setdefault(r["split"], []).append((p, float(r["loudness"]), float(r["from"]), float(r["to"])))
    return D, free, few, P


def ratio(k, day, reps=4000):
    """two whales for each one whale, days drawn"""
    g = np.unique(day, return_inverse=True)[1]
    one, two = np.bincount(g, k == 1), np.bincount(g, k == -1)
    i = np.random.default_rng(0).integers(len(one), size=(reps, len(one)))
    b = two[i].sum(1) / np.maximum(one[i].sum(1), 1)
    return two.sum() / one.sum(), *np.percentile(b, [2.5, 97.5])


def curve(reps=200):
    """Slope on another whale's earlier pace when f of the pairs read as two whales are one whale, and the others are strangers of other days"""
    D = [W.load(n) for n in SEASONS]
    R = [W.relate(d) for d in D]
    near = [(~r[3]) & (r[2] > W.EARLIER[0]) & (r[2] < W.EARLIER[1]) for r in R]
    same = np.concatenate([(d["z"][r[1]] - d["z"][r[0]])[m & (r[4] == 1) & (turn(d["bearing"][r[0]], d["bearing"][r[1]]) < 12)] for d, r, m in zip(D, R, near)])
    n, one, two = (sum(int(x.sum()) for x in y) for y in (near, [m & (r[4] == 1) for m, r in zip(near, R)], [m & (r[4] == -1) for m, r in zip(near, R)]))
    chance = np.mean(np.concatenate([r[4][r[2] > 24] == 1 for r in R]))
    true = (one / n - chance) / (1 - chance) * n
    y, x, who, far = [], [], [], []
    for d, r, m in zip(D, R, near):
        i, j, dt, _, kd = r
        for a in np.flatnonzero(m & (kd == -1)):
            pool = d["z"][j[(i == i[a]) & (dt > 24) & (kd == -1)]]
            y.append(d["z"][i[a]]), who.append((id(d), i[a])), x.append(d["z"][j[a]]), far.append(pool if len(pool) else d["z"])
    y, x, g = np.array(y), np.array(x), np.unique([f"{a} {b}" for a, b in who], return_inverse=True)[1]
    size = np.bincount(g)

    def slope(e):
        m = np.bincount(g, e) / size
        v = np.bincount(g, y) / size
        return (m * v).sum() / (m * m).sum()

    out = []
    for f in range(0, 401, 25):
        v = []
        for k in range(reps):
            r = np.random.default_rng((f, k))
            e = np.array([p[r.integers(len(p))] for p in far])
            i = r.choice(len(e), f, replace=False)
            e[i] = y[i] + r.choice(same, f)
            v.append(slope(e))
        out.append((f, np.mean(v), np.std(v)))
    return n, one, two, chance, true, slope(x), np.array(out)


def limit():
    n, one, two, chance, true, real, c = curve()
    print(f"{n} pairs of whales 12 to 90 minutes apart, {one} read as one whale, {two} as two whales. Whales 1 to 3 days apart are read as one in {chance:.1%}")
    print(f"so about {true:.0f} of the pairs are one whale and read as one. Slope of the pairs read as two whales: {real:+.3f}")
    base = c[0, 1]
    for f, v, s in c:
        print(f"  {f:3.0f} of the {two} are one whale read as two, {f / true:5.1%} for each one read rightly: slope {v - base:+.3f}")
    for x in (0.075, 0.15):
        f = np.interp(x, c[:, 1] - base, c[:, 0])
        print(f"slope {x}: {f:.0f} pairs, r = {f / true:.1%}")


def splits(keys, P, free):
    out = {}
    for split in SPLITS:
        rows = [(k, *P[k][split]) for k in keys]
        kd = [kind(a[0], b[0]) for _, a, b in rows]
        ok = np.array([x is not None for x in kd])
        v = np.array([x for x in kd if x is not None])
        day = np.array([k[0] + k[1].split(".")[1][:8] for k, *_ in rows])[ok]
        loud, away = np.array([b[1] - a[1] for _, a, b in rows])[ok], np.array([(b[2] + b[3] - a[2] - a[3]) / 120 for _, a, b in rows])[ok]
        r = out[split] = ratio(v, day)
        print(f"  {split:9s} {ok.sum()} clear in both parts: one whale {(v == 1).sum()}, neither {(v == 0).sum()}, two whales {(v == -1).sum()}; r = {r[0]:.1%} ({r[1]:.1%} to {r[2]:.1%})"
              f" | loudness differs by {np.median(abs(loud)):.1f} dB, a tenth by {np.percentile(abs(loud), 90):.1f} or more; {np.median(abs(away)):.1f} minutes apart")
        whole, place = np.array([free[k][3] for k, *_ in rows])[ok], np.array([k[0] in SEASONS for k, *_ in rows])[ok]
        for lab, m in (("6 dB or more", abs(loud) >= 6), ("10 dB or more", abs(loud) >= 10), ("4 minutes or more apart", away >= 4), ("not clear as a whole", ~whole),
                       ("entrance", place), ("inside the Gulf", ~place)):
            if m.any() and not m.all():
                print(f"              {lab:24s} one {(v[m] == 1).sum()}, neither {(v[m] == 0).sum()}, two {(v[m] == -1).sum()}")
    return out


def score(names):
    if names == ["test"]:
        names = [n for n in W.PACE if n != "2022"]
    D, free, few, P = table(names)
    keys = [k for k in P if free[k][0]]
    single = [k for k in keys if few[k]]
    print(", ".join(names))
    print(f"{len(P)} tracks with {3 * LEAST} clicks or more, {len(keys)} with no other whale within {ALONE:.0f} degrees, {len(single)} of them with one whale on the bearing by the gaps between clicks")
    print("PLANNED, one whale on the bearing")
    r = splits(single, P, free)
    t, s = r["time"], r["loudness"]
    print("  ->", "EXCLUDED" if max(t[2], s[2]) < QUARTER else "IT MATTERS" if max(t[1], s[1]) > HALF else "UNDECIDED", f"(a quarter of the link needs r = {QUARTER:.1%}, half of it {HALF:.1%})")
    print("without looking at the gaps, no vote")
    splits(keys, P, free)
    print("other whales: the first third of one and the last third of another in the same recording, more than 25 degrees apart")
    v, by = [], {}
    for k in P:
        by.setdefault(k[:2], []).append(k)
    for ks in by.values():
        v += [kind(P[a]["time"][0][0], P[b]["time"][1][0]) for a in ks for b in ks if a != b and turn(free[a][1], free[b][1]) > ALONE]
    v = np.array([x for x in v if x is not None])
    print(f"   {len(v)} pairs: one whale {(v == 1).sum()}, neither {(v == 0).sum()}, two whales {(v == -1).sum()}")
    print("the next recording, 20 minutes later, both whales alone on their bearing")
    out = {}
    for n, d in D.items():
        i, j, dt, one, kd = W.relate(d)
        a = alone(d)
        m = a[i] & a[j] & ~one & (dt > .2) & (dt < .45)
        b = turn(d["bearing"][i], d["bearing"][j])
        for lab, u, w in (("under 3 degrees", 0, 3), ("under 6 degrees", 0, 6), ("6 to 12", 6, 12), ("12 to 25", 12, 25), ("more than 25", 25, 181)):
            out.setdefault(lab, []).extend(kd[m & (b >= u) & (b < w)])
    for lab, x in out.items():
        x = np.array(x)
        print(f"   {lab:16s} {len(x)} pairs: one whale {(x == 1).sum()}, neither {(x == 0).sum()}, two whales {(x == -1).sum()}")


if __name__ == "__main__":
    c = sys.argv[1]
    limit() if c == "limit" else read(sys.argv[2], sys.argv[3:]) if c == "read" else score(sys.argv[2:])
