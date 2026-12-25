"""Does a goat herd come to a calling goat, beyond what it does anyway in the same state? Implements plan.md.

    python3 -I experiments/goat-calls/score.py --counts   FILE   real calls, counts and the state before them
    python3 -I experiments/goat-calls/score.py --made-up  FILE   real tracks, every call time made up
    python3 -I experiments/goat-calls/score.py --rehearse FILE   the score's own table, with made-up calls
    python3 -I experiments/goat-calls/score.py            FILE   the planned score

FILE is submitted_final_data.txt from doi:10.3389/fevo.2019.00073 (Data Sheet 1). Needs numpy.
Measure "pair" is the program of ../voice-or-mover/score.py (T-2629), imported and not changed.
"""
import csv
import datetime as dt
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np

SHA = "d2b82d4000dbb8067209e5989cc56ddfb1ce26d9c7bf9d810c19a4a3570c2a44"
W = 12                      # steps of 10 s: 120 s, as in T-128, T-2406 and T-2629
K = 10
MINPOOL = 50
OTHERS = 8                  # companions with a known place, at least
N = 16
NAMES = ["caller moved, last 60 s", "caller moved, last 20 s", "caller towards the herd, last 60 s",
         "caller to the herd's middle", "widest companion from the middle", "herd towards caller, last 60 s",
         "herd towards caller, last 120 s", "herd towards caller, last 300 s", "companions moved, last 60 s",
         "share of companions walking", "time of day"]
WEIGHT = np.array([1, 1, 1, 2, 1, 2, 2, 2, 1, 1, 1.0])
SEED = 20261224
NULL = 1000
STOP = 10.0                 # metres in 120 s


def t2629():
    path = pathlib.Path(__file__).resolve().parent.parent / "voice-or-mover" / "score.py"
    spec = importlib.util.spec_from_file_location("voice_or_mover", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = t2629()
PICK = V.pick


def load(path):
    """One dict per date: places every 10 s (metres), who called when. Herding and split times are cut out."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != SHA:
        sys.exit("this is not the file of the plan")
    zero = dt.datetime(2015, 9, 9)
    place, calls, bad, clock = {}, set(), set(), {}
    with open(path) as f:
        r = csv.reader(f, delimiter="\t")
        next(r)
        for _, t, i, lon, lat, c, _, b in r:
            s = clock.get(t)
            if s is None:
                s = clock[t] = int((dt.datetime.strptime(t, "%Y-%m-%d %H:%M:%S") - zero).total_seconds())
            k = (s, int(i) - 1)
            place[k] = (np.nan, np.nan) if lon == "NA" else (float(lon), float(lat))
            if c == "Y":
                calls.add(k)
            if b == "Y":
                bad.add(s)
    key, val = np.array(list(place)), np.array(list(place.values()))
    xy = np.column_stack([(val[:, 0] - 15.76) * 111320 * np.cos(np.radians(22.38)), (val[:, 1] + 22.38) * 110574])
    days = []
    for d in sorted({s // 86400 for s, _ in place}):
        on = key[:, 0] // 86400 == d
        sec = key[on, 0] - d * 86400
        full = np.full((N, 86400, 2), np.nan)
        full[key[on, 1], sec] = xy[on]
        seen = np.zeros(86400, bool)
        seen[sec] = True
        cut = np.array([s - d * 86400 for s in bad if s // 86400 == d], int)
        full[:, cut], seen[cut] = np.nan, False
        a = sec.min() // 10 * 10
        m = (sec.max() - a) // 10 + 1
        P, A = np.full((N, m, 2), np.nan), np.zeros((N, m), bool)
        for t in range(m):
            s = a + 10 * t
            w = full[:, max(0, s - 2):s + 3]
            ok = (~np.isnan(w[:, :, 0])).sum(1) >= 3
            if ok.any():
                P[ok, t] = np.nanmedian(w[ok], 1)
            A[:, t] = seen[s]
        days.append({"group": "goats", "date": (zero + dt.timedelta(days=int(d))).strftime("%m-%d"), "P": P, "A": A,
                     "C": sorted((int(s - d * 86400 - a), int(i)) for s, i in calls if s // 86400 == d)})
    return days


# ---------------------------------------------------------------- measure "herd": one caller, all companions together
def herd(day):
    """Every (caller, step) with a known state, and how far the companions came towards the caller's place."""
    P = day["P"]
    n, m, _ = P.shape
    size = V.size
    b1, b2, b6, b12, b30 = (V.back(P, k) for k in (1, 2, 6, 12, 30))
    walk = size(b6)
    rows = []
    for i in range(n):
        o = [x for x in range(n) if x != i]
        Q = P[o]
        have = ~np.isnan(Q[:, :, 0])
        known = have.copy()                         # known 300 s ago, now, and at the end of the window
        known[:, 30:] &= have[:, :-30]
        known[:, :30] = False
        known[:, :-W] &= have[:, W:]
        known[:, -W:] = False
        known &= ~np.isnan(b6[o][:, :, 0]) & ~np.isnan(b12[o][:, :, 0])
        cnt = known.sum(0)
        q = np.where(known[:, :, None], Q, np.nan)
        mid = V.mean(q, 0)
        gap = P[i] - mid
        dist = size(gap)
        u = gap / np.maximum(dist, 1e-9)[:, None]
        toward = lambda v: (V.mean(np.where(known[:, :, None], v, np.nan), 0) * u).sum(1)
        far = np.where(known, size(Q - mid[None]), -1).max(0)
        ww = np.where(known, walk[o], np.nan)
        come = {}
        for k in (6, 12, 18, 24, 30):
            come[k] = toward(V.ahead(Q, k)) if k <= 12 else np.where(
                (known & ~np.isnan(V.ahead(Q, k)[:, :, 0])).sum(0) >= OTHERS, toward(V.ahead(Q, k)), np.nan)
        z = np.stack([np.sqrt(walk[i]), np.sqrt(size(b2[i])), -(b6[i] * u).sum(1), dist, far,
                      toward(b6[o]), toward(b12[o]), toward(b30[o]), np.sqrt(V.mean(ww, 0)),
                      V.mean(np.where(np.isnan(ww), np.nan, ww > 5), 0), np.arange(m) / 360.0], 1)
        own = -(V.ahead(P, W)[i] * u).sum(1)        # the caller's own way to the herd's middle, next 120 s
        ok = (cnt >= OTHERS) & (dist >= 5) & ~np.isnan(z).any(1) & ~np.isnan(come[W])
        t = np.flatnonzero(ok)
        rows.append(np.column_stack([np.full(len(t), i), t, z[t]] + [come[k][t] for k in (6, 12, 18, 24, 30)] + [own[t]]))
    R = np.concatenate(rows)
    nz = len(NAMES)
    return {"i": R[:, 0].astype(int), "t": R[:, 1].astype(int), "z": R[:, 2:2 + nz], "y": R[:, 3 + nz],
            "more": dict(zip((60, 120, 180, 240, 300, "caller"), R[:, 2 + nz:].T)), "m": m, "date": day["date"]}


def silence(calls, m):
    """first: the herd's first call after 120 s of silence, by the last step at least 2 s before it.
    loud: steps with any call in the 120 s before them. later: steps with any call in the 120 s after them."""
    first, loud, later = np.zeros((N, m), bool), np.zeros(m, bool), np.zeros(m, bool)
    last = -1e9
    for s, i in sorted(calls):
        lo = int((s - 2) // 10) + 1
        loud[max(0, lo):max(0, lo + W)] = True
        later[max(0, lo - 1 - W):max(0, lo)] = True
        if s - last > 120 and 0 <= lo - 1 < m:
            first[i, lo - 1] = True
        last = s
    return first, loud, later


def curve(z):
    return np.column_stack([np.ones(len(z)), z, z ** 2])


def fit(H, sil, y=None):
    """Case and silent rows of all dates, the forecast from silent moments of the other dates."""
    parts = []
    for d, h in enumerate(H):
        first, loud, later = sil[d]
        case = first[h["i"], h["t"]]
        quiet = ~loud[h["t"]] & ~later[h["t"]]
        parts.append((case, quiet, h["z"], h["y"] if y is None else y[d]))
    g = np.concatenate([z[q] for _, q, z, _ in parts])
    mu, sd = g.mean(0), g.std(0) + 1e-9
    mats = []
    for _, q, z, yy in parts:
        ok = q & ~np.isnan(yy)
        X = curve((z[ok] - mu) / sd)
        mats.append((X.T @ X, X.T @ yy[ok]))
    XX, XY = sum(a for a, _ in mats), sum(b for _, b in mats)
    out = []
    for d, (case, q, z, yy) in enumerate(parts):
        beta = np.linalg.solve(XX - mats[d][0] + 10 * np.eye(len(XX)), XY - mats[d][1])
        v = (z - mu) / sd
        out.append((case, q & ~np.isnan(yy), v, yy, curve(v) @ beta))
    return out


def herd_rows(H, sil, y=None):
    """One row per call: date, caller, step, metres come, expected, distance to the middle, index."""
    rows = []
    left = 0
    for d, (case, q, v, yy, f) in enumerate(fit(H, sil, y)):
        for c in np.flatnonzero(case & ~np.isnan(yy)):
            pool = np.flatnonzero(q & (H[d]["i"] == H[d]["i"][c]))
            if len(pool) < MINPOOL:
                left += 1
                continue
            near = pool[np.argpartition((((v[pool] - v[c]) * WEIGHT) ** 2).sum(1), K)[:K]]
            e = yy[near].mean() + f[c] - f[near].mean()
            rows.append((d, H[d]["i"][c], H[d]["t"][c], yy[c], e, H[d]["z"][c, 3], c))
    return np.array(rows).reshape(-1, 7), left


def flip(rows, nd, rng, B=4000):
    """Chance that whole dates with random signs give at least the observed sum."""
    s = np.bincount(rows[:, 0].astype(int), rows[:, 3] - rows[:, 4], nd)
    s = s[s != 0]
    if not len(s):
        return 1.0
    r = rng.choice([-1.0, 1.0], (B, len(s))) @ s
    return (1 + (r >= s.sum() - 1e-9).sum()) / (1 + B)


def extra(rows):
    return (rows[:, 3] - rows[:, 4]).mean() if len(rows) else np.nan


# ---------------------------------------------------------------- measure "pair": T-2629, repaired (silent throughout)
def strict(T, first, recent, mirror):
    case, ctrl = PICK(T, first, recent, mirror)
    if not mirror:
        i, t = T["i"], T["t"]
        for k in range(1, W + 1):
            ctrl = ctrl & ~(recent[i, np.minimum(t + k, T["m"] - 1)] & ~recent[i, t])
    return case, ctrl


def pair_rows(T, voice, **kw):
    V.pick = strict
    out = V.compare(T, voice, **kw)[0]
    V.pick = PICK
    return out


# ---------------------------------------------------------------- made-up calls on real tracks
def bouts(calls, gap=150):
    """Real bouts as patterns: seconds after the first call, and who (0 is the first caller)."""
    out, last = [], -1e9
    for s, i in sorted(calls):
        if s - last > gap:
            out.append((s, [], [i]))
        s0, pat, who = out[-1]
        if i not in who:
            who.append(i)
        pat.append((s - s0, who.index(i)))
        last = s
    return [p for _, p, _ in out]


def hazard(H, sil):
    """How the chance of a first call depends on the state before it. Nothing after a call is read."""
    cols = [3, 4, 0, 6]                              # distance, spread, caller's walk, herd's drift
    X, y, who = [], [], []
    for h, (first, loud, later) in zip(H, sil):
        ok = ~loud[h["t"]]
        X.append(h["z"][ok][:, cols])
        y.append(first[h["i"], h["t"]][ok])
        who.append(h["i"][ok])
    X, y, who = np.concatenate(X), np.concatenate(y).astype(float), np.concatenate(who)
    mu, sd = X.mean(0), X.std(0)
    G = np.column_stack([np.ones(len(X)), np.clip((X - mu) / sd, -3, 3)])
    b = np.array([np.log(y.mean()), 0, 0, 0, 0])
    for _ in range(30):
        p = 1 / (1 + np.exp(-G @ b))
        pen = np.diag([0, 1, 1, 1, 1.0])
        b = b + np.linalg.solve((G * (p * (1 - p))[:, None]).T @ G + pen, G.T @ (y - p) - pen @ b)
    share = np.array([(y[who == i].sum() + .5) / max(1, (who == i).sum()) for i in range(N)])
    for h in H:
        g = np.column_stack([np.ones(len(h["t"])), np.clip((h["z"][:, cols] - mu) / sd, -3, 3)])
        h["state"] = g @ b
        h["who"] = np.log(share[h["i"]])
    return b


def invent(H, days, kind, rng, force=1.0):
    """A made-up first call takes the place of every real one: same date, same number, a real bout's pattern."""
    fake = []
    for h, day in zip(H, days):
        real = day["C"]
        r1, rl, rf = h["real"]
        taken = rl | rf                             # keep 120 s away from any real call
        w = h["who"] + (0 if kind == "any time" else h["state"])
        if kind == "herd settles":
            w = w + force * h["settle"]
        if kind == "herd turns":
            w = w + force * h["y"] / 10             # the caller knows what the herd will do: no comparison can see that
        w = np.exp(w - w.max())
        w[taken[h["t"]]] = 0
        pats = bouts(real)
        calls, free = [], np.ones(h["m"], bool)
        for pat in [pats[k] for k in rng.permutation(len(pats))][:h["count"]]:
            p = w * free[h["t"]]
            if p.sum() <= 0:
                break
            c = rng.choice(len(p), p=p / p.sum())
            i, s0 = h["i"][c], h["t"][c] * 10 + 2 + 10 * rng.random()
            ids = np.concatenate([[i], rng.permutation([x for x in range(N) if x != i])])
            calls += [(s0 + a, int(ids[b])) for a, b in pat]
            t0, t1 = h["t"][c], int(h["t"][c] + pat[-1][0] / 10)
            free[max(0, t0 - 27):t1 + 27] = False
        fake.append(sorted(calls))
    return fake


def fake_silence(fake, h):
    first, loud, later = silence(fake, h["m"])
    _, rl, rf = h["real"]
    return first, loud | rl, later | rf              # comparison moments stay clear of real calls too


def turned(day):
    """The same date run backwards."""
    return {**day, "P": day["P"][:, ::-1], "A": day["A"][:, ::-1]}


def mirrors(sil):
    """before: the 120 s that end at the call. backwards: time reversed, so the state is what follows the call."""
    first, loud, later = sil
    b = np.zeros_like(first)
    b[:, :-W] = first[:, W:]
    b &= ~loud[None]
    r = np.zeros_like(first)
    r[:, 1:] = first[:, :-1]                         # the first step after the call
    return (b, loud, later), (r[:, ::-1], later[::-1], loud[::-1])


def prepare(days, pairs=True):
    H = [herd(d) for d in days]
    for h, day in zip(H, days):
        h["back"] = herd(turned(day))
    for h, day in zip(H, days):
        h["real"] = silence(day["C"], h["m"])
        first, loud, _ = h["real"]
        h["count"] = int(first[h["i"], h["t"]].sum())
        sh = np.full((N, h["m"]), np.nan)
        sh[h["i"], h["t"]] = h["z"][:, 9]
        fut = np.full(sh.shape, np.nan)
        fut[:, :-W] = sh[:, W:]
        h["settle"] = np.nan_to_num(sh - fut)[h["i"], h["t"]] * 2
    T = [V.triples(d) for d in days] if pairs else None
    return H, T


def three(H, sil):
    """Rows after the call, in the 120 s before it, and with time reversed."""
    mir = [mirrors(x) for x in sil]
    return (herd_rows(H, sil)[0], herd_rows(H, [m[0] for m in mir])[0],
            herd_rows([h["back"] for h in H], [m[1] for m in mir])[0])


def without_heaviest(rows):
    d = rows[:, 0].astype(int)
    return extra(rows[d != np.bincount(d).argmax()])


def study(H, T, days, kind, metres, rng, force=1.0, times=None):
    """One made-up study. Half of the calls work: the herd comes 2 x metres nearer within 120 s, evenly."""
    fake = invent(H, days, kind, rng, force)
    sil = [fake_silence(f, h) for f, h in zip(fake, H)]
    rows, before, back = three(H, sil)
    works = {}
    for r in rows:
        works[(int(r[0]), int(r[1]), int(r[2]))] = 2 * rng.integers(2)
        r[3] += metres * works[(int(r[0]), int(r[1]), int(r[2]))]
    out = [extra(rows), flip(rows, len(H), rng, 1000), len(rows), np.nan, np.nan, np.nan, np.nan,
           extra(before), extra(back), without_heaviest(rows)]
    if T is not None:
        voice = []
        for f, t, day in zip(fake, T, days):
            first, _ = V.voices(f, t["n"], t["m"])
            _, recent = V.voices(sorted(f + day["C"]), t["n"], t["m"])
            voice.append((first, recent))
        fw = pair_rows(T, voice, plant=times, rng=rng)
        for r in fw:                                 # the act is reached when the walk so far plus the pull makes 10 m
            if metres and T[int(r[0])]["best"][int(r[5])] + 2 * metres * rng_half(works, r, rng) >= V.COME:
                r[2] = 1
        out[3:7] = [V.ratio(fw), V.flip(V.total(fw, len(H)), rng), len(fw), fw[:, 3].sum()]
    return out


def rng_half(works, r, rng):
    key = (int(r[0]), int(r[1] // 100000), int(r[1] % 100000))
    if key not in works:
        works[key] = 2 * rng.integers(2)
    return works[key] / 2


def table(H, T, days, calls, sil, made_up):
    """Every planned row: name -> (value, calls or pairs)."""
    rows, before, back = three(H, sil)
    out = {"HERD after the call, m in 120 s": (extra(rows), len(rows)),
           "HERD without the date with most calls": (without_heaviest(rows), len(rows)),
           "herd in the 120 s before the call": (extra(before), len(before)),
           "herd with time run backwards": (extra(back), len(back))}
    for k in (60, 180, 240, 300, "caller"):
        q = herd_rows(H, sil, [h["more"][k] for h in H])[0]
        out["the caller's own way to the herd, m in 120 s" if k == "caller" else f"herd after the call, m in {k} s"] = (extra(q), len(q))
    far = rows[:, 5] >= 30
    out["herd, caller 30 m or more from its middle"] = (extra(rows[far]), int(far.sum()))
    out["herd, caller nearer than 30 m"] = (extra(rows[~far]), int((~far).sum()))
    raw = []
    for d, h in enumerate(H):
        first, loud, later = sil[d]
        q = ~loud[h["t"]] & ~later[h["t"]]
        raw += [h["y"][c] - h["y"][q & (h["i"] == h["i"][c])].mean() for c in rows[rows[:, 0] == d][:, 6].astype(int)]
    out["herd, state not matched (same goat and date only)"] = (float(np.mean(raw)) if raw else np.nan, len(raw))
    voice = []
    for f, t, day in zip(calls, T, days):
        first, recent = V.voices(f, t["n"], t["m"])
        if made_up:
            _, recent = V.voices(sorted(f + day["C"]), t["n"], t["m"])
        voice.append((first, recent))
    for nm, kw in (("PAIR (T-2629), ratio, caller's walk matched all through", {}), ("pair, caller's walk matched only before the call", {"during": False}),
                   ("pair, the 120 s before the call", {"mirror": True})):
        q = pair_rows(T, voice, **kw)
        out[nm] = (V.ratio(q), len(q))
    return out, rows


def above(x, null):
    """Share of made-up studies without a link that show at least x."""
    null = null[~np.isnan(null)]
    return (1 + (null >= x - 1e-9).sum()) / (1 + len(null))


def decide(x, null):
    """The planned rule. x and each row of null: the numbers returned by study()."""
    n0 = null[:, 0]
    lo, hi = x[0] - np.percentile(n0, 97.5), x[0] - np.percentile(n0, 2.5)
    r = {"extra": x[0] - np.median(n0), "lo": lo, "hi": hi, "p": above(x[0], n0),
         "p_diff": above(x[0] - x[7], null[:, 0] - null[:, 7]), "p_rest": above(x[9], null[:, 9])}
    yes = r["p"] <= .05 and r["p_diff"] <= .05 and r["p_rest"] <= .10
    r["says"] = "yes" if yes else "no" if hi < STOP else "undecided"
    return r


def main():
    mode = sys.argv[1] if sys.argv[1].startswith("--") else "score"
    days = load(sys.argv[-1])
    H, T = prepare(days)
    rng = np.random.default_rng(SEED)
    real = [h["real"] for h in H]
    b = hazard(H, real)
    if mode == "--counts":
        print("date   herd's first calls  usable  moments | first calls of an animal, pairs that qualify")
        tot = np.zeros(5, int)
        for h, t, day in zip(H, T, days):
            first, recent = V.voices(day["C"], t["n"], t["m"])
            c, _ = strict(t, first, recent, False)
            r = np.array([h["real"][0].sum(), h["count"], len(h["t"]), first.sum(), c.sum()])
            tot += r
            print(day["date"], *(f"{x:8d}" for x in r))
        print("all  ", *(f"{x:8d}" for x in tot))
        print("log odds of a first call per spread: distance %.2f, widest companion %.2f, caller's walk %.2f, herd's drift %.2f" % tuple(b[1:]))
        pre = np.concatenate([h["z"][h["real"][0][h["i"], h["t"]]] for h in H])
        print("herd towards the caller in the 120 s before the call: mean %.1f m, middle %.1f m; caller to the middle: %.0f m (middle)"
              % (pre[:, 6].mean(), np.median(pre[:, 6]), np.median(pre[:, 3])))
        print("\nstate before the call, in spreads: all silent moments of that animal and day | the ten nearest")
        bal = []
        for d, (case, q, v, yy, f) in enumerate(fit(H, real)):
            for c in np.flatnonzero(case):
                pool = np.flatnonzero(q & (H[d]["i"] == H[d]["i"][c]))
                if len(pool) >= MINPOOL:
                    near = pool[np.argpartition((((v[pool] - v[c]) * WEIGHT) ** 2).sum(1), K)[:K]]
                    bal.append((v[c] - v[pool].mean(0), v[c] - v[near].mean(0)))
        for k, nm in enumerate(NAMES):
            print(f"  {nm:40s} {np.mean([x[0][k] for x in bal]):6.2f} {np.mean([x[1][k] for x in bal]):6.2f}")
        return
    if mode == "--made-up":
        n = int(sys.argv[2]) if sys.argv[2].isdigit() else 400
        null = np.array([study(H, T, days, "state", 0, np.random.default_rng([SEED, 9, k])) for k in range(NULL)], float)
        print(f"Tracks are real, every call time is made up. {NULL} studies without a link set the limits, {n} new ones fill each row.")
        print("without a link, middle and middle 95%:", *(f"{nm} {np.nanmedian(null[:, c]):.2f} ({np.nanpercentile(null[:, c], 2.5):.2f} to {np.nanpercentile(null[:, c], 97.5):.2f})"
              for nm, c in (("herd, m", 0), ("before", 7), ("backwards", 8), ("pair ratio", 3))))
        print("calls follow       mean pull m | herd: calls  extra m  p<.05  p<.05 by dates   YES    NO  undecided | backwards m | pair: ratio  p<.05  p<.05 by dates", flush=True)
        for kind, metres, force in (("state", 0, 1), ("any time", 0, 1), ("herd settles", 0, 2), ("herd settles", 0, 4), ("herd turns", 0, .1),
                                    ("herd turns", 0, .3), ("herd turns", 0, 1),
                                    ("state", 2.5, 1), ("state", 5, 1), ("state", 7.5, 1), ("state", 10, 1), ("state", 15, 1)):
            r = np.array([study(H, T, days, kind, metres, np.random.default_rng([SEED, k]), force) for k in range(n)], float)
            say = [decide(x, null)["says"] for x in r]
            print(f"{kind:13s} {force if kind.startswith('herd') else '':>4} {metres:6.1f} | {r[:, 2].mean():6.1f} {np.nanmedian(r[:, 0]):8.2f} "
                  f"{np.mean([above(x[0], null[:, 0]) <= .05 for x in r]):7.1%} {(r[:, 1] <= .05).mean():7.1%}       "
                  f"{say.count('yes') / n:7.1%} {say.count('no') / n:6.1%} {say.count('undecided') / n:7.1%}  | {np.nanmedian(r[:, 8]):6.2f}"
                  f"   | {np.nanmedian(r[:, 3]):6.2f} {np.mean([above(x[3], null[:, 3]) <= .05 for x in r]):7.1%} {(r[:, 4] <= .05).mean():7.1%}", flush=True)
        print("\npair measure, each pair made more likely to come, as in T-2629 (half of the calls work, twice as strongly)")
        for times in (1.5, 2.0):
            r = np.array([study(H, T, days, "state", 0, np.random.default_rng([SEED, k]), 1, times) for k in range(n)], float)
            print(f"  {times} times: ratio {np.nanmedian(r[:, 3]):.2f}, noticed in {np.mean([above(x[3], null[:, 3]) <= .05 for x in r]):.1%}, by dates {(r[:, 4] <= .05).mean():.1%}", flush=True)
        print("\nherd measure with fewer or more calls, no link: spread of the extra metres, and the pull seen in 80% of studies")
        keep = [h["count"] for h in H]
        for share in (.25, .5, 1, 2):
            for h, c in zip(H, keep):
                h["count"] = max(1, int(round(c * share)))
            r = np.array([study(H, None, [{**d, "C": d["C"] * 1} for d in days], "state", 0, np.random.default_rng([SEED, 5, k])) for k in range(n)], float)
            sd = np.nanstd(r[:, 0])
            print(f"  {r[:, 2].mean():5.1f} calls: spread {sd:.2f} m, about {sd * np.sqrt(r[:, 2].mean()):.0f} m a call; pull needed {2.49 * sd:.1f} m", flush=True)
        return

    fake = None
    if mode == "--rehearse":
        fake = invent(H, days, "state", rng)
        print("REHEARSAL: every call time below is made up\n")
    calls = fake or [d["C"] for d in days]
    sil = [fake_silence(f, h) for f, h in zip(fake, H)] if fake else real
    got, rows = table(H, T, days, calls, sil, bool(fake))
    null = []
    for k in range(NULL):
        g = np.random.default_rng([SEED, 9, k])
        f = invent(H, days, "state", g)
        null.append(table(H, T, days, f, [fake_silence(x, h) for x, h in zip(f, H)], True)[0])
    print(f"{'':58s} calls   seen | without a link: middle (middle 95%) | share of {NULL} made-up studies at least as high")
    for nm, (x, n) in got.items():
        u = np.array([q[nm][0] for q in null], float)
        print(f"{nm:58s} {n:5d} {x:6.2f} | {np.nanmedian(u):6.2f} ({np.nanpercentile(u, 2.5):.2f} to {np.nanpercentile(u, 97.5):.2f}) | {above(x, u):.4f}")
    a, b, c = "HERD after the call, m in 120 s", "herd in the 120 s before the call", "HERD without the date with most calls"
    x = np.array([got[a][0], 0, 0, 0, 0, 0, 0, got[b][0], 0, got[c][0]])
    u = np.array([[q[a][0], 0, 0, 0, 0, 0, 0, q[b][0], 0, q[c][0]] for q in null], float)
    r = decide(x, u)
    print(f"\nextra beyond no link {r['extra']:.1f} m (95% range {r['lo']:.1f} to {r['hi']:.1f}); p {r['p']:.4f}; after minus before p {r['p_diff']:.4f}; "
          f"without the heaviest date p {r['p_rest']:.4f}; signs of whole dates p {flip(rows, len(H), rng):.4f}")
    print("PLANNED ANSWER:", r["says"])
    print("\ndate   calls  metres come  expected  extra a call")
    for d, h in enumerate(H):
        q = rows[rows[:, 0] == d]
        if len(q):
            print(f"{h['date']}  {len(q):4d} {q[:, 3].mean():10.1f} {q[:, 4].mean():9.1f} {extra(q):9.1f}")


if __name__ == "__main__":
    main()
