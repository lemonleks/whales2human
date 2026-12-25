"""Checks chosen AFTER the score of masking.py.   python3 -I after.py TABLES"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masking as M

data = M.Data(sys.argv[1])
rng = np.random.default_rng(5)
usual, got = data.usual(data.first)
keep = got >= M.LEAST
real = data.window(data.first)
seen = real > 0
c, size, span = data.clicks, data.size, data.span[None, :]
week = data.first % data.bins // (7 * M.DAY)
KINDS = ["common", "Risso 1", "Risso 2", "pilot"]
cell = np.minimum(data.first[:, None] + data.span, len(data.dose) - 1)
kinds = np.array([np.where(data.inside, k[cell], 0) for k in data.kinds])


def ranged(parts, f, draws=1000):
    """parts: per-visit sums; weeks drawn again"""
    w = [np.bincount(week, weights=np.asarray(p, float), minlength=157) for p in parts]
    pick = rng.multinomial(157, np.ones(157) / 157, draws)
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(f(*[pick @ x for x in w]), [2.5, 97.5])
    return f"{f(*[x.sum() for x in w]):+.3f} ({lo:+.3f} to {hi:+.3f})"


def side(m):
    n = size[:, None]
    near = ((span >= -7) & (span <= -2)) | ((span >= n + 1) & (span <= n + 6))
    return (m * near).sum(1) / 12


def loss(which, visits=None, m=seen):
    ok = keep if visits is None else keep & visits
    w = which.sum(1) * ok
    p = [(m * which).sum(1) * ok, side(m) * w, (usual * which).sum(1) * ok, side(usual) * w]
    return ranged(p, lambda a, b, u, v: 1 - a / b * v / u) + f"   pieces {int(w.sum())}, with whale {int(p[0].sum())}"


d = c > 0
print("1. Loss by dolphin clicks, finer")
for lo, hi in ((1, 75), (75, 125), (125, 200), (200, 500), (500, 1000), (1000, 3000), (3000, 10000), (10000, 1e9)):
    print(f"  {lo:6.0f} to {hi:6.0f}   {loss((c >= lo) & (c < hi))}")

print("2. Loss by dolphin kind (pieces with that name alone, and with two or more dolphin names)")
names = (kinds > 0).sum(0)
for i, k in enumerate(KINDS):
    print(f"  {k:12s} {loss((kinds[i] > 0) & (names == 1))}")
print(f"  {'two or more':12s} {loss(names >= 2)}")

print("3. Loss by length of the visit")
for lo, hi in ((1, 1), (2, 3), (4, 12), (13, 36)):
    print(f"  {lo:2d} to {hi:2d} pieces {loss(d, (size >= lo) & (size <= hi))}")

print("4. Quiet pieces inside a visit, between dolphin pieces")
inner = (span >= 0) & (span < size[:, None]) & ~d
print("  all          ", loss(inner))

print("5. Loss by place in the visit (visits of 4 pieces and more)")
order = np.cumsum(d, 1) * d
rest = order.max(1)[:, None] - order + 1
for k in (1, 2, 3):
    print(f"  dolphin piece {k} from the start {loss(d & (order == k), size > 3)}")
for k in (3, 2, 1):
    print(f"  dolphin piece {k} from the end   {loss(d & (rest == k), size > 3)}")

print("6. Step test with other limits, and by recorder left out")
for a, b in ((200, 1000), (100, 1000), (200, 2000), (300, 1000), (200, 500), (500, 1000)):
    x, y = c[:, :-1], c[:, 1:]
    s, t = seen[:, :-1], seen[:, 1:]
    up, dn = (x > 0) & (x < a) & (y >= b) & keep[:, None], (x >= b) & (y > 0) & (y < a) & keep[:, None]
    p = [(t & up).sum(1), (s & up).sum(1), up.sum(1), (s & dn).sum(1), (t & dn).sum(1), dn.sum(1)]
    f = lambda th, tl, tn, dh, dl, dn_: 1 - (th / tn + dh / dn_) / (tl / tn + dl / dn_)
    print(f"  under {a}, {b} or more: {ranged(p, f)}   steps {int(up.sum() + dn.sum())}")
    if (a, b) == (200, 1000):
        print("    up alone  ", ranged(p[:3], lambda h, l, n: 1 - h / l), "  down alone", ranged(p[3:], lambda h, l, n: 1 - h / l))
        print("    without one recorder:", " ".join(f"{s_} {f(*[q[data.site != j].sum() for q in p]):+.3f}" for j, s_ in enumerate(M.SITES)))

print("7. Delay: light pieces just after a heavy one against light pieces just before a heavy one")
x, y = c[:, :-1], c[:, 1:]
aft, bef = (x >= 1000) & (y > 0) & (y < 200) & keep[:, None], (y >= 1000) & (x > 0) & (x < 200) & keep[:, None]
print("  loss after against before", ranged([(seen[:, 1:] & aft).sum(1), aft.sum(1), (seen[:, :-1] & bef).sum(1), bef.sum(1)],
                                              lambda a, n, b, m: 1 - (a / n) / (b / m)))


def days():
    """every usual day of every visit, one after another"""
    have = np.zeros(len(size), int)
    for k in range(1, M.REACH + 1):
        for s in (k, -k):
            rows = np.flatnonzero((have < M.WANT) & keep)
            rows = rows[data.free(data.first[rows], size[rows], s)]
            have[rows] += 1
            yield rows, data.window(data.first[rows] + M.DAY * s, rows)


def near_mean(m, n):
    """whale pieces among the 12 beside the visit, and mean count in those"""
    near = ((span >= -7) & (span <= -2)) | ((span >= n[:, None] + 1) & (span <= n[:, None] + 6))
    h = ((m > 0) & near).sum(1)
    return h, (m * near).sum(1) / np.maximum(h, 1)


print("8. Whales heard on both sides: short visits with a whale in the piece before and in the piece after")
print("   share of pieces between them with a whale: real, usual days")
for lo, hi in ((1, 1), (2, 3), (4, 6)):
    v = keep & (size >= lo) & (size <= hi)
    def both(m, n): return (m[:, M.QUIET - 1] > 0) & (m[np.arange(len(m)), M.QUIET + n] > 0)
    r = v & both(real, size)
    a, b = ((seen & d).sum(1) * r), d.sum(1) * r
    u = w = 0
    for rows, m in days():
        q = v[rows] & both(m, size[rows])
        u += ((m > 0) & d[rows])[q].sum(); w += d[rows][q].sum()
    print(f"   {lo} to {hi} pieces: {a.sum()}/{b.sum()} = {a.sum() / b.sum():.3f}   usual {u}/{w} = {u / w:.3f}   loss "
          + ranged([a, b], lambda p, q: 1 - p / q / (u / w)))

print("9. By how loud (many) the whales are: mean count in the 12 pieces beside the visit, whales in 3 or more of them")
h, mean = near_mean(real, size)
tot = {}
for rows, m in days():
    hh, mm = near_mean(m, size[rows])
    for lo, hi in ((0, 100), (100, 200), (200, 500), (500, 1e9)):
        q = (hh >= 3) & (mm >= lo) & (mm < hi)
        t = tot.setdefault(lo, [0, 0]); t[0] += ((m > 0) & d[rows])[q].sum(); t[1] += d[rows][q].sum()
for lo, hi in ((0, 100), (100, 200), (200, 500), (500, 1e9)):
    r = keep & (h >= 3) & (mean >= lo) & (mean < hi)
    u = tot[lo][0] / tot[lo][1]
    a, b = (seen & d).sum(1) * r, d.sum(1) * r
    print(f"   {lo:3d} to {hi:12.0f}: {a.sum() / b.sum():.3f} usual {u:.3f}   loss " + ranged([a, b], lambda p, q: 1 - p / q / u) + f"  visits {r.sum()}")
    for tag, w in (("light", d & (c < 200)), ("heavy", c >= 1000)):
        a, b = (seen & w).sum(1) * r, w.sum(1) * r
        print(f"          {tag} pieces only: loss against the same usual " + ranged([a, b], lambda p, q: 1 - p / q / u))

print("10. Clicks counted in the pieces that keep the whale: median during, median beside the visit")
n = size[:, None]
near = (((span >= -7) & (span <= -2)) | ((span >= n + 1) & (span <= n + 6))) & keep[:, None]
print("   ", np.median(real[seen & d & keep[:, None]]).round(), np.median(real[seen & near]).round(),
      "  total whale clicks per piece: during", real[d & keep[:, None]].mean().round(2), " beside, same visits' weight",
      ((real * near).sum(1) / 12 * d.sum(1))[keep].sum() / d[keep].sum())

print("11. The whole table: how often does a piece carry 1, 2, 3.. of these five names?")
k = [x > 0 for x in data.kinds] + [data.whale > 0]
q = sum(x.astype(int) for x in k)[data.heard]
print("   ", np.bincount(q))
hd = (data.dose > 0)[data.heard]
print(f"    recorded pieces with listed dolphins: {hd.mean():.3f}")

print("12. Second count by plain loops, Nantucket and Hatteras")
for j in (2, 6):
    w, dol, ok = (x.reshape(11, -1)[j] for x in (data.whale, data.dose, data.heard))
    p = [i for i in range(len(dol)) if dol[i] > 0]
    vis, s = [], p[0]
    for a, b in zip(p, p[1:] + [10 ** 9]):
        if b - a > 12:
            vis.append((s, a)); s = b
    A = B = U = V = N = 0
    for a, z in vis:
        if z - a + 1 > 36 or a < 12 or z + 12 >= len(dol) or not ok[a - 12:z + 13].all():
            continue
        cmpd = []
        for k_ in range(1, 31):
            for s in (k_ * 288, -k_ * 288):
                x, y = a + s - 12, z + s + 13
                if len(cmpd) < 10 and x >= 0 and y <= len(dol) and ok[x:y].all() and not (dol[x:y] > 0).any():
                    cmpd.append(s)
        if len(cmpd) < 3:
            continue
        N += 1
        on = [i for i in range(a, z + 1) if dol[i] > 0]
        beside = list(range(a - 7, a - 1)) + list(range(z + 2, z + 8))
        A += sum(w[i] > 0 for i in on); B += len(on) * sum(w[i] > 0 for i in beside) / 12
        U += sum(w[i + s] > 0 for i in on for s in cmpd) / len(cmpd)
        V += len(on) * sum(w[i + s] > 0 for i in beside for s in cmpd) / 12 / len(cmpd)
    print(f"    {M.SITES[j]}: visits {N}, whale pieces {A}, loss {1 - A / B * V / U:+.3f}")

print("13. Are some 'dolphin visits' made of misnamed whale clicks? Then whales would be commoner beside them than on usual days")
for lo, hi, top in ((1, 1, 200), (1, 1, 1e9), (2, 3, 1e9), (4, 36, 1e9)):
    v = keep & (size >= lo) & (size <= hi) & (c.max(1) < top)
    p = [side(seen) * v, side(usual) * v]
    print(f"   visits of {lo} to {hi} pieces, under {top:.0f} clicks: {v.sum()}, beside against usual "
          + ranged(p, lambda a, b: a / b) + f"   loss {loss(d, v)}")

print("14. All visits, also those over 3 h: a dolphin piece against the quiet piece next to it (starts and ends of clicking, equal weight)")
D2, W2, H2 = (x.reshape(11, -1) for x in (data.dose, data.whale, data.heard))
out = {k: np.zeros((157, 6)) for k in ("all", "up to 3 h", "over 3 h")}
pieces = {"scored": int(d[keep].sum()), "all": int((data.dose > 0).sum()), "in visits over 3 h": 0}
for j in range(11):
    on = D2[j] > 0
    b = np.flatnonzero(on)
    new = np.r_[True, np.diff(b) > 12]
    a, z = b[new], b[np.r_[new[1:], True]]
    longv = np.zeros(len(on), bool)
    for x, y in zip(a, z):
        if y - x + 1 > 36:
            longv[x:y + 1] = True
    pieces["in visits over 3 h"] += int((on & longv).sum())
    w = W2[j] > 0
    ok = H2[j][:-1] & H2[j][1:]
    up, dn = ok & ~on[:-1] & on[1:], ok & on[:-1] & ~on[1:]
    wk = np.arange(len(on) - 1) // 2016
    for tag, m in (("all", np.ones(len(on), bool)), ("over 3 h", longv), ("up to 3 h", ~longv)):
        u, e = up & m[1:], dn & m[:-1]
        for q, x in enumerate((u & w[1:], u & w[:-1], u, e & w[:-1], e & w[1:], e)):
            out[tag][:, q] += np.bincount(wk, weights=x, minlength=157)[:157]
g = lambda s: 1 - (s[..., 0] / s[..., 2] + s[..., 3] / s[..., 5]) / (s[..., 1] / s[..., 2] + s[..., 4] / s[..., 5])
for tag, s in out.items():
    pick = rng.multinomial(157, np.ones(157) / 157, 1000)
    lo, hi = np.percentile(g(np.einsum("ij,jk->ik", pick, s)), [2.5, 97.5])
    print(f"   {tag:10s} {g(s.sum(0)):+.3f} ({lo:+.3f} to {hi:+.3f})   changes {int(s[:, 2].sum() + s[:, 5].sum())}")
print("   dolphin pieces:", pieces)

print("15. The other way round: are dolphins named less while sperm whales click? Pieces inside a visit, whale piece against the whale-free piece next to it")
inner_all = (span >= 0) & (span < size[:, None]) & keep[:, None]
on = (c > 0) & inner_all
x, y, ix = seen[:, :-1], seen[:, 1:], inner_all[:, :-1] & inner_all[:, 1:]
up, dn = ~x & y & ix, x & ~y & ix
p = [(on[:, 1:] & up).sum(1), (on[:, :-1] & up).sum(1), up.sum(1), (on[:, :-1] & dn).sum(1), (on[:, 1:] & dn).sum(1), dn.sum(1)]
print("    loss of the dolphin name", ranged(p, lambda a, b, n, e, f_, m: 1 - (a / n + e / m) / (b / n + f_ / m)), " changes", int(up.sum() + dn.sum()))

print("16. A scout's count of common dolphin arrivals (5,260) and ours, with other readings of 'an hour'")
v = data.kinds[0].reshape(11, -1) >= 20
for quiet in (11, 12, 13):
    for edge in (35, 36, 37):
        tot_ = 0
        for j in range(11):
            cv, ce, cs = (np.r_[0, np.cumsum(q)] for q in (v[j], H2[j], W2[j] > 0))
            i = np.flatnonzero(v[j]); i = i[(i >= 40) & (i < len(v[j]) - 40)]
            tot_ += ((cv[i] - cv[i - quiet] == 0) & (ce[i + edge] - ce[i - edge] == 2 * edge) & (cs[i] - cs[i - 12] >= 3)).sum()
        print(f"    quiet {quiet}, recorded {edge}: {tot_}", end="")
print()
