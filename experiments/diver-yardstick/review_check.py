"""Independent recount by a second reviewer agent, written from the text of plan.md and ../companion-gain/plan.md (rules 1 to 10 and its notes).
Imports nothing from yardstick.py, check.py or companion_gain.py.

    python -I review_check.py INPUTS [draws]        NumPy and SciPy (loadmat only)
"""
import array
import csv
import datetime as dt
import io
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

UTC = dt.timezone.utc
CAL = "falcone-2017-ziphius-socal/Falcone_ZcPaperMetaData/qR-%s-AB.txt"
TOGETHER = {"ca11": ("14", "15", "16"), "ca12": ("19", "20"), "ca13": ("22", "23"), "ca14": ("24", "25"), "ca15": ("36", "37"), "bz13": ("129712", "129714")}
STRANGERS = {"x0": ("24", "26"), "x1": ("25", "28"), "x2": ("34", "36"), "x3": ("35", "37"), "x4": ("nc54", "nc57"), "x5": ("nc56", "nc58"), "x6": ("nc60", "nc63"), "x7": ("nc61", "nc64")}


def stamp(s, form):
    return dt.datetime.strptime(s, form).replace(tzinfo=UTC).timestamp()


# ------------------------------------------------------------ whale = minute grid: state (1 deep dive, 0 not, nan unknown), minutes since the last seen change

class Whale:
    def __init__(self, cover, dives):
        """cover: [start, end) stretches on record, dives: deep dives, all in seconds"""
        self.first = int(cover[0][0] // 60)
        t = np.arange(self.first, int(max(b for _, b in cover) // 60) + 1)
        self.t, self.state, self.since, self.done = t, np.full(len(t), np.nan), np.full(len(t), np.nan), ([], [])
        for lo, hi in cover:
            here = sorted((a, b) for a, b in dives if a >= lo - 60 and b <= hi + 60)
            seen, last = False, lo
            for a, b in here + [(hi, None)]:
                for x, y, s, known in ((last, a, 0, seen), (a, b, 1, True)):
                    if y is None or y <= x:
                        continue
                    k = (t * 60 >= x) & (t * 60 < y)
                    self.state[k] = s
                    if known:
                        self.since[k] = t[k] - x / 60
                        if s == 1 or b is not None:
                            self.done[s].append((y / 60, (y - x) / 60))
                if b is not None:
                    last, seen = b, True
        self.xy = None

    def at(self, name, minute):
        v = getattr(self, name)
        i = np.asarray(minute) - self.first
        ok = (i >= 0) & (i < len(v))
        return np.where(ok, v[np.clip(i, 0, len(v) - 1)], np.nan)

    def moves(self, to):
        """whole minutes at which the state has just become `to`"""
        d = self.state
        return self.t[1:][(d[1:] == to) & (d[:-1] == 1 - to)]


def merge(rows, gap=120):
    out = []
    for a, b in sorted(rows):
        if out and a - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def logs(folder):
    cover, dives = defaultdict(list), defaultdict(list)
    for n in ("FD", "NFD", "Surf"):
        for r in csv.DictReader(open(folder / (CAL % n), encoding="latin1", newline="")):
            a = stamp(r["StartTime"], "%m/%d/%Y %H:%M:%S")
            cover[r["TagID"]].append((a, a + 60 * float(r["DurAvg"])))
            if n == "FD":
                dives[r["TagID"]].append(cover[r["TagID"]][-1])
    for r in csv.DictReader(open(folder / "joyce-bahamas-4989990/BEHAV.csv", newline="")):
        a, b = (stamp(r[k], "%m/%d/%Y %H:%M") for k in ("Start", "End"))
        if r["What"] == "Message":
            cover[r["Ptt"]].append((a, b))
        elif r["What"] == "Dive" and r["DepthMin"] not in ("", "NA"):
            dives[r["Ptt"]].append((a, b, float(r["DepthMin"])))
    for r in csv.DictReader(open(folder / "cioffi-zc-sync/zcsync_behavior.csv", newline="")):
        k, a, b = "nc" + r["DeployID"][-2:], float(r["Start"]), float(r["End"])
        if r["What"] == "Message":
            cover[k].append((a, b))
        elif r["What"] == "Dive" and r["DepthMean"] not in ("", "NA") and float(r["DepthMean"]) >= 800:
            dives[k].append((a, b))
    return cover, dives


def build(folder, sets, cover, dives, deep):
    out = {}
    for g, names in sets.items():
        W = [Whale(merge(cover[n]), [d[:2] for d in dives[n] if len(d) < 3 or d[2] >= deep]) for n in names]
        begin = max(w.t[~np.isnan(w.state)][0] for w in W)
        out[g] = W, (begin, begin + 48 * 60)
    return out


# ------------------------------------------------------------ the count of joint moves

def joint(sets, reach=2, draws=199, rng=None, each_pair=True, km=10.0):
    """per encounter: moves with a companion on record, joint ones, share expected from moved companions.
    each_pair: once for each companion (the plan). Otherwise once for each move, joint if ANY companion on record made it too."""
    out = {}
    for g, (W, win) in sets.items():
        n = h = 0
        null = np.zeros((draws, 2))
        for i, w in enumerate(W):
            for to in (0, 1):
                e = w.moves(to)
                if win:
                    e = e[(e >= win[0]) & (e < win[1])]
                e = e.astype(int)

                def hits(move):
                    ok, hit = np.zeros((len(W), len(e)), bool), np.zeros((len(W), len(e)), bool)
                    for j, b in enumerate(W):
                        if j == i or not len(e):
                            continue
                        m = e - move[j]
                        ok[j] = ~np.isnan(b.at("state", m - reach)) & ~np.isnan(b.at("state", m + reach))
                        if w.xy is not None:
                            d = np.hypot(*(np.interp(e, p.xy[0], p.xy[1 + a], np.nan, np.nan) - np.interp(e, q.xy[0], q.xy[1 + a], np.nan, np.nan) for a, p, q in ((0, w, b), (1, w, b))))
                            ok[j] &= (d <= km) & ~w.far(e) & ~b.far(e)
                        o = b.moves(to)
                        if len(o):
                            p = np.searchsorted(o, m)
                            near = np.minimum(np.abs(o[np.clip(p, 0, len(o) - 1)] - m), np.abs(o[np.clip(p - 1, 0, len(o) - 1)] - m))
                            hit[j] = ok[j] & (near <= reach)
                    return (ok.sum(), hit.sum()) if each_pair else (ok.any(0).sum(), hit.any(0).sum())
                a, b_ = hits([0] * len(W))
                n, h = n + a, h + b_
                for d in range(draws):
                    null[d] += hits(rng[d][g])
        out[g] = n, h, null
    return out


def moved(sets, draws, rng):
    return [{g: rng.integers(30, 121, len(W)) * rng.choice([-1, 1], len(W)) for g, (W, _) in sets.items()} for _ in range(draws)]


def report(name, J, rng, boot=10000):
    g = [k for k in J if J[k][0]]
    n, h = (np.array([J[k][i] for k in g], float) for i in (0, 1))
    N = np.array([J[k][2] for k in g])                                              # encounter, draw, (n, hits)
    q = N[:, :, 1].sum(1) / np.maximum(N[:, :, 0].sum(1), 1)
    pool = N[:, :, 1].sum(0) / N[:, :, 0].sum(0)
    val = lambda n, h, q: 100 * (1 - (1 - h.sum(-1) / n.sum(-1)) / (1 - (q * n).sum(-1) / n.sum(-1)))
    c = rng.integers(0, len(g), (boot, len(g)))
    r = val(n[c], h[c], q[c])
    print(f"{name}: {int(h.sum())} of {int(n.sum())} moves joint, {100 * h.sum() / n.sum():.1f}%, moved {100 * pool.mean():.1f}%, beyond chance {val(n, h, q):+.1f}% "
          f"({np.percentile(r, 2.5):+.0f} to {np.percentile(r, 97.5):+.0f}), p {(1 + (pool >= h.sum() / n.sum()).sum()) / (len(pool) + 1):.3f}")
    print("    " + "; ".join(f"{k} {int(b)}/{int(a)} {100 * (1 - (1 - b / a) / (1 - x)):+.0f}%" for k, a, b, x in zip(g, n, h, q)), flush=True)
    return r


# ------------------------------------------------------------ the forecast

def ridge(X, y, pen, off=0.0, b=None):
    b = np.zeros(X.shape[1]) if b is None else b.copy()
    for _ in range(60):
        p = 1 / (1 + np.exp(-np.clip(X @ b + off, -30, 30)))
        d = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen), X.T @ (y - p) - pen * b)
        b += d
        if np.abs(d).max() < 1e-8:
            break
    return b


def forecast(sets, draws, rng, long_rest=150.0, only=None):
    """rules 4 to 10 of T-2544: cases, own forecast trained on every minute of the other dates, one number per kind learned on the other dates"""
    W = [(g, w) for g, (V, _) in sets.items() for w in V]
    means = [np.mean([np.mean([min(x, cap) for _, x in w.done[s]]) for _, w in W if w.done[s]]) for s, cap in ((0, long_rest), (1, 1e9))]
    rows, where = {0: [], 1: []}, {}
    for i, (g, w) in enumerate(W):
        t = w.t[:-10]
        ahead = np.stack([w.state[k:len(w.t) - 10 + k] for k in range(1, 11)], 1)
        s = w.state[:-10]
        change = ahead == (1 - s)[:, None]
        first = np.where(change.any(1), change.argmax(1), 10)
        lost = np.where(np.isnan(ahead).any(1), np.isnan(ahead).argmax(1), 99)
        ok = ~np.isnan(w.since[:-10]) & (lost > np.minimum(first, 9))
        use, last = [np.full(len(t), m) for m in means], [np.full(len(t), m) for m in means]
        for k, cap in ((0, long_rest), (1, 120.0)):
            tot, c = 2 * means[k], 2
            for end, x in sorted(w.done[k]):
                tot, c = tot + min(x, cap), c + 1
                use[k][t >= end], last[k][t >= end] = tot / c, min(x, cap)
        e = w.since[:-10]
        hinge = lambda r, ks: [r] + [np.maximum(r - k, 0) for k in ks]
        F = {1: np.stack(hinge(e / use[1], (.5, .7, .85, 1, 1.2)) + [last[1] / use[1]], 1),
             0: np.stack(hinge(e / use[0], (.5, 1, 1.5, 2.5, 4)) + [last[0] / use[0], last[1] / use[1], last[1]], 1)}
        for k in (0, 1):
            for x in np.flatnonzero(ok & (s == k)):
                where[i, int(t[x])] = k, len(rows[k])
                rows[k].append((F[k][x], float(change[x].any()), g, int(t[x]) // 1440))
    X = {k: np.array([r[0] for r in rows[k]]) for k in rows}
    y = {k: np.array([r[1] for r in rows[k]]) for k in rows}
    D = {k: np.array([f"{r[2]} {r[3]}" for r in rows[k]]) for k in rows}

    def cases(move):
        out = []
        for i, (g, w) in enumerate(W):
            for j, (g2, b) in enumerate(W):
                if j == i or g2 != g:
                    continue
                for s in (0, 1):
                    m = b.moves(1 - s).astype(int) - move[j]
                    win = sets[g][1]
                    for x in m[(m >= win[0]) & (m < win[1])].tolist():
                        r = where.get((i, x))
                        # rule 4: this whale is still in the state the companion has left; as in T-2544 a companion on record at that minute, last move seen
                        if r and r[0] == s and any(~np.isnan(q.at("since", x)) for z, (h, q) in enumerate(W) if h == g and z != i):
                            out.append((s, r[1]))
        return np.array(out, int).reshape(-1, 2)

    real = cases([0] * len(W))
    null = [cases(rng.integers(30, 121, len(W)) * rng.choice([-1, 1], len(W))) for _ in range(draws)]
    memo, start = {}, {0: None, 1: None}

    def own(s, date):
        if (s, date) not in memo:
            tr = D[s] != date
            mu, sd = X[s][tr].mean(0), X[s][tr].std(0) + 1e-9
            Z = np.c_[np.ones(len(y[s])), (X[s] - mu) / sd]
            start[s] = ridge(Z[tr], y[s][tr], np.r_[1e-9, np.full(Z.shape[1] - 1, 3.0)], b=start[s])
            memo[s, date] = np.clip(Z @ start[s], -8, 8)
        return memo[s, date]

    enc = list(sets)

    def score(C):
        S = np.zeros((len(enc), 3))
        for s in (0, 1):
            k = C[C[:, 0] == s, 1]
            for date in np.unique(D[s][k]):
                te = D[s][k] == date
                L = own(s, date)
                z, yy = L[k], y[s][k]
                b = ridge(np.ones(((~te).sum(), 1)), yy[~te], np.array([2.0]), z[~te])[0] if (~te).sum() >= 5 else 0.0
                p0, p1 = 1 / (1 + np.exp(-z[te])), 1 / (1 + np.exp(-z[te] - b))
                S[enc.index(date.split()[0])] += ((p0 - yy[te]) ** 2).sum(), ((p0 - yy[te]) ** 2 - (p1 - yy[te]) ** 2).sum(), te.sum()
        return S
    A = score(real)
    M = np.array([score(c) for c in null])
    gain = lambda S: 100 * S[..., 1].sum(-1) / S[..., 0].sum(-1)
    m = gain(M)
    c = rng.integers(0, len(enc), (10000, len(enc)))
    a, mm = A[c], M.mean(0)[c]
    with np.errstate(invalid="ignore"):
        r = np.nanpercentile(gain(a) - gain(mm), [2.5, 97.5])
    return dict(cases=len(real), gain=gain(A) - np.nanmean(m), p=(1 + (m >= gain(A)).sum()) / (draws + 1), lo=r[0], hi=r[1], each={g: int(x) for g, x in zip(enc, A[:, 2])}, null=m, real=gain(A))


# ------------------------------------------------------------ sperm whales, depth records

CLOCK = {"sw14_106a": (0, 9925, 30598), "sw14_106b": (12898, 0, 32117), "sw14_114a": (0, 3050, 27988), "sw14_114b": (4286, 0, 23339), "sw14_119a": (0, 697, 33363),
         "sw14_119b": (1870.17, 0, 31572), "sw15_078a": (0, 0, 35538), "sw15_078b": (1224.22, 642, 18930), "sw15_078c": (2466.84, 0, 16346), "sw15_090a": (0, 0, 36851),
         "sw15_090b": (1449.72, 0, 32423), "sw15_091a": (0, 0, 31504), "sw15_091b": (2011.47, 5373, 29500), "sw15_100a": (0, 0, 20510), "sw15_100b": (2751, 0, 33917)}   # plan of T-2544, second note


def diver(t, z):
    """t whole seconds (sorted), z depth: deep dives leave 10 m and pass 200 m; a gap over 10 minutes is unknown"""
    cut = np.flatnonzero(np.diff(t) > 600) + 1
    cover, dives = [], []
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(t)]):
        cover.append([t[a], t[b - 1]])
    wet = np.r_[False, z >= 10, False]
    e = np.flatnonzero(wet[1:] != wet[:-1])
    for a, b in zip(e[::2], e[1::2]):
        if z[a:b].max() >= 200:
            dives.append((float(t[a]), float(t[min(b, len(t) - 1)])))
    return cover, dives


def sperm(folder, cover, dives):
    from scipy.io import loadmat
    out = {}
    for g in dict.fromkeys(k[2:8] for k in CLOCK):
        V = []
        for k, (add, on, off) in CLOCK.items():
            if k[2:8] != g:
                continue
            m = loadmat(folder / f"S06-depth/{k}prh10.mat", variable_names=["p", "fs"])
            fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
            s = np.arange(on, min(off, int((len(p) - 1) / fs)))
            t = s + add + (np.where(s > 6432, 11.23, 0) if k == "sw15_091a" else 0)
            V.append(Whale(*diver(np.round(t).astype(int), p[np.round(s * fs).astype(int)])))
        out["dom" + g] = V, None
    raw = defaultdict(lambda: (array.array("d"), array.array("f")))
    day = {}
    with zipfile.ZipFile(folder / "irvine-goc/accessory.csv.zip") as z:
        name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
        R = csv.reader(io.TextIOWrapper(z.open(name), "utf-8"))
        head = next(R)
        w, t, v = (head.index(k) for k in ("individual-local-identifier", "timestamp", "bar:barometric-depth"))
        for r in R:
            if r[v] and r[t].startswith("2007"):
                d = r[t][:10]
                if d not in day:
                    day[d] = stamp(d, "%Y-%m-%d")
                raw[r[w]][0].append(day[d] + int(r[t][11:13]) * 3600 + int(r[t][14:16]) * 60 + float(r[t][17:]))
                raw[r[w]][1].append(-float(r[v]))
    fix = defaultdict(list)
    for r in csv.DictReader(open(folder / "irvine-goc-gps/gps.csv", newline="")):
        if r["manually-marked-outlier"].lower() != "true" and r["location-lat"] and float(r["gps:satellite-count"] or 0) >= 5:
            fix[r["individual-local-identifier"]].append((stamp(r["timestamp"][:19], "%Y-%m-%d %H:%M:%S") / 60, float(r["location-long"]) * 111.195 * np.cos(np.radians(27.5)), float(r["location-lat"]) * 111.195))
    gulf = {"March": [], "April": []}
    for k in sorted(raw):
        t, z = np.frombuffer(raw[k][0]), np.frombuffer(raw[k][1], np.float32).astype(float)
        i = np.argsort(t, kind="stable")
        t, z = np.round(t[i]).astype(int), z[i]
        u, n = np.unique(z[z < 6], return_counts=True)
        q = Whale(*diver(t, z - u[n.argmax()]))
        f = np.array(sorted(fix[k])).T
        q.xy = f
        q.far = lambda e, f=f: (lambda j: f[0][j] - f[0][j - 1] > 240)(np.clip(np.searchsorted(f[0], e), 1, len(f[0]) - 1))
        gulf["March" if t[0] < 1175385600 else "April"].append(q)
    out.update({f"gulf {k}": (v, None) for k, v in gulf.items()})
    for g, names in {"bah12": ("111665", "111666"), "bah13": ("111671", "111673")}.items():
        out[g] = [Whale(merge(cover[n]), [d[:2] for d in dives[n] if d[2] >= 200]) for n in names], None
    return out


def main(folder, draws="19980"):
    folder, draws, rng = Path(folder), int(draws), np.random.default_rng(424242)
    cover, dives = logs(folder)
    Z, X = build(folder, TOGETHER, cover, dives, 800), build(folder, STRANGERS, cover, dives, 800)
    print("1. The planned forecast score, goose-beaked whales tagged together")
    f = forecast(Z, draws, rng)
    print(f"  {f['cases']} cases {f['each']}, gain {f['gain']:+.1f} ({f['lo']:+.1f} to {f['hi']:+.1f}), {draws} moved copies, p {f['p']:.4f} (error of p {np.sqrt(f['p'] * (1 - f['p']) / draws):.4f})")
    k = f["null"][:draws // 999 * 999].reshape(-1, 999)
    p = (1 + (k >= f["real"]).sum(1)) / 1000
    print(f"  the plan's p of 999 copies, {len(p)} separate times: {p.min():.3f} to {p.max():.3f}, at or below .025 in {(p <= .025).mean():.0%}", flush=True)
    f = forecast(X, 999, rng)
    print(f"  strangers: {f['cases']} cases, gain {f['gain']:+.1f} ({f['lo']:+.1f} to {f['hi']:+.1f}), p {f['p']:.3f}")
    print("2. Joint moves within 2 minutes")
    z = report("goose-beaked, once for each companion (the plan)", joint(Z, rng=moved(Z, 199, rng)), rng)
    report("strangers", joint(X, rng=moved(X, 199, rng)), rng)
    S = sperm(folder, cover, dives)
    s = report("sperm whales, once for each companion (the plan)", joint(S, rng=moved(S, 199, rng)), rng)
    d = z - rng.permutation(s)
    print(f"  difference, whole encounters drawn again: {np.percentile(d, 2.5):+.0f} to {np.percentile(d, 97.5):+.0f} points")
    print("3. The same, but a move counts once and is joint if ANY companion on record made it too")
    report("goose-beaked", joint(Z, each_pair=False, rng=moved(Z, 199, rng)), rng)
    report("sperm whales", joint(S, each_pair=False, rng=moved(S, 199, rng)), rng)
    print("4. Sperm whales without 106, 114 and 100, whose clocks no sound has checked (T-2544, second note)")
    T = {g: v for g, v in S.items() if g not in ("dom14_106", "dom14_114", "dom15_100")}
    report("sperm whales, 8 encounters", joint(T, rng=moved(T, 199, rng)), rng)
    print("5. Every encounter alike (mean of the shares beyond chance)")
    for n, Q in (("goose-beaked", Z), ("sperm whales", S), ("sperm whales, 8 encounters", T)):
        J = joint(Q, rng=moved(Q, 199, rng))
        v = [100 * (1 - (1 - h / n_) / (1 - N[:, 1].sum() / N[:, 0].sum())) for n_, h, N in J.values() if n_]
        print(f"  {n}: {np.mean(v):+.1f}%, median {np.median(v):+.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:])
