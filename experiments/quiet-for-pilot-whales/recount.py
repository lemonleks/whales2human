"""Second reader's recount for T-2769, written from plan.md before quiet.py, after.py or check.py were opened.

python3 -I recount.py folder_with_the_csv_files 100      (100 = made-up worlds a row in part 7; one or two minutes)
Needs NumPy. Pieces are 5 minutes. Everything is counted at the Hatteras recorder (column HAT).
Parts 1 and 2 repeat the plan. Parts 3 to 7 test the reasons given afterwards for withdrawing the planned answer; they were chosen by the reviewer after the score.
"""
import csv, sys
from datetime import datetime
import numpy as np

DAY, HOUR = 288, 12
GAP, LONGEST = 15, 72                    # 75 minutes; a visit lasts less than 72 pieces
T = sys.argv[1]
rng = np.random.default_rng(2769)


def column(name, site="HAT"):
    with open(f"{T}/{name}_5minBin.csv", newline="") as f:
        r = csv.reader(f)
        k = next(r).index(site)
        return np.array([float(row[k]) if row[k] not in ("", "NaN", "nan") else np.nan for row in r])


beaked, pilot, dolphin = column("Cuvier"), column("ShortFinnedPilotWhale"), column("ShortBeakedCommonDolphin")
risso = np.nan_to_num(column("RissoGg1")) + np.nan_to_num(column("RissoGg2"))
N = len(beaked)
start = datetime(2016, 5, 1)
rec = ~np.isnan(beaked)
B, P, D = np.nan_to_num(beaked) > 0, np.nan_to_num(pilot) > 0, np.nan_to_num(dolphin) > 0
R = risso > 0


def deployments():
    """number of the deployment for every piece, -1 where nothing was recorded for an hour or more"""
    out, n, i = np.full(N, -1), -1, 0
    cut = int((datetime(2018, 12, 14, 14, 40) - start).total_seconds() // 300)
    last = None
    for i in np.flatnonzero(rec):
        if last is None or i - last > HOUR or (last < cut <= i):
            n += 1
            first = i
        else:
            out[last:i] = n
        out[i] = n
        last = i
    return out


DEP = deployments()


class World:
    """the recorder's record, forward or with time turned round"""

    def __init__(s, back=False):
        f = (lambda a: a[::-1].copy()) if back else (lambda a: a)
        s.back, s.B, s.P, s.D, s.rec, s.dep = back, f(B), f(P), f(D), f(rec), f(DEP)
        s.clean = s.rec & ~s.P & ~s.D & ~f(R)
        s.cb, s.cr, s.cp = (np.r_[0, np.cumsum(a)] for a in (s.B, s.rec, s.P))
        s.cpd = np.r_[0, np.cumsum(s.P | s.D)]
        s.cc = np.r_[0, np.cumsum(s.clean)]
        s.cbc = np.r_[0, np.cumsum(s.clean & s.B)]

    def hour_class(s, a):
        """class of the hour that starts at a: 0 none, 1 up to half, 2 more than half, -9 not recorded"""
        b, r = s.cb[a + HOUR] - s.cb[a], s.cr[a + HOUR] - s.cr[a]
        c = np.where(b == 0, 0, np.where(b <= r / 2, 1, 2))
        return np.where(r >= 9, c, -9)


def visits(own, other=None):
    """first and last piece of every visit that the plan keeps"""
    out = []
    for d in range(DEP.max() + 1):
        i = np.flatnonzero(own & (DEP == d))
        if not len(i):
            continue
        for g in np.split(i, np.flatnonzero(np.diff(i) > GAP) + 1):
            if len(g) < 2 or g[-1] - g[0] >= LONGEST:
                continue
            if other is not None and other[max(g[0] - GAP, 0):g[-1] + GAP + 1].any():
                continue
            out.append((g[0], g[-1], len(g)))
    return np.array(out)


def score(w, v, dolphins=False, apart=(2, 30), any_time=False):
    """share after each visit and what is expected; NaN if the visit is not scored"""
    n = len(v)
    got, want = np.full(n, np.nan), np.full(n, np.nan)
    days = np.r_[-np.arange(apart[0], apart[1] + 1), np.arange(apart[0], apart[1] + 1)]
    off = (days[:, None] * DAY + 2 * np.arange(-12, 13)[None]).ravel()
    dayno = np.repeat(days, 25)
    near = w.cpd if dolphins else w.cp
    for j, (a, z) in enumerate(v):
        if a < 24 or z + 16 > N:
            continue
        k1, k2 = w.hour_class(a - 24), w.hour_class(a - 12)
        if k1 < 0 or k2 < 0 or k1 + k2 == 0:
            continue
        c = w.cc[z + 16] - w.cc[z + 4]
        if c < 6 or w.dep[z + 15] != w.dep[a]:
            continue
        s = a + off
        e = s + (z - a)
        ok = (s >= 24) & (e + 16 <= N)
        s, e, dn = s[ok], e[ok], dayno[ok]
        ok = (w.dep[s - 24] == w.dep[a]) & (w.dep[e + 15] == w.dep[a])
        if not any_time:
            ok &= near[e + GAP + 1] == near[s - GAP]
        cc = w.cc[e + 16] - w.cc[e + 4]
        c1, c2 = w.hour_class(s - 24), w.hour_class(s - 12)
        ok &= (cc >= 6) & (c1 >= 0) & (c2 >= 0)
        use = ok & (c1 == k1) & (c2 == k2)
        if len(set(dn[use])) < 5:
            use = ok & (c2 == k2) & (c1 + c2 > 0)
            if len(set(dn[use])) < 5:
                continue
        got[j] = (w.cbc[z + 16] - w.cbc[z + 4]) / c
        want[j] = ((w.cbc[e + 16] - w.cbc[e + 4])[use] / cc[use]).mean()
    return got, want


def turned(v):
    return np.c_[N - 1 - v[:, 1], N - 1 - v[:, 0]]


def missing(g, e, w=None):
    ok = ~np.isnan(g)
    w = np.ones(len(g)) if w is None else w
    return 1 - (g * w)[ok].sum() / (e * w)[ok].sum()


WEEKS = 160


def weeks(v):
    return np.array([(a // DAY + 6) // 7 for a, *_ in v])       # 1 May 2016 is a Sunday, weeks start on Monday


def draws(parts, rounds=4000, stretch=1.25):
    """parts: list of (visit weeks, got, expected, weight); returns results and drawn results"""
    G, E = [], []
    for wk, g, e, w in parts:
        ok = ~np.isnan(g)
        G.append(np.bincount(wk[ok], (g * w)[ok], WEEKS))
        E.append(np.bincount(wk[ok], (e * w)[ok], WEEKS))
    G, E = np.array(G), np.array(E)
    pool = np.flatnonzero(E.sum(0) > 0)
    c = np.array([np.bincount(rng.choice(pool, len(pool)), minlength=WEEKS) for _ in range(rounds)])
    real = 1 - G.sum(1) / E.sum(1)
    with np.errstate(all="ignore"):
        d = 1 - (c @ G.T) / (c @ E.T)
    return real, real + stretch * (d - real)


def show(name, real, d):
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    print(f"  {name:52s} {real:+.3f} ({lo:+.3f} to {hi:+.3f}); 5% point {np.nanpercentile(d, 5):+.3f}")


F, M = World(), World(True)
pv, dv = visits(P), visits(D, P)
pw, dw = weeks(pv), weeks(dv)
one = np.ones(len(pv))
print("1. Counts from the plan's text")
print(f"  pilot whale visits kept {len(pv)}, common dolphin visits kept {len(dv)}, deployments {DEP.max() + 1}")
res = {}
for name, v, dol in (("pilot whales", pv, False), ("common dolphins", dv, True)):
    for side, w, vv in (("after", F, v[:, :2]), ("mirror", M, turned(v))):
        g, e = score(w, vv, dol)
        res[name, side] = g, e
        print(f"  {name:16s}{side:7s} scored {int((~np.isnan(g)).sum()):4d}  heard {np.nanmean(g):.3f}  expected {np.nanmean(e):.3f}  missing {missing(g, e):+.3f}")

pg, pe = res["pilot whales", "after"]
mg, me = res["pilot whales", "mirror"]
dg, de = res["common dolphins", "after"]
ng, ne = res["common dolphins", "mirror"]


def alike(gp, gd):
    """weights b/(a+b) and a/(a+b) in 3 classes of length by 4 of loudness, cut on the scored pilot whale visits"""
    def loud(v, x):
        c = np.r_[0, np.cumsum(np.nan_to_num(x))]
        return (c[v[:, 1] + 1] - c[v[:, 0]]) / v[:, 2]
    op, od = ~np.isnan(gp), ~np.isnan(gd)
    lp, ld = pv[:, 1] - pv[:, 0], dv[:, 1] - dv[:, 0]
    qp, qd = loud(pv, pilot), loud(dv, dolphin)
    cl, cq = np.quantile(lp[op], [1 / 3, 2 / 3]), np.quantile(qp[op], [.25, .5, .75])
    kp = np.searchsorted(cl, lp, "right") * 4 + np.searchsorted(cq, qp, "right")
    kd = np.searchsorted(cl, ld, "right") * 4 + np.searchsorted(cq, qd, "right")
    a, b = np.bincount(kp[op], minlength=12), np.bincount(kd[od], minlength=12)
    t = np.maximum(a + b, 1)
    return (b / t)[kp], (a / t)[kd]


wa, wb = alike(pg, dg)
ma, mb = alike(mg, ng)
print("2. The planned comparison, own weekly draws, stretched by 1.25")
real, d = draws([(pw, pg, pe, one), (pw, mg, me, one), (pw, pg, pe, wa), (dw, dg, de, wb), (pw, mg, me, ma), (dw, ng, ne, mb)])
show("pilot whales, after", real[0], d[:, 0])
show("pilot whales, mirror", real[1], d[:, 1])
show("pilot whales, after minus mirror", real[0] - real[1], d[:, 0] - d[:, 1])
show("pilot whales, after, alike", real[2], d[:, 2])
show("common dolphins, after, alike", real[3], d[:, 3])
show("alike, pilot whales minus dolphins", real[2] - real[3], d[:, 2] - d[:, 3])
show("common dolphins, mirror, alike", real[5], d[:, 5])
show("dolphins, after minus mirror, alike", real[3] - real[5], d[:, 3] - d[:, 5])
dp = DEP[pv[:, 0]]
print("  without one deployment:", " ".join(f"{missing(np.where(dp == k, np.nan, pg), pe):+.3f}" for k in range(DEP.max() + 1)))

print("3. The withdrawal check: visits pretended some days off")
cp = np.r_[0, np.cumsum(P)]
SH = [s * DAY for s in (-3, -2, -1, 1, 2, 3)]
allg, alle, allw, touch, mir_g, mir_e = [], [], [], [], [], []
for s in SH:
    v = pv[:, :2] + s
    ok = (v[:, 0] >= 40) & (v[:, 1] + 40 < N)
    ok &= DEP[np.clip(v[:, 0], 0, N - 1)] == dp
    v = np.where(ok[:, None], v, 0)
    g, e = score(F, v)
    gm, em = score(M, turned(v))
    g, gm = np.where(ok, g, np.nan), np.where(ok, gm, np.nan)
    a, z = v[:, 0], v[:, 1]
    # real pilot whale clicks from 75 min before the pretended start to 75 min after the pretended end
    t = cp[np.minimum(z + GAP + 1, N)] - cp[np.maximum(a - GAP, 0)] > 0
    allg.append(g); alle.append(e); allw.append(pw); touch.append(t); mir_g.append(gm); mir_e.append(em)
    print(f"  {s // DAY:+d} days: scored {int((~np.isnan(g)).sum())}, missing {missing(g, e):+.3f}, mirror {missing(gm, em):+.3f}; "
          f"with real pilot whales inside 75 min: {t[~np.isnan(g)].mean():.2f}")
g, e, w, t = map(np.concatenate, (allg, alle, allw, touch))
gm, em = np.concatenate(mir_g), np.concatenate(mir_e)
o = np.ones(len(g))
clean, dirty = np.where(t, np.nan, g), np.where(t, g, np.nan)
real, d = draws([(pw, pg, pe, one), (w, g, e, o), (w, clean, e, o), (w, dirty, e, o), (w, gm, em, o), (w, np.where(t, np.nan, gm), em, o)])
show("real visits", real[0], d[:, 0])
show("six shifts together", real[1], d[:, 1])
show("real minus shifted", real[0] - real[1], d[:, 0] - d[:, 1])
print(f"  scored shifted visits {int((~np.isnan(g)).sum())}: free of real pilot whales {int((~np.isnan(clean)).sum())}, not free {int((~np.isnan(dirty)).sum())}")
show("shifted, free of real pilot whales within 75 min", real[2], d[:, 2])
show("shifted, real pilot whales within 75 min", real[3], d[:, 3])
show("real minus shifted and free", real[0] - real[2], d[:, 0] - d[:, 2])
show("shifted mirror", real[4], d[:, 4])
show("shifted mirror, free", real[5], d[:, 5])
print("  a shifted visit that is free meets the same condition as its comparison times")

print("4. Comparison times with or without pilot whales")
g, e = score(F, pv[:, :2], any_time=True)
gm, em = score(M, turned(pv), any_time=True)
real, d = draws([(pw, g, e, one), (pw, gm, em, one)])
show("after", real[0], d[:, 0]); show("mirror", real[1], d[:, 1]); show("after minus mirror", real[0] - real[1], d[:, 0] - d[:, 1])

print("5. Is the free shifted group just a different sort of visit? Real loss of the same visits, and wider free margins")
free_n = np.array([~np.isnan(np.where(tt, np.nan, gg)) for gg, tt in zip(allg, touch)]).sum(0).astype(float)
real, d = draws([(pw, pg, pe, free_n), (w, clean, np.concatenate(alle), o)])
show("real visits, weighted by their number of free shifts", real[0], d[:, 0])
show("the free shifts themselves", real[1], d[:, 1])
show("difference", real[0] - real[1], d[:, 0] - d[:, 1])
es = np.concatenate(alle)
for m in (15, 36, 72):
    f = []
    for s in SH:
        a, z = np.clip(pv[:, 0] + s, 0, N - 1), np.clip(pv[:, 1] + s, 0, N - 1)
        f.append(cp[np.minimum(z + m + 1, N)] - cp[np.maximum(a - m, 0)] > 0)
    f = np.concatenate(f)
    for lab, x in (("free", np.where(f, np.nan, g_all := np.concatenate(allg))), ("not free", np.where(f, g_all, np.nan))):
        real, d = draws([(w, x, es, o)])
        show(f"no real pilot whale within {m * 5 / 60:.2g} h: {lab}, {int((~np.isnan(x)).sum())} visits", real[0], d[:, 0])

print("6. Unconditional: share of clean pieces with beaked whales, usual = same clock time 2 to 30 days off, pilot-free (75 min) or any")
days = np.r_[-np.arange(2, 31), np.arange(2, 31)] * DAY
pfree = F.clean & (cp[np.minimum(np.arange(N) + 16, N)] - cp[np.maximum(np.arange(N) - 15, 0)] == 0)
U = {}
for nm, okp in (("any", F.clean), ("pilot-free", pfree)):
    s_, n_ = np.zeros(N), np.zeros(N)
    for k in days:
        i = np.arange(max(0, -k), min(N, N - k))
        i = i[(DEP[i] == DEP[i + k]) & okp[i + k]]
        s_[i] += B[i + k]; n_[i] += 1
    U[nm] = np.where(n_ >= 5, s_ / np.maximum(n_, 1), np.nan)
for nm in U:
    for side in ("before", "after"):
        G_, E_ = np.zeros(len(pv)), np.zeros(len(pv))
        for j, (a, z, _) in enumerate(pv):
            i = np.arange(z + 4, z + 16) if side == "after" else np.arange(a - 15, a - 3)
            i = i[(i >= 0) & (i < N)]
            i = i[F.clean[i] & (DEP[i] == DEP[a]) & ~np.isnan(U[nm][i])]
            G_[j], E_[j] = B[i].sum(), U[nm][i].sum()
        real, d = draws([(pw, G_, E_, one)])
        show(f"usual {nm}, 15 to 75 min {side}", real[0], d[:, 0])

print("6b. After against before, each against its usual (check 5 of the author), with either usual")
for nm in U:
    X = []
    for side in ("after", "before"):
        G_, E_ = np.zeros(len(pv)), np.zeros(len(pv))
        for j, (a, z, _) in enumerate(pv):
            i = np.arange(z + 4, z + 16) if side == "after" else np.arange(a - 15, a - 3)
            i = i[(i >= 0) & (i < N)]
            i = i[F.clean[i] & (DEP[i] == DEP[a]) & ~np.isnan(U[nm][i])]
            G_[j], E_[j] = B[i].sum(), U[nm][i].sum()
        X.append((pw, G_, E_, one))
    real, d = draws(X, stretch=1)
    r0, dd = 1 - (1 - real[0]) / (1 - real[1]), 1 - (1 - d[:, 0]) / (1 - d[:, 1])
    show(f"usual {nm}: after against before", r0, r0 + 1.25 * (dd - r0))

print("6c. Pretended visits on real pilot whales: where are the real clicks, against the scored hour (pieces 4 to 15 after the pretended end)?")
v6 = np.concatenate([np.clip(pv[:, :2] + s, 0, N - 1) for s in SH])
z = v6[:, 1]
cnt = lambda lo, hi: cp[np.clip(hi, 0, N)] - cp[np.clip(lo, 0, N)] > 0
earlier, during, later = cnt(z - 14, z + 4), cnt(z + 4, z + 16), cnt(z + 16, z + 34)
for lab, k in (("none from 90 min before to 90 min after the hour", ~earlier & ~during & ~later), ("only in the 90 min before the hour", earlier & ~during & ~later),
               ("only in the 90 min after the hour", ~earlier & ~during & later), ("inside the hour", during)):
    x = np.where(k, g_all, np.nan)
    real, d = draws([(w, x, es, o)])
    show(f"{lab}: {int((~np.isnan(x)).sum())} visits", real[0], d[:, 0])

x1, x2 = np.where(earlier & ~during & ~later, g_all, np.nan), np.where(~earlier & ~during & later, g_all, np.nan)
real, d = draws([(w, x1, es, o), (w, x2, es, o)])
show("clicks only before the hour minus clicks only after it", real[0] - real[1], d[:, 0] - d[:, 1])
if len(sys.argv) > 2:
    n = int(sys.argv[2])
    print(f"7. The shift check in {n} made-up worlds a row: visitor tables moved together by 14 to 1,081 days, then a share of pilot")
    print("   whale visits silence beaked whales from the first click to 75 min after the last. Nothing else links the two.")
    B0, P0, D0, R0 = B.copy(), P.copy(), D.copy(), R.copy()
    print("   'every visit': the same share of all pilot whale visits falls silent, also the single pieces and those of 6 hours or more")
    for share, every in ((0, False), (.25, False), (.35, False), (.25, True), (.35, True)):
        out = []
        for _ in range(n):
            k = int(rng.integers(14, 1082)) * DAY
            P, D, R = (np.roll(x, k) & rec for x in (P0, D0, R0))
            B = B0.copy()
            v = visits(P)[:, :2]
            hit = v
            if every:
                i = np.flatnonzero(P)
                c = np.flatnonzero(np.diff(i) > GAP)
                hit = np.c_[i[np.r_[0, c + 1]], i[np.r_[c, len(i) - 1]]]
            for a, z in hit[rng.random(len(hit)) < share]:
                B[a:z + 16] = False
            F = World()
            cp = np.r_[0, np.cumsum(P)]
            r = missing(*score(F, v))
            sg, se, st = [], [], []
            for s in SH:
                q = v + s
                q = q[(q[:, 0] >= 40) & (q[:, 1] + 40 < N)]
                x, y = score(F, q)
                sg.append(x); se.append(y); st.append(cp[q[:, 1] + 16] - cp[q[:, 0] - 15] > 0)
            x, y, tt = map(np.concatenate, (sg, se, st))
            out.append((r, missing(x, y), missing(np.where(tt, np.nan, x), y), missing(np.where(tt, x, np.nan), y)))
        q = np.array(out)
        print(f"  {share:.0%} of {'every visit' if every else 'kept visits'} silence: real visits {q[:, 0].mean():+.3f} sd {q[:, 0].std():.3f} | six shifts {q[:, 1].mean():+.3f} sd {q[:, 1].std():.3f}"
              f" | shifts free of pilot whales {q[:, 2].mean():+.3f} sd {q[:, 2].std():.3f} | shifts on real pilot whales {q[:, 3].mean():+.3f} sd {q[:, 3].std():.3f}")
