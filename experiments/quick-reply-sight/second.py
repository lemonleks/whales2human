"""Second program for the quick-reply plan, written from the plan's text alone.

Run (one BLAS thread each, three worker processes):
  OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  python3 -I -B second.py DATA REPO check        # recorded calls, 999 slides
  python3 -I -B second.py DATA REPO seas [N0 N1]  # N0 seas without reply, N1 per plant
  python3 -I -B second.py DATA REPO variants [N]  # other readings of the plan
DATA holds S19A/dswp-2014-2016-retagged-maor-2025.csv, REPO is the repository
root (only the tag-to-date key deployments.csv is read there).
"""
import csv, sys, time
from hashlib import sha256
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
import numpy as np

SEED = 77003311
CUT, STEP, SLIDES = 2.5, 10.0, 99
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
RELEASE = dict(sw061b=26800, sw078a=35570, sw085a=34230, sw090b=32455, sw106a=30625,
               sw106b=32145, sw114b=23360, sw119a=33440, sw119b=31590)


# ---------------------------------------------------------------- sample
class Sample:
    def __init__(self, data, repo):
        key = Path(repo) / "experiments/galapagos-ocean/extensions/dominica/deployments.csv"
        table = Path(data) / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
        for path, digest in ((key, DATES), (table, SOURCE)):
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise SystemExit(f"checksum mismatch: {path.name}")
        date = {r["tag"]: r["date"] for r in csv.DictReader(open(key, newline=""))}
        groups, self.dropped = defaultdict(list), Counter()
        for line, r in enumerate(csv.DictReader(open(table, newline="", encoding="utf-8-sig")), 2):
            tag, whale = r["Tag"].strip(), r["Whale"].strip()
            self.dropped["rows"] += 1
            if not whale or r["Focal"].strip() not in ("0", "1", "0.0", "1.0"):
                self.dropped["no label or focal"] += 1
                continue
            t, d, n = float(r["TsTo"]), float(r["Duration"]), float(r["nClicks"])
            if t >= RELEASE.get(tag, np.inf):
                self.dropped["after release"] += 1
                continue
            if not d > 0 or n < 2:
                self.dropped["duration or clicks"] += 1
                continue
            groups[tag, r["REC"].strip()].append((t, line, d, n, float(r["Focal"]), whale))
        runs = []
        for (tag, rec), rows in sorted(groups.items()):
            rows.sort()
            tie = [b[0] - a[0] <= 0.010 + 1e-9 for a, b in zip(rows, rows[1:])]
            run = []
            for i, r in enumerate(rows):
                if (i and tie[i - 1]) or (i < len(tie) and tie[i]):
                    self.dropped["tied"] += 1
                    runs.append((tag, run)); run = []
                    continue
                if run and (r[0] - run[-1][0] > STEP + 1e-9 or r[0] < run[-1][0] + run[-1][2] - 1e-9):
                    runs.append((tag, run)); run = []
                run.append(r)
            runs.append((tag, run))
        runs = [(tag, run) for tag, run in runs if len(run) >= 4]

        # flat arrays over all calls, plus one record per run
        flat = [(tag, c) for tag, run in runs for c in run]
        self.start = np.array([c[0] for _, c in flat])
        self.dur = np.array([c[2] for _, c in flat])
        self.runs, lab, at = [], [], 0
        for tag, run in runs:
            names = sorted({c[5] for c in run})
            l = np.array([names.index(c[5]) for c in run])
            free = [k for k in range(len(names)) if k not in (l[0], l[-1])]
            self.runs.append((at, at + len(run), l, len(names), free))
            lab += list(l); at += len(run)
        lab = np.array(lab)
        first = np.zeros(at, bool); first[[r[0] for r in self.runs]] = True
        pos = np.concatenate([np.arange(b - a) for a, b, *_ in self.runs])
        self.nruns = len(runs)
        self.change = np.r_[False, lab[1:] != lab[:-1]] & ~first      # every change in a run
        self.target = np.flatnonzero(pos >= 3)
        T = self.target
        self.y = self.change[T].astype(float)
        tags = np.array([t for t, _ in flat])
        self.tag = tags[T]
        dates = sorted({date[t] for t in self.tag})
        self.dates = dates
        self.date = np.array([dates.index(date[t]) for t in self.tag])
        clicks = np.array([c[3] for _, c in flat]); focal = np.array([c[4] for _, c in flat])
        s1, s2 = ~self.change[T - 1], ~self.change[T - 1] & ~self.change[T - 2]
        self.fixed = np.column_stack([focal[T - 1], np.log(clicks[T - 1]), np.log(self.dur[T - 1]), s1, s2]).astype(float)
        one = set()
        for d in range(len(dates)):
            count = Counter(self.tag[self.date == d])
            one.add(max(count, key=lambda t: (count[t], t)))
        self.one = np.isin(self.tag, sorted(one))

    def pauses(self, S):
        """Pause before every call of tables S (T, calls); first call of a run is meaningless."""
        P = np.zeros_like(S)
        P[:, 1:] = S[:, 1:] - S[:, :-1] - self.dur[:-1]
        return P


# ---------------------------------------------------------------- slides
def slide(sm, start, n, rng):
    """n tables in which every voice of every run is moved as a whole, both end voices still,
    uniformly over all joint placements with pauses >= 0 and steps <= 10 s."""
    S = np.repeat(start[None], n, 0)
    for a, b, l, K, free in sm.runs:
        if not free:
            continue
        s, f, e = start[a:b], l[0], l[-1]
        h = np.diff(s); g = h - sm.dur[a:b - 1]
        D = np.full((K, K), np.inf); np.fill_diagonal(D, 0)      # off[y]-off[x] <= D[x,y]
        D[f, e] = D[e, f] = 0
        u, v = l[:-1], l[1:]
        np.minimum.at(D, (u, v), np.where(u == v, 0, STEP - h))
        np.minimum.at(D, (v, u), np.where(u == v, 0, g))
        for k in range(K):
            D = np.minimum(D, D[:, k:k + 1] + D[k:k + 1])
        lo, hi = -D[free, f], D[f, free]
        move = u != v
        u, v, hm, gm = u[move], v[move], h[move], g[move]
        got, need, tries = [], n, 0
        while need:
            m = max(16, 3 * need) if len(free) > 1 else need
            off = np.zeros((m, K))
            off[:, free] = lo + (hi - lo) * rng.random((m, len(free)))
            if len(free) > 1:
                d = off[:, v] - off[:, u]
                off = off[((d >= -gm - 1e-9) & (d <= STEP - hm + 1e-9)).all(1)][:need]
                tries += m
                if tries > 3_000_000:
                    raise RuntimeError("no legal placement found")
            got.append(off); need -= len(off)
        S[:, a:b] += np.concatenate(got)[:, l]
    return S


# ---------------------------------------------------------------- fitted gain
def newton(X, y, w, ridge, b):
    """Batched logistic fits, X (T, m, k) with intercept first and unpenalised. A step is halved
    for a table until its loss does not rise."""
    k = X.shape[2]
    pen = np.full(k, ridge); pen[0] = 0
    def loss(b):
        e = (X @ b[..., None])[..., 0]
        return e, (w * (np.logaddexp(0, e) - y * e)).sum(1) + (pen * b * b).sum(1) / 2
    e, now = loss(b)
    for it in range(100):
        p = 1 / (1 + np.exp(-e))
        grad = ((w * (y - p))[:, None] @ X)[:, 0] - pen * b
        H = (X * (w * p * (1 - p))[..., None]).swapaxes(1, 2) @ X + np.diag(pen)
        s = np.linalg.solve(H + 1e-10 * np.eye(k), grad[..., None])[..., 0]
        if np.abs(s).max() < 1e-7:                                # next error is about its square
            return b + s
        size = np.ones((len(b), 1))
        for _ in range(40):
            e, new = loss(b + size * s)
            worse = new > now + 1e-10
            if not worse.any():
                break
            size[worse] /= 2
        b, now = b + size * s, new
    raise RuntimeError(f"logistic fit did not converge, last step {np.abs(s).max():.1e}")


def gains(sm, P, ridge=0.002, weighted_sd=False, use=None):
    """Equal-date gain of the pause in the shared range for each table; and dates scored.
    Returns by-date gains (T, dates), nan when a date is not scored. The plan's "ridge 0.001" is read as
    loss + 0.001 |b|^2, that is a curvature of 0.002: only this gives the published .006827."""
    T = sm.target; y, date = sm.y, sm.date
    keep = np.ones(len(T), bool) if use is None else use
    T, y, date, fixed = T[keep], y[keep], date[keep], sm.fixed[keep]
    p, prev = P[:, T], np.log1p(np.maximum(P[:, T - 1], 0))
    cur = np.log1p(np.maximum(p, 0))
    nT, nd = len(P), len(sm.dates)
    out = np.full((nT, nd), np.nan)
    order = {c: np.argsort(p[:, y == c], 1) for c in (0, 1)}
    psort = {c: np.take_along_axis(p[:, y == c], order[c], 1) for c in (0, 1)}
    dsort = {c: date[y == c][order[c]] for c in (0, 1)}
    onehot = (date[:, None] == np.arange(nd)).astype(float)
    for f in range(nd):
        q = {}
        for c in (0, 1):
            mask = dsort[c] != f
            tr = psort[c][mask].reshape(nT, -1)
            for z in (.1, .9):                                    # linear interpolation
                x = z * (tr.shape[1] - 1); i = int(x)
                q[c, z] = tr[:, i] + (x - i) * (tr[:, min(i + 1, tr.shape[1] - 1)] - tr[:, i])
        lo, hi = np.maximum(q[0, .1], q[1, .1]), np.minimum(q[0, .9], q[1, .9])
        inside = (p >= lo[:, None]) & (p <= hi[:, None])
        test = inside & (date == f)
        n1, n = (test & (y == 1)).sum(1), test.sum(1)
        ok = np.flatnonzero((n >= 10) & (n1 >= 3) & (n - n1 >= 3))
        if not len(ok):
            continue
        train = inside[ok] & (date != f)
        m = train.sum(1).max()
        idx = np.argsort(~train, 1, kind="stable")[:, :m]         # training rows first, padded
        real = np.take_along_axis(train, idx, 1)
        per = train @ onehot
        w = np.where(real, 1 / np.maximum(np.take_along_axis(per, date[idx], 1), 1), 0)
        def design(ix):
            return np.concatenate([np.ones(ix.shape + (1,)), fixed[ix],
                                   np.take_along_axis(prev[ok], ix, 1)[..., None],
                                   np.take_along_axis(cur[ok], ix, 1)[..., None]], 2)
        X = design(idx)
        v = (w if weighted_sd else real.astype(float))[..., None]
        mu = (X * v).sum(1) / v.sum(1); sd = np.sqrt((v * (X - mu[:, None]) ** 2).sum(1) / v.sum(1))
        mu[:, 0] = 0; sd[:, 0] = 1; sd[sd < 1e-12] = 1
        X = (X - mu[:, None]) / sd[:, None] * real[..., None]
        yy = y[idx]
        full = np.flatnonzero(date == f)
        Z = (design(np.repeat(full[None], len(ok), 0)) - mu[:, None]) / sd[:, None]
        tt = test[ok][:, full]
        brier = []
        for k in (7, 8):                                          # history, history + pause
            b0 = newton(X[:1, :, :k], yy[:1], w[:1], ridge, np.zeros((1, k)))
            b = newton(X[..., :k], yy, w, ridge, np.repeat(b0, len(ok), 0))
            pr = 1 / (1 + np.exp(-(Z[..., :k] @ b[..., None])[..., 0]))
            brier.append((tt * (pr - y[full]) ** 2).sum(1) / tt.sum(1))
        out[ok, f] = brier[0] - brier[1]
    return out


# ---------------------------------------------------------------- the five tests
def scan(p):
    """p (tables, changes): largest |count below t - mean count| over every t, and the mean curve at CUT."""
    n = len(p)
    v = p[:, np.ptp(p, 0) > 1e-9]                                 # a pause that never moves adds nothing
    M = (p < CUT).sum() / n
    if not v.size:
        return np.zeros(n), M
    flat = v.ravel(); who = np.repeat(np.arange(n), v.shape[1])
    o = np.argsort(flat, kind="stable"); flat, who = flat[o], who[o]
    C = np.zeros((n, len(flat)), np.float32); C[who, np.arange(len(flat))] = 1
    np.cumsum(C, 1, out=C)
    C = np.abs(C - np.arange(1, len(flat) + 1, dtype=np.float32) / n)
    C[:, :-1][:, flat[1:] == flat[:-1]] = 0                       # ties are one jump
    return C.max(1).astype(float), M


def tests(sm, P):
    """Row 0 of P is the sea, the others are its slides."""
    k = len(P) - 1; most = 0.05 * (k + 1) - 1 + 1e-9              # 4 of 99
    ch = sm.target[sm.y == 1]
    G = gains(sm, P); scored = (~np.isnan(G)).sum(1)
    g = np.array([np.nanmean(r) if s >= 6 else np.inf for r, s in zip(G, scored)])
    n_fit = (g[1:] >= g[0] - 1e-12).sum()
    c = (P[:, ch] < CUT).sum(1)
    top, M = scan(P[:, sm.target[(sm.y == 1) & sm.one]])
    short = M - (P[0, sm.target[(sm.y == 1) & sm.one]] < CUT).sum()
    fire = [scored[0] >= 6 and n_fit <= most, (c[1:] >= c[0]).sum() <= most, (c[1:] <= c[0]).sum() <= most,
            (top[1:] >= top[0] - 1e-4).sum() <= most, short > 0 and (top[1:] >= short - 1e-4).sum() <= most]
    return np.array(fire, float), dict(g=g, scored=scored, n_fit=n_fit, c=c, top=top, short=short, G=G)


# ---------------------------------------------------------------- plants
def plant_single(sm, s, delay, share, rng, last=True, scored_only=False):
    """After a change of label the answering call alone goes to delay*exp(.1 z) after the last end."""
    s = s.copy(); chosen = moved = 0
    for a, b, *_ in sm.runs:
        for i in range(a + 1, b):
            if not sm.change[i] or (scored_only and i < a + 3) or rng.random() >= share:
                continue
            chosen += 1
            new = s[i - 1] + sm.dur[i - 1] + delay * np.exp(.1 * rng.standard_normal())
            if new - s[i - 1] > STEP or (i == b - 1 and not last):
                continue
            if i < b - 1 and (new + sm.dur[i] > s[i + 1] or s[i + 1] - new > STEP):
                continue
            s[i] = new; moved += 1
    return s, chosen, moved


def plant_whole(sm, delay, rng, pool=200):
    """Each run takes, of 200 legal slides, the one with the least mean |ln(pause/delay)| at changes."""
    S = slide(sm, sm.start, pool, rng); P = sm.pauses(S)
    s = sm.start.copy(); possible = moved = 0
    for a, b, l, K, free in sm.runs:
        c = a + np.flatnonzero(sm.change[a:b]); possible += len(c)
        if free:
            far = np.abs(np.log(np.maximum(P[:, c], 1e-3) / delay)).mean(1)
            s[a:b] = S[far.argmin(), a:b]
            moved += (np.ptp(P[:, c], 0) > 1e-9).sum()
    return s, possible, moved


def sea(job):
    code, kind, delay, share, opts, number = job
    rng = np.random.default_rng([SEED, code + 50 * bool(opts), number])
    if kind == "whole":
        s, chosen, moved = plant_whole(SM, delay, rng)
    else:
        s, chosen, moved = slide(SM, SM.start, 1, rng)[0], 0, 0
        if kind == "single":
            s, chosen, moved = plant_single(SM, s, delay, share, rng, **opts)
    P = SM.pauses(np.concatenate([s[None], slide(SM, s, SLIDES, rng)]))
    fire, d = tests(SM, P)
    near = np.abs(np.log(np.maximum(P[0, SM.change], 1e-3) / delay)) < .25 if delay else np.zeros(1)
    return code, np.r_[fire, chosen, moved, d["n_fit"] / SLIDES, d["c"][0], d["c"][1:].mean(), near.mean(), d["scored"][0] < 6]


def setup(data, repo):
    global SM
    SM = Sample(data, repo)


def run(settings, args):
    jobs = [(i, k, d, sh, o, j) for i, (k, d, sh, o, n) in enumerate(settings) for j in range(n)]
    res = defaultdict(list); t0 = time.time()
    print("setting                          seas |  fit more fewer scan scan-short | moved/chosen | mean tail of fit |"
          " short changes sea, slides | changes near delay | seas <6 dates")
    with Pool(3, setup, args) as pool:
        for code, r in pool.imap(sea, jobs, chunksize=5):
            res[code].append(r)
            k, d, sh, o, n = settings[code]
            if len(res[code]) == n:
                m = np.array(res[code]); f = m[:, :5].sum(0).astype(int); c, mv = m[:, 5].sum(), m[:, 6].sum()
                name = f"{k} {d or ''} {'' if sh is None else f'{sh:.0%}'} {' '.join(f'{a}={b}' for a, b in o.items())}"
                print(f"{name:32s} {n:4d} | {f[0]:4d} {f[1]:4d} {f[2]:5d} {f[3]:4d} {f[4]:10d} | "
                      f"{mv / n:6.1f}/{c / n:6.1f} = {mv / c if c else float('nan'):.3f} | {m[:, 7].mean():.3f} | "
                      f"{m[:, 8].mean():.1f} {m[:, 9].mean():.1f} | {m[:, 10].mean():.3f} | {int(m[:, 11].sum())}", flush=True)
    print(f"{time.time() - t0:.0f} s")


# ---------------------------------------------------------------- recorded calls
def check(sm):
    ch = sm.y == 1
    P0 = sm.pauses(sm.start[None])
    print("rows", dict(sm.dropped))
    print("runs", sm.nruns, "known starts", len(sm.target), "changes", int(sm.y.sum()), "dates", len(sm.dates))
    print("short changes, all tags", int((P0[0, sm.target[ch]] < CUT).sum()), "of", int(ch.sum()),
          "| one tag per date", int((P0[0, sm.target[ch & sm.one]] < CUT).sum()), "of", int((ch & sm.one).sum()),
          "| starts on those tags", int(sm.one.sum()), "| changes in whole runs", int(sm.change.sum()))
    for ridge in (.001, .002, .0005):
        for ws in (False, True):
            G = gains(sm, P0, ridge, ws)[0]
            print(f"gain, curvature {ridge} weighted sd {ws}: {np.nanmean(G):.6f} on {(~np.isnan(G)).sum()} dates")
    G = gains(sm, P0)[0]
    print("by date", " ".join(f"{d}:{g:+.5f}" for d, g in zip(sm.dates, G) if g == g))
    G = gains(sm, P0, use=sm.one)[0]
    print(f"one tag per date: gain {np.nanmean(G):.6f} on {(~np.isnan(G)).sum()} dates")
    for rep in range(2):
        t0 = time.time(); rng = np.random.default_rng([SEED, 1000 + rep])
        P = sm.pauses(np.concatenate([sm.start[None], slide(sm, sm.start, 999, rng)]))
        t1 = time.time(); fire, d = tests(sm, P); g, c = d["g"][1:], d["c"][1:]
        q = np.percentile(g, [2.5, 50, 97.5])
        print(f"999 slides, set {rep}: at or above the recorded gain {d['n_fit']}, gains {q[0]:.6f} {q[1]:.6f} {q[2]:.6f}, "
              f"fewest dates {d['scored'].min()}, short changes {c.min()}-{c.max()} median {np.median(c):.0f}, "
              f"one tag: shortage {d['short']:.3f}, maxima at least that {(d['top'][1:] >= d['short'] - 1e-4).sum()}, "
              f"recorded maximum {d['top'][0]:.3f}; {t1 - t0:.1f} s + {time.time() - t1:.1f} s")
        T = P[:, sm.target[ch]]
        mv = np.ptp(T, 0) > 1e-9
        print(f"  changes that move {mv.sum()}, that cross 2.5 s {((T < CUT).any(0) & (T >= CUT).any(0)).sum()}, "
              f"smallest pause {P[:, np.r_[False, np.ones(P.shape[1] - 1, bool)] & sm_inner(sm)].min():.2e}")


def sm_inner(sm):
    inner = np.ones(len(sm.start), bool); inner[[r[0] for r in sm.runs]] = False
    return inner


if __name__ == "__main__":
    data, repo, what = sys.argv[1:4]; rest = [int(x) for x in sys.argv[4:]]
    if what == "check":
        check(Sample(data, repo))
    elif what == "seas":
        n0, n1 = rest or (400, 200)
        run([("none", 0, None, {}, n0)] + [("single", d, .5, {}, n1) for d in (.3, .6, 1., 1.5, 2.3)]
            + [("single", d, .1, {}, n1) for d in (.6, 1.5)] + [("whole", d, None, {}, n1) for d in (1.5, 2.3)], (data, repo))
    elif what == "variants":
        n = rest[0] if rest else 100
        run([("single", d, .5, o, n) for d in (.6, 1.5) for o in (dict(last=False), dict(scored_only=True))], (data, repo))
