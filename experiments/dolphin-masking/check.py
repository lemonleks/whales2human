"""Second count of the dolphin-masking study, written by a reviewer from plan.md alone.

python3 -I check.py folder_with_the_csv_files

Reading of the plan where it leaves room: 'nearest 10 days' takes the earlier day first when two
are equally near; a visit's range week is the 7-day block (from 1 May 2016) of its first piece.
Parts A and B follow the plan. Part D holds the reviewer's own attacks, chosen after the score.
"""
import sys
from collections import defaultdict
import numpy as np

SITES = "HZ OC NC BC WC NFC HAT GS BP BS JAX".split()
KINDS = ["ShortBeakedCommonDolphin", "RissoGg1", "RissoGg2", "ShortFinnedPilotWhale"]
DAY = 288
folder = sys.argv[1]


def table(name):
    out = []
    with open(f"{folder}/{name}_5minBin.csv") as f:
        assert len(next(f).rstrip("\n").split(",")) == 12
        for line in f:
            out.append([float(x) if x.strip() not in ("", "NaN", "nan") else np.nan
                        for x in line.rstrip("\n").split(",")[1:]])
    return np.array(out, dtype=np.float32)


sperm = table("SpermWhale")
sep = [table(k) for k in KINDS]
ok = np.isfinite(sperm)
for t in sep:
    ok &= np.isfinite(t)
dol = np.nansum(sep, axis=0)
N = len(sperm)
whale = np.where(ok, sperm > 0, False)

found = left_rec = left_long = left_days = 0
V = []          # one dict per scored visit
for s in range(11):
    d, w, k = dol[:, s], whale[:, s].astype(np.float32), ok[:, s]
    at = np.flatnonzero(d > 0)
    cut = np.flatnonzero(np.diff(at) > 12)
    starts = np.r_[at[0], at[cut + 1]]
    ends = np.r_[at[cut], at[-1]]
    cumd = np.r_[0, np.cumsum(d > 0)]
    cumk = np.r_[0, np.cumsum(~k)]
    for a, b in zip(starts, ends):
        found += 1
        lo, hi = a - 12, b + 12
        if lo < 0 or hi >= N or cumk[hi + 1] - cumk[lo]:
            left_rec += 1
            continue
        if b - a + 1 > 36:
            left_long += 1
            continue
        days = []
        for off in range(1, 31):
            for sgn in (-1, 1):
                l, h = lo + sgn * off * DAY, hi + sgn * off * DAY
                if l < 0 or h >= N or len(days) == 10:
                    continue
                if cumk[h + 1] - cumk[l] == 0 and cumd[h + 1] - cumd[l] == 0:
                    days.append(sgn * off * DAY)
        if len(days) < 3:
            left_days += 1
            continue
        days = np.array(days)
        win = np.arange(lo, hi + 1)
        real = w[win]
        usual = w[win[None, :] + days[:, None]].mean(0)
        dp = np.flatnonzero(d[a:b + 1] > 0) + 12
        V.append(dict(s=s, a=a, b=b, wk=a // (7 * DAY), real=real, usual=usual, dp=dp,
                      cl=d[a:b + 1], n=len(win)))

print("A. counts")
print("visits", found, " not recorded", left_rec, " over 3 h", left_long, " few days", left_days,
      " scored", len(V), " weeks", len({v['wk'] for v in V}))


def parts(v, x):
    n = v["n"]
    bef, aft = x[5:11], x[n - 11:n - 5]            # pieces 2 to 7 out
    first, after = x[n - 12], x[n - 11:].sum()     # piece 1 after, pieces 2 to 12 after
    return bef.mean(), aft.mean(), first, x[n - 11:].sum(), x[:11].sum(), x[11]


R = []
steps = []
for v in V:
    cl = v["cl"][v["dp"] - 12]
    row = [v["wk"], v["s"]]
    for x in (v["real"], v["usual"]):
        bm, am, f, aft, bef, last = parts(v, x)
        e = (bm + am) / 2
        dx = x[v["dp"]]
        L, M, H = cl < 200, (cl >= 200) & (cl < 1000), cl >= 1000
        row += [dx.sum(), e * len(dx), dx[L].sum(), e * L.sum(), dx[M].sum(), e * M.sum(),
                dx[H].sum(), e * H.sum(), f, am, aft, bef, last, bm]
    R.append(row)
    c = v["cl"]
    r = v["real"][12:v["n"] - 12]
    for i in range(len(c) - 1):
        p, q = c[i], c[i + 1]
        if 0 < p < 200 and q >= 1000:
            steps.append((v["wk"], v["s"], 0, r[i], r[i + 1]))
        if p >= 1000 and 0 < q < 200:
            steps.append((v["wk"], v["s"], 1, r[i + 1], r[i]))
R = np.array(R, float)
S = np.array(steps, float)
ncl = np.concatenate([v["cl"][v["dp"] - 12] for v in V])
print("dolphin pieces", len(ncl), " light", (ncl < 200).sum(), " middle", ((ncl >= 200) & (ncl < 1000)).sum(),
      " heavy", (ncl >= 1000).sum(), " with a whale", int(R[:, 2].sum()))
print("steps up", int((S[:, 2] == 0).sum()), " down", int((S[:, 2] == 1).sum()))


def measures(T, st):
    t = T.sum(0)
    r, u = t[2:16], t[16:30]
    q = lambda i, j: 1 - (r[i] / r[j]) / (u[i] / u[j])
    out = [q(0, 1), q(2, 3), q(4, 5), q(6, 7), q(8, 9), q(10, 11), q(12, 13)]
    up, dn = st[st[:, 2] == 0], st[st[:, 2] == 1]
    lt = up[:, 3].mean() + dn[:, 3].mean()
    out.append(1 - (up[:, 4].mean() + dn[:, 4].mean()) / lt)
    return np.array(out)


NAMES = ["loss", "light", "middle", "heavy", "first quiet piece", "after vs before", "last before", "step test"]
rng = np.random.default_rng(2760)
wks = np.arange(157)
byR = [np.flatnonzero(R[:, 0] == k) for k in wks]
byS = [np.flatnonzero(S[:, 0] == k) for k in wks]
print("\nB. main measures, 95% range from 2,000 draws of weeks")


def ranged(mr=None, ms=None, draws=2000):
    mr = np.ones(len(R), bool) if mr is None else mr
    ms = np.ones(len(S), bool) if ms is None else ms
    base = measures(R[mr], S[ms])
    bR = [i[mr[i]] for i in byR]
    bS = [i[ms[i]] for i in byS]
    # week sums make the redraws cheap
    WR = np.array([R[i].sum(0) if len(i) else np.zeros(R.shape[1]) for i in bR])
    WS = np.array([[(S[i, 2] == g).sum() for g in (0, 1)] + [S[i][S[i, 2] == g][:, c].sum()
                   for g in (0, 1) for c in (3, 4)] for i in bS], float)
    dr = []
    for _ in range(draws):
        p = rng.integers(0, 157, 157)
        t = WR[p].sum(0)
        r, u = t[2:16], t[16:30]
        q = lambda i, j: 1 - (r[i] / r[j]) / (u[i] / u[j])
        nu, nd, lu, hu, ld, hd = WS[p].sum(0)
        dr.append([q(0, 1), q(2, 3), q(4, 5), q(6, 7), q(8, 9), q(10, 11), q(12, 13),
                   1 - (hu / nu + hd / nd) / (lu / nu + ld / nd)])
    lo, hi = np.nanpercentile(dr, [2.5, 97.5], axis=0)
    return base, lo, hi, np.array(dr)


base, lo, hi, dr = ranged()
for n, a, b, c in zip(NAMES, base, lo, hi):
    print(f"{n:20s} {a:+.3f}  {b:+.3f} to {c:+.3f}")
half = np.percentile(dr[:, 4] - dr[:, 0] / 2, 97.5)
print(f"first quiet piece minus half the loss, upper end {half:+.3f}")
t = R.sum(0)
print("whale pieces seen, expected by flanks:", int(t[2]), round(t[3]), " usual-day factor", round(t[16] / t[17], 4),
      " expected with it", round(t[3] * t[16] / t[17]))
print("without one recorder:", " ".join(f"{SITES[s]} {measures(R[R[:, 1] != s], S[S[:, 1] != s])[0]:+.3f}" for s in range(11)))
print("share of step tests drawn at or below 0:", round(float((dr[:, 7] <= 0).mean()), 3))
np.savez(sys.argv[2], R=R, S=S) if len(sys.argv) > 2 else None

# ------------------------------------------------------------------ attacks, chosen after the score
print("\nD. attacks")
print("sperm whale cells that are infinite in the file:", int(np.isinf(sperm).sum()))
low = dol[(dol > 0) & ok]
print("smallest listed dolphin counts, 1st, 10th, 25th percentile:", np.percentile(low, [0, 1, 10, 25]).round(1))

print("1. what the step test rests on: whale pieces light, heavy")
for g, n in ((0, "up"), (1, "down")):
    q = S[S[:, 2] == g]
    print(f"   {n}: {int(q[:, 3].sum())} light, {int(q[:, 4].sum())} heavy of {len(q)}")
ch = S[S[:, 3] != S[:, 4]]
print("   pairs in which only one of the two holds a whale:", len(ch), " light only", int((ch[:, 3] > ch[:, 4]).sum()),
      " heavy only", int((ch[:, 3] < ch[:, 4]).sum()))

print("2. gaps inside visits by length, against flanks and usual days")
gap = defaultdict(lambda: np.zeros((157, 4)))
runs = defaultdict(lambda: np.zeros((157, 4)))
for v in V:
    on = v["cl"] > 0
    m = v["n"]
    fr = (v["real"][5:11].sum() + v["real"][m - 11:m - 5].sum()) / 12
    fu = (v["usual"][5:11].sum() + v["usual"][m - 11:m - 5].sum()) / 12
    r, u = v["real"][12:m - 12], v["usual"][12:m - 12]
    i = 0
    while i < len(on):
        j = i
        while j < len(on) and on[j] == on[i]:
            j += 1
        L = j - i
        for p in range(i, j):
            if on[i]:
                key = "alone" if L == 1 else "edge of a run" if p in (i, j - 1) else "middle of a run"
                runs[key][v["wk"]] += [r[p], fr, u[p], fu]
            else:
                key = "1" if L == 1 else "2-3" if L <= 3 else "4-11"
                gap[key][v["wk"]] += [r[p], fr, u[p], fu]
        i = j
miss = lambda t: 1 - (t[..., 0] / t[..., 1]) / (t[..., 2] / t[..., 3])
pk = np.random.default_rng(1).multinomial(157, np.ones(157) / 157, 2000)


def show(name, t):
    lo_, hi_ = np.percentile(miss(pk @ t), [2.5, 97.5])
    print(f"   {name:32s} missing {miss(t.sum(0)):+.3f} ({lo_:+.3f} to {hi_:+.3f})  pieces with a whale {int(t[:, 0].sum())}")


for k in ("1", "2-3", "4-11"):
    show(f"gap of {k} pieces", gap[k])
show("all gaps", sum(gap.values()))
for k in ("alone", "edge of a run", "middle of a run"):
    show("dolphin piece, " + k, runs[k])
g, d_ = sum(gap.values()).sum(0), sum(runs.values()).sum(0)
exp = lambda t: t[1] * t[2] / t[3]
print(f"   all pieces of the visits, dolphin or gap: missing {1 - (g[0] + d_[0]) / (exp(g) + exp(d_)):.3f}"
      "  (the same whichever of the two names wins a piece)")

print("3. visits of a single piece: could the missing whales be whale pieces that got a dolphin name?")
one = [v for v in V if v["n"] == 25]
for top, label in ((1e9, "all"), (200, "under 200 clicks")):
    q = [v for v in one if v["cl"][0] < top]
    side = lambda x: (x[5:11].sum() + x[14:20].sum()) / 12
    r = np.array([[v["real"][12], side(v["real"])] for v in q])
    u = np.array([[v["usual"][12], side(v["usual"])] for v in q])
    # on usual days: share of whale pieces beside a piece with and without a whale
    num = den = nu0 = de0 = 0.0
    for v in q:
        for off in range(1, 31):
            for sg in (-1, 1):
                o = v["a"] + sg * off * DAY
                l, h = o - 12, o + 13
                if l < 0 or h > N:
                    continue
                if not ok[l:h, v["s"]].all() or (dol[l:h, v["s"]] > 0).any():
                    continue
                x = whale[l:h, v["s"]]
                f = (x[5:11].sum() + x[14:20].sum()) / 12
                if x[12]:
                    num += f; den += 1
                else:
                    nu0 += f; de0 += 1
    p1, p0 = num / den, nu0 / de0
    flank, seen_ = r[:, 1].mean(), r[:, 0].mean()
    want = u[:, 0].mean()                 # true whale share if nothing is lost and no name is wrong
    # share m of these visits are whale pieces with a wrong name, the rest are ordinary
    # a share m of these visits are whale pieces with a wrong name (no whale listed in them, whales often beside),
    # the rest are ordinary and lose nothing: listed (1 - m) * want, beside (1 - m) * usual + m * p1
    f0 = u[:, 1].mean()
    lost = 1 - (seen_ / flank) / (want / f0)
    m = lost / (1 + (1 - lost) * (p1 / f0 - 1))
    raised = 1 - m + m * p1 / f0
    m10 = .10 / (p1 / f0 - 1)
    print(f"   {label}: {len(q)} visits, beside/usual {flank / f0:.3f}, loss {lost:.3f}; whale beside a whale piece {p1:.3f},"
          f" beside a piece without {p0:.3f}; wrong names as the whole cause need beside/usual {raised:.3f};"
          f" beside/usual 1.10 would leave room for a loss of {1 - (1 - m10) / 1.10:.3f}")

print("4. where the loss of single-piece visits sits: whale heard in neither, one or both of the two pieces beside it")
tot = np.zeros((2, 3, 2))
for v in one:
    for t, x in ((0, v["real"]),):
        k = int(x[11] + x[13])
        tot[t, k] += [x[12], 1]
    for off in range(1, 31):
        for sg in (-1, 1):
            o = v["a"] + sg * off * DAY
            l, h = o - 12, o + 13
            if l < 0 or h > N or not ok[l:h, v["s"]].all() or (dol[l:h, v["s"]] > 0).any():
                continue
            tot[1, int(whale[o - 1, v["s"]]) + int(whale[o + 1, v["s"]])] += [whale[o, v["s"]], 1]
for k, n in enumerate(("neither", "one", "both")):
    pr, pu = tot[0, k, 0] / tot[0, k, 1], tot[1, k, 0] / tot[1, k, 1]
    print(f"   {n:8s} visits {int(tot[0, k, 1])}, whale {int(tot[0, k, 0])}, expected {pu * tot[0, k, 1]:.0f}  loss {1 - pr / pu:+.3f}")

print("5. pieces further out, all scored visits: real / usual before and after, against pieces 6 to 12 on both sides")
wkB = np.zeros((157, 24, 2))
for v in V:
    m = v["n"]
    for k in range(1, 13):
        wkB[v["wk"], 12 - k] += [v["real"][12 - k], v["usual"][12 - k]]
        wkB[v["wk"], 11 + k] += [v["real"][m - 13 + k], v["usual"][m - 13 + k]]
far = [i for i in range(24) if i <= 6 or i >= 17]


def rel(t, cells):
    return (t[..., cells, 0].sum(-1) / t[..., cells, 1].sum(-1)) / (t[..., far, 0].sum(-1) / t[..., far, 1].sum(-1))


bt = np.einsum("ij,jkl->ikl", pk, wkB)
for name, cells in (("-5 min", [11]), ("-10 and -15 min", [9, 10]), ("+5 min", [12]), ("+10 and +15 min", [13, 14])):
    lo_, hi_ = np.percentile(rel(bt, cells), [2.5, 97.5])
    print(f"   {name:16s} missing {1 - rel(wkB.sum(0), cells):+.3f} ({1 - hi_:+.3f} to {1 - lo_:+.3f})")
