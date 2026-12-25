"""How much does a companion's move tell in goose-beaked whales tagged together, measured exactly as in T-2544 for sperm whales?

    python -I yardstick.py INPUTS --counts         encounters, hours and cases; no outcome
    python -I yardstick.py INPUTS --simulate N     the whole rule on N made-up seas of each kind
    python -I yardstick.py INPUTS --rehearse       every line of the score, on made-up goose-beaked, Blainville's and pilot whales
    python -I yardstick.py INPUTS --score          the planned score and every planned row

Rules: plan.md. The measure is imported from ../companion-gain/companion_gain.py and not changed. NumPy and SciPy only.
"""
import collections
import copy
import csv
import datetime as dt
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "companion-gain"))
import after_review as a  # noqa: E402
import companion_gain as c  # noqa: E402

HOURS, SEED = 48, 20261225
ENOUGH, SMALL = 10.0, 5.0                 # per cent of the squared error
UTC = dt.timezone.utc
FALCONE = {"14": "ca11", "15": "ca11", "16": "ca11", "19": "ca12", "20": "ca12", "22": "ca13", "23": "ca13", "24": "ca14", "25": "ca14", "36": "ca15", "37": "ca15"}
CIOFFI = {54: "nc17a", 55: "nc17a", 56: "nc17a", 60: "nc17d", 61: "nc17d", 63: "nc17f", 64: "nc17f", 67: "nc17i", 68: "nc17i"}      # groups A, D, F, I of the paper
JOYCE = {"129712": "bz13", "129714": "bz13"}
FRESH = ("ca11", "ca12", "ca13", "ca14", "ca15", "bz13")
STRANGERS = [("24", "26"), ("25", "28"), ("34", "36"), ("35", "37"), (54, 57), (56, 58), (60, 63), (61, 64)]   # tagged two days or more apart, on record at the same time


def checked(folder, name):
    known = {b: x for x, b in (r.split(maxsplit=1) for r in (HERE / "inputs.sha256").read_text().splitlines())}
    f = Path(folder) / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != known[name]:
        raise SystemExit(f"another version of {name}")
    return f


def california(folder):
    """tag -> rows of a dive log (start, end, what, depth) and the hours with sonar on record. A gap over 2 minutes ends a message."""
    ev, sonar = collections.defaultdict(list), collections.defaultdict(list)
    for n, what in (("FD", "Deep"), ("NFD", "Dive"), ("Surf", "Surface")):
        with open(checked(folder, f"falcone-2017-ziphius-socal/Falcone_ZcPaperMetaData/qR-{n}-AB.txt"), encoding="latin1", newline="") as f:
            for r in csv.DictReader(f):
                s = dt.datetime.strptime(r["StartTime"], "%m/%d/%Y %H:%M:%S").replace(tzinfo=UTC).timestamp()
                e = s + 60 * float(r["DurAvg"])
                ev[r["TagID"]].append((s, e, what))
                if r["SonarA"] == "1" or r["SonarB"] == "1":
                    sonar[r["TagID"]].append((s, e))
    out = {}
    for k, v in ev.items():
        v.sort()
        rows, (lo, hi) = [], v[0][:2]
        for s, e, _ in v[1:]:
            if s - hi > 120:
                rows.append((lo, hi, "Message", 0))
                lo, hi = s, e
            hi = max(hi, e)
        rows.append((lo, hi, "Message", 0))
        rows += [(s, e, "Surface" if w == "Surface" else "Dive", 1000.0 if w == "Deep" else 0) for s, e, w in v]
        out[k] = sorted(rows, key=lambda r: (r[0], r[2] != "Message"))
    return out, sonar


def joyce(folder):
    rows, stamp = collections.defaultdict(list), lambda s: dt.datetime.strptime(s, "%m/%d/%Y %H:%M").replace(tzinfo=UTC).timestamp()
    with open(checked(folder, "joyce-bahamas-4989990/BEHAV.csv"), newline="") as f:
        for r in csv.DictReader(f):
            rows[r["Ptt"]].append((stamp(r["Start"]), stamp(r["End"]), r["What"], float(r["DepthMin"]) if r["DepthMin"] not in ("", "NA") else 0))
    return {k: sorted(v, key=lambda r: (r[0], r[2] != "Message")) for k, v in rows.items()}


def cioffi(folder):
    rows = collections.defaultdict(list)
    with open(checked(folder, "cioffi-zc-sync/zcsync_behavior.csv"), newline="") as f:
        for r in csv.DictReader(f):
            rows[int(r["DeployID"][-3:])].append((float(r["Start"]), float(r["End"]), r["What"], float(r["DepthMean"]) if r["DepthMean"] not in ("", "NA") else 0))
    return {k: sorted(v, key=lambda r: (r[0], r[2] != "Message")) for k, v in rows.items()}


def window(W, hours):
    """companions count from the moment the last tag of the encounter was on record, for `hours`"""
    for g in {w.group for w in W}:
        team = [w for w in W if w.group == g]
        t = max(w.t0 + int(np.flatnonzero(~np.isnan(w.down))[0]) for w in team)
        for w in team:
            m = w.t0 + np.arange(len(w.down))
            w.x = w.y = np.where((m >= t) & (m < t + 60 * hours), 0.0, np.nan)
    return W


def ziphius(folder):
    F, sonar = california(folder)
    logs = {**F, **{k: v for k, v in cioffi(folder).items()}, **{k: v for k, v in joyce(folder).items() if k in JOYCE}}
    make = lambda k, g: c.from_log(str(k), g, logs[k], 800.0)
    together = [make(k, g) for k, g in {**FALCONE, **CIOFFI, **JOYCE}.items()]
    for w in together:                                                # minutes in which sonar was on record for this whale's dive or rest
        w.sonar = np.zeros(len(w.down), bool)
        for s, e in sonar.get(w.name, []) if w.group[:2] == "ca" else []:
            w.sonar[max(int(s // 60) - w.t0, 0):max(int(e // 60) - w.t0 + 1, 0)] = True
    return together, [make(k, f"x{i}") for i, p in enumerate(STRANGERS) for k in p]


def others(folder):
    L = joyce(folder)
    return ([c.from_log(k, "md11", L[k], 500.0) for k in ("111664", "111670")], [c.from_log(k, "gm12", L[k], 200.0) for k in ("111678", "111679", "112031")])


def sperm(folder):
    c.from_depth = a.aligned
    W = c.load(folder)
    out = []
    for w in W:                                                       # the Gulf holds two encounters, March and April (T-2544)
        w.sonar = np.zeros(len(w.down), bool)
        out.append(w)
    return out


class Table(c.Table):
    """T-2544's table, own forecast trained on every minute of the other dates. Only dates that hold a case are left out in turn."""

    def known(self, i, m):
        return np.ones(len(m), bool)

    def own(self):
        self.left = self.block
        prior = c.priors(self.W)
        cols = [c.own_columns(w, prior) for w in self.W]
        X = [np.concatenate([cols[i][1 - s][self.m[self.i == i]] for i in range(len(self.W))]) for s in (0, 1)]
        k = np.zeros(len(self.y), bool)
        for i in range(len(self.W)):
            q = self.i == i
            k[q] = c.Table.known(self, i, self.m[q])
        self.fold, start = {}, [None, None]
        for g in np.unique(self.left[k]):
            L = np.zeros(len(self.y))
            for s in (0, 1):
                on = self.s == s
                tr = on & (self.left != g)
                mu, sd = X[s][tr].mean(0), X[s][tr].std(0) + 1e-9
                b = start[s] = newton((X[s][tr] - mu) / sd, self.y[tr], c.OWN_RIDGE, start[s])
                q = on & k
                L[q] = np.clip(b[0] + (X[s][q] - mu) / sd @ b[1:], -8, 8)
            self.fold[g] = L[k]
        self.minutes = len(k)
        for n in ("group", "i", "m", "y", "s", "block", "left"):
            setattr(self, n, getattr(self, n)[k])
        self.p0 = np.zeros(len(self.y))
        for g, L in self.fold.items():
            q = self.left == g
            self.p0[q] = 1 / (1 + np.exp(-L[q]))


def newton(X, y, ridge, b):
    """c.fit, begun from the last date's answer"""
    X = np.c_[np.ones(len(X)), X]
    pen = np.full(X.shape[1], ridge)
    pen[0] = 1e-6
    b = np.zeros(X.shape[1]) if b is None else b.copy()
    for _ in range(25):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + np.diag(pen), X.T @ (y - p) - pen * b)
        b += step
        if np.abs(step).max() < 1e-4:
            break
    return b


def encounter(T):
    """the encounter of every date with cases. Gulf of California: March and April are two."""
    out = []
    for b in np.unique(T.block):
        g, _, n = b.partition(" ")
        out.append(g if g != "gulf07" else g + (" March" if int(n) * 1440 * 60 < 1175385600 else " April"))
    return np.array(out)


def measure(W, rng, draws=999, boot=10000, long_rest=30.0, **how):
    """T-2544's gain, with whole encounters drawn again"""
    c.LONG_REST = long_rest
    T = Table(W)
    T.own()
    r = c.rule(T, rng, draws, 10, **how)
    e, idx = np.unique(encounter(T), return_inverse=True)
    S = np.array([np.bincount(idx, r["sums"][k], len(e)) for k in range(5)])
    M = np.array([np.bincount(idx, r["moved sums"][k], len(e)) for k in range(5)])
    use = S[4] > 0
    e, S, M = e[use], S[:, use], M[:, use]
    C = rng.integers(0, len(e), (boot, len(e)))
    with np.errstate(invalid="ignore", divide="ignore"):
        r["again"] = 100 * (S[1][C].sum(1) / S[0][C].sum(1) - M[1][C].sum(1) / M[0][C].sum(1))
    r["range"], r["T"] = np.nanpercentile(r["again"], [2.5, 97.5]), T
    r["each"] = [(n, int(S[4, i]), 100 * (S[1, i] / S[0, i] - M[1, i] / max(M[0, i], 1e-9)), 100 * S[2, i] / S[4, i]) for i, n in enumerate(e)]
    r["encounters"] = len(e)
    return r


def verdict(z, x, s, rng):
    """z: goose-beaked whales tagged together, x: the same species tagged on other days, s: sperm whales"""
    n = min(len(z["again"]), len(s["again"]))
    lo, hi = np.nanpercentile(z["again"][:n] - rng.permutation(s["again"])[:n], [2.5, 97.5])
    if z["p"] <= .025 and z["gain"] >= ENOUGH and x["gain"] < z["gain"] / 2:
        v = "SEEN" + (", SPERM WHALES LOOSER" if lo > 0 else ", DIFFERENCE OPEN")
    else:
        v = "BLUNT" if z["range"][1] < SMALL else "UNDECIDED"
    return v, z["gain"] - s["gain"], lo, hi


def joint(W, rng, reach=2, draws=199):
    """second scale: of all moves with a companion on record, the share made within `reach` minutes of the same move of a companion"""
    def share(shift):
        n = hit = 0
        for i, w in enumerate(W):
            for j, b in enumerate(W):
                if i == j or b.group != w.group:
                    continue
                d = (0 if shift is None else shift[j]) + b.t0 - w.t0
                for s in (0, 1):
                    f = lambda q: np.flatnonzero((q.down[1:] == s) & (q.down[:-1] == 1 - s)) + 1
                    e, o = f(w), f(b) + d
                    k = e - d
                    ok = (k >= reach) & (k < len(b.down) - reach)
                    e, k = e[ok], k[ok]
                    ok = c.near(w, b, e, np.clip(e + w.t0 - b.t0, 0, len(b.down) - 1)) & ~np.isnan(b.down[k - reach]) & ~np.isnan(b.down[k + reach])
                    e = e[ok]
                    n += len(e)
                    if len(o) and len(e):
                        hit += (np.abs(e[:, None] - o[None]).min(1) <= reach).sum()
        return n, hit
    n, h = share(None)
    q = np.array([(lambda v: v[1] / max(v[0], 1))(share(c.shifts(W, rng))) for _ in range(draws)])
    return n, 100 * h / max(n, 1), 100 * q.mean(), 100 * (h / max(n, 1) - q.mean()) / (1 - q.mean()), (1 + (q >= h / max(n, 1)).sum()) / (draws + 1)


# ---------------------------------------------------------------- made-up whales

def couple(W, rng, share, hours=48, lag=2):
    """every encounter is a real couple with this chance: for `hours` all its whales take the dives of one of them, each start and
    end moved by up to `lag` minutes. Coverage stays what each tag sent."""
    for g in {w.group for w in W}:
        team = [w for w in W if w.group == g]
        if rng.random() >= share:
            continue
        lead = team[int(np.argmax([(~np.isnan(w.down)).sum() for w in team]))]
        t = max(w.t0 + int(np.flatnonzero(~np.isnan(w.down))[0]) for w in team)
        full = lead.whole
        for w in team:
            if w is lead:
                continue
            d = w.whole.copy()
            lo, hi = t - w.t0, min(t - w.t0 + 60 * hours, len(d))
            k = np.arange(lo, hi) + w.t0 - lead.t0                    # the minute of the leader
            ok = (k >= 0) & (k < len(full))
            new = d[lo:hi].copy()
            new[ok] = full[k[ok]]
            e = np.flatnonzero(np.diff(new)) + 1
            cut = np.sort(e + rng.integers(-lag, lag + 1, len(e))).clip(0, len(new))
            state = (new[0] + np.searchsorted(cut, np.arange(len(new)), "right")) % 2
            d[lo:hi] = state
            z = d
            w.whole = z
            rebuild(w)
    return W


def rebuild(w):
    d, hole = w.whole, w.hole
    e = np.flatnonzero(np.r_[True, np.diff(d) != 0, True])
    sp = []
    for x, y in zip(e, e[1:]):
        k = np.flatnonzero(~hole[x:y])
        for r in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1) if len(k) else []:
            sp.append((x + r[0], x + r[-1] + 1, d[x], r[0] == 0 and x > 0 and not hole[x - 1], r[-1] == y - x - 1 and y < len(d) and not hole[y]))
    u = c.from_spells(w.name, w.group, w.t0, len(d), sp)
    w.down, w.since, w.dives, w.rests = u.down, u.since, u.dives, u.rests


def pauses(rng, W):
    """one list of common rests for a whole sea: 1 to 3 hours long, every 6 to 12 hours"""
    out, t, end = [], min(w.t0 for w in W) + int(rng.integers(0, 360)), max(w.t0 + len(w.down) for w in W)
    while t < end:
        out.append((t, int(rng.integers(60, 180))))
        t += int(rng.integers(360, 720))
    return out


def world(W, rng, share=0.0, hours=48, shared=False, wave=False):
    """the same tags, dates and gaps. Every whale deals its own whole dives and rests anew.
    shared: all rest 1 to 3 hours at common hours, begun up to 15 minutes apart. wave: long rests fall in the same six hours of the day."""
    out, common = [], pauses(rng, W) if shared else None
    for w in W:
        P = w.cycles
        n = len(w.down)
        d = np.zeros(n)
        stop = None
        if shared:
            stop, j = np.zeros(n, bool), int(rng.integers(-15, 16))
            for q, m in common:
                stop[max(q + j - w.t0, 0):max(q + j + m - w.t0, 0)] = True
        t = -int(rng.integers(0, 60))
        order = list(rng.permutation(len(P)))
        while t < n:
            if not order:
                order = list(rng.permutation(len(P)))
            pick = order.pop()
            if wave:                                                  # by day the longer of three rests, by night the shorter
                three = rng.integers(0, len(P), 3)
                rest = np.array([P[q][1] for q in three])
                pick = three[rest.argmax() if ((w.t0 + t) % 1440) < 720 else rest.argmin()]
            dive, rest = P[pick]
            if t >= 0 and stop is not None:
                while t < n and stop[t]:
                    t += 1
            d[max(t, 0):max(t + dive, 0)] = 1
            t += dive + rest
        u = c.from_spells(w.name, w.group, w.t0, n, [])
        u.whole, u.hole, u.x, u.y = d, np.isnan(w.down), w.x, w.y
        rebuild(u)
        out.append(u)
    return couple(out, rng, share, hours) if share else out


def prepare(W):
    """each whale's own whole cycles: (minutes of a deep dive, minutes until the next one)"""
    for w in W:
        w.cycles = [(int(p[0].sum()), int(len(p[0]) - p[0].sum())) for p in c.pieces(w)]
    every = [p for w in W for p in w.cycles]
    for w in W:
        if len(w.cycles) < 8:
            w.cycles = w.cycles + [every[i] for i in np.linspace(0, len(every) - 1, 30).astype(int)]
    return W


WORLDS = {"no link": {}, "no link, shared rests": dict(shared=True), "no link, long rests by day": dict(wave=True),
          "1 encounter in 4 in step": dict(share=.25), "half in step": dict(share=.5), "half in step, for 12 h only": dict(share=.5, hours=12), "all in step": dict(share=1.0),
          "all in step, for 12 h only": dict(share=1.0, hours=12)}


def one(job):
    W, S, name, seed = job
    rng = np.random.default_rng(seed)
    V = world(W, rng, **{**WORLDS[name], "share": 0})
    z, x = [w for w in V if w.group[0] != "x"], [w for w in V if w.group[0] == "x"]
    k = WORLDS[name]
    if k.get("share"):
        z = couple(z, rng, k["share"], k.get("hours", HOURS))
    r, q = measure(z, rng, 99, 1000, 150.0), measure(x, rng, 20, 100, 150.0)
    return verdict(r, q, S, rng)[0], r["p"], r["gain"], r["cases"], q["gain"], q["cases"]


def simulate(W, S, rounds):
    from multiprocessing import get_context
    W = prepare(W)
    keep = {k: S[k] for k in ("again", "gain")}
    print(f"{rounds} made-up seas of each kind, {len({w.group for w in W if w.group[0] != 'x'})} encounters and {len({w.group for w in W if w.group[0] == 'x'})} pairs of strangers, 99 moved copies, 1,000 redraws")
    with get_context("spawn").Pool(2) as pool:
        for i, n in enumerate(WORLDS):
            m = rounds if n.startswith("no link") else max(rounds // 3, 1)
            R = pool.map(one, [(W, keep, n, SEED + 100000 * i + j) for j in range(m)], chunksize=4)
            f = lambda x: np.mean([r[0].startswith(x) for r in R])
            g, u = np.array([r[2] for r in R]), np.array([r[4] for r in R])
            print(f"{n:30s} {m:4d}  p<=.025 {np.mean([r[1] <= .025 for r in R]):6.1%}  SEEN {f('SEEN'):6.1%} (sperm looser {f('SEEN, S'):6.1%})  BLUNT {f('BLUNT'):6.1%}  UNDECIDED {f('UND'):6.1%}"
                  f"   gain {g.mean():+6.1f} ({np.percentile(g, 5):+.1f} to {np.percentile(g, 95):+.1f})  strangers {u.mean():+5.1f} ({np.percentile(u, 5):+.1f} to {np.percentile(u, 95):+.1f})  cases {np.mean([r[3] for r in R]):.0f}, {np.mean([r[5] for r in R]):.0f}", flush=True)


# ---------------------------------------------------------------- output

def show(name, r):
    if not r["cases"]:
        return print(f"{name:58s} no cases", flush=True)
    print(f"{name:58s} {r['cases']:5d} {r['encounters']:3d}  {r['own wrong']:5.1f}   {r['gain']:+6.1f} ({r['range'][0]:+6.1f} to {r['range'][1]:+6.1f})  p {r['p']:.3f}", flush=True)


def table(folder, W, hours):
    """fresh copies of the named whales with another window"""
    return window([copy.copy(w) for w in W], hours)


def counts(Z, X, more):
    c.LONG_REST = 150.0
    print(f"{'encounter':10s} {'whales':>6s} {'whale-hours together':>21s} {'came up':>8s} {'went down':>10s}")
    for W in (Z, X, *more):
        T = Table(W)
        T.y = np.zeros(len(T.y))                                      # outcomes are wiped before anything is counted
        R, K, _ = c.cases(T)
        near = np.concatenate([c.Table.known(T, i, T.m[T.i == i]) for i in range(len(W))])
        for g in dict.fromkeys(w.group for w in W):
            q = T.group[R] == g
            print(f"{g:10s} {sum(w.group == g for w in W):6d} {(near & (T.group == g)).sum() / 60:21.1f} {(q & (K == 1)).sum():8d} {(q & (K == 0)).sum():10d}")


def score(folder, Z, X, more):
    rng = np.random.default_rng(SEED)
    fresh = [w for w in Z if w.group in FRESH]
    s = measure(sperm(folder), rng)
    z = measure(fresh, rng, long_rest=150.0)
    x = measure(X, rng, long_rest=150.0)
    v, d, lo, hi = verdict(z, x, s, rng)
    print(f"{'':58s} cases enc.  own wrong   gain, % of squared error, whole encounters drawn again")
    show("PLANNED: goose-beaked whales tagged together, 6 new", z)
    show("strangers: tagged on other days, same waters and hours", x)
    show("sperm whales, T-2544", s)
    print(f"goose-beaked less sperm whales: {d:+.1f} ({lo:+.1f} to {hi:+.1f})\nVERDICT: {v}")
    print("each encounter: cases, gain, own forecast wrong in 100")
    for name, r in (("together", z), ("strangers", x), ("sperm", s)):
        print("  " + name + ": " + "; ".join(f"{n} {k}, {g:+.0f}%, {w:.0f}" for n, k, g, w in r["each"]))
    R, K, J, y, p0, p1, size = z["raw"]
    for q, n in ((1, "came up"), (0, "went down")):
        k = K == q
        print(f"  companion {n}: {k.sum()} cases, followed {y[k].mean():.1%}, own forecast {p0[k].mean():.1%}, told {p1[k].mean():.1%}")
    for name, W in (("together", fresh), ("strangers", X)):
        print(f"  left out, {name}:", dict(c.cases(z["T"] if W is fresh else x["T"], tell=True)[3]))
    print("planned rows, no vote")
    few = dict(draws=199, boot=4000)
    zc = dict(**few, long_rest=150.0)
    show("all 10 encounters, 4 of them published by Cioffi", measure(Z, rng, **zc))
    show("  those 4 alone", measure([w for w in Z if w.group not in FRESH], rng, **zc))
    show("companion came up", measure(fresh, rng, keep=lambda T, R, K: K == 1, **zc))
    show("companion went down", measure(fresh, rng, keep=lambda T, R, K: K == 0, **zc))
    show("moved by 10 to 30 minutes", measure(fresh, rng, move=lambda W, g: c.shifts(W, g, 10, 30), **zc))
    for h in (12, 24, 96, 100000):
        show(f"first {h} hours" if h < 1e5 else "all hours on record", measure(table(folder, fresh, h), rng, **zc))
    show("whale whose dive or rest had sonar on record left out", measure(fresh, rng, keep=lambda T, R, K: ~np.array([T.W[i].sonar[m] for i, m in zip(T.i[R], T.m[R])], bool), **zc))
    show("time turned round", measure(c.backwards(fresh), rng, **zc))
    show("within 5 minutes", within(fresh, rng, 5, zc))
    show("Blainville's beaked whales, one pair, 500 m", measure(more[0], rng, **zc))
    show("short-finned pilot whales, one trio, 200 m", measure(more[1], rng, **few))
    S = sperm(folder)
    for w in S:
        w.z, w.v = np.full(len(w.down), np.nan), np.full(len(w.down), np.nan)
    show("sperm whales, dive times only, as for the others", measure(S, rng, **few))
    print("second scale: moves made within 2 minutes of the same move of a companion")
    print(f"{'':44s} {'moves':>6s} {'real %':>7s} {'moved %':>8s} {'joint, chance taken off %':>26s}   p")
    for name, W in (("goose-beaked, 6 new encounters", fresh), ("goose-beaked, 4 published", [w for w in Z if w.group not in FRESH]), ("strangers", X),
                    ("Blainville's, one pair", more[0]), ("pilot whales, one trio", more[1]), ("sperm whales", S)):
        n, r, m, e, p = joint(W, rng)
        print(f"{name:44s} {n:6d} {r:7.1f} {m:8.1f} {e:26.1f}   {p:.3f}", flush=True)


def within(W, rng, minutes, how):
    old = c.AHEAD
    try:
        Table.__init__.__defaults__ = ("block", minutes, 0)
        return measure(W, rng, **how)
    finally:
        Table.__init__.__defaults__ = ("block", old, 0)


def main(folder, what, n=0):
    Z, X = ziphius(folder)
    window(Z, HOURS), window(X, HOURS)
    fresh = [w for w in Z if w.group in FRESH]
    if what == "--simulate":
        s = measure(sperm(folder), np.random.default_rng(SEED))
        print(f"sperm whales (known from T-2544): {s['gain']:+.1f} ({s['range'][0]:+.1f} to {s['range'][1]:+.1f}), {s['cases']} cases, {s['encounters']} encounters", flush=True)
        simulate(fresh + X, s, int(n))
        return
    more = [window(W, HOURS) for W in others(folder)]
    if what == "--counts":
        return counts(Z, X, more)
    if what == "--rehearse":
        rng = np.random.default_rng(1)
        c.LONG_REST = 150.0
        V = [couple(world(prepare(W), rng), rng, share) for W, share in ((Z, .5), (X, 0), (more[0], 1), (more[1], 0))]
        for w in (q for W in V for q in W):
            w.sonar = np.zeros(len(w.down), bool)
        Z, X, more = V[0], V[1], V[2:]
    score(folder, Z, X, more)


if __name__ == "__main__":
    main(*sys.argv[1:])
