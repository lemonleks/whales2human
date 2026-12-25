"""Could the loss in heavy dolphin pieces come from whales that got a dolphin name?   python3 -I names.py TABLES

Chosen AFTER the score, asked for by @DenisSergeevitch in review of #2760.
A whale-rich piece named "dolphin" leaves the whale list and counts as a heavy dolphin piece. But whales click in
runs, so the pieces around it would hold MORE whales than usual. That is what is counted here.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masking as M

data = M.Data(sys.argv[1])
rng = np.random.default_rng(11)
usual, got = data.usual(data.first)
keep = got >= M.LEAST
c, size, span, n = data.clicks, data.size, data.span[None, :], data.size[:, None]
real = data.window(data.first)
week = data.first % data.bins // (7 * M.DAY)
near = ((span >= -7) & (span <= -2)) | ((span >= n + 1) & (span <= n + 6))
quiet = data.inside & (c == 0)
HEAVY = c >= M.HEAVY


def ranged(parts, f, draws=2000):
    w = [np.bincount(week, weights=np.asarray(p, float) * keep, minlength=157) for p in parts]
    pick = rng.multinomial(157, np.ones(157) / 157, draws)
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(f(*[pick @ x for x in w]), [2.5, 97.5])
    return f(*[x.sum() for x in w]), lo, hi


def text(v):
    return f"{v[0]:.3f} ({v[1]:.3f} to {v[2]:.3f})"


def beside(m, which):
    """whales in the pieces 2 to 7 before and after the visit, once for each chosen piece of the visit"""
    return (m * near).sum(1) / 12 * which.sum(1)


def next_to(m, which):
    """whales in quiet pieces directly beside a chosen piece, and the number of such pieces"""
    a = which[:, 1:] & quiet[:, :-1]
    b = which[:, :-1] & quiet[:, 1:]
    return (m[:, :-1] * a).sum(1) + (m[:, 1:] * b).sum(1), a.sum(1) + b.sum(1)


seen = real > 0
W = data.whale.reshape(11, -1)
H = data.heard.reshape(11, -1)
D = data.dose.reshape(11, -1) > 0
print("1. Whale pieces of the whole table with 1,000 or more whale clicks")
rich = (W >= M.HEAVY) & H & ~D
some = (W > 0) & H & ~D
print(f"   without a dolphin name: {some.sum()} whale pieces, {rich.sum()} of them rich ({rich.sum() / some.sum():.3f})")
print(f"   heavy dolphin pieces in the whole table: {int(((data.dose >= M.HEAVY) & data.heard).sum())}, in scored visits {int((HEAVY & keep[:, None]).sum())}")
far = lambda k, x: np.concatenate([(W[:, k:] > 0)[x[:, :-k] & H[:, k:] & ~D[:, k:]], (W[:, :-k] > 0)[x[:, k:] & H[:, :-k] & ~D[:, :-k]]]).mean()
P1, P7 = far(1, rich), np.mean([far(k, rich) for k in range(2, 8)])
print(f"   chance of a whale in the next piece, beside a rich whale piece: {P1:.3f}; 2 to 7 pieces away: {P7:.3f}")

print("2. Whales beside the visits of dolphin pieces, real against usual days. Wrong names as the whole cause would raise it to the last column")
for name, w in (("1 to 199 clicks", (c > 0) & (c < 200)), ("1,000 or more", HEAVY), ("3,000 or more", c >= 3000)):
    p = [(seen * w).sum(1), beside(seen, w), (usual * w).sum(1), beside(usual, w), w.sum(1)]
    r = ranged(p, lambda s, sb, u, ub, k: sb / ub)
    L = ranged(p, lambda s, sb, u, ub, k: 1 - s / sb * ub / u)
    w0 = p[2][keep].sum() / p[4][keep].sum()
    q = w0 * L[0] / ((1 - L[0]) * P7); q = q / (1 + q)
    print(f"   {name:16s} loss {text(L)}   beside/usual {text(r)}   needed {(1 - q) / (1 - L[0]):.3f}")

print("3. The same in the quiet pieces directly beside a dolphin piece")
for name, w in (("1 to 199 clicks", (c > 0) & (c < 200)), ("1,000 or more", HEAVY), ("3,000 or more", c >= 3000)):
    a, k = next_to(seen, w)
    b, _ = next_to(usual, w)
    print(f"   {name:16s} quiet pieces {int(k[keep].sum()):6d}, with whale {int(a[keep].sum()):5d}   real/usual {text(ranged([a, b], lambda x, y: x / y))}")

print("4. Heavy pieces by how many of the two pieces beside them carry a dolphin name")
left, right = np.zeros_like(HEAVY), np.zeros_like(HEAVY)
left[:, 1:], right[:, :-1] = c[:, :-1] > 0, c[:, 1:] > 0
k = left.astype(int) + right
for j, name in enumerate(("none", "one", "both")):
    w = HEAVY & (k == j)
    p = [(seen * w).sum(1), beside(seen, w), (usual * w).sum(1), beside(usual, w)]
    print(f"   {name:5s} pieces {int(w[keep].sum()):6d}, with whale {int((seen & w)[keep].sum()):5d}   loss {text(ranged(p, lambda s, sb, u, ub: 1 - s / sb * ub / u))}")

print("5. The pairs of the step test (a light piece next to a heavy one): whales beside their visits, real against usual days")
light = (c > 0) & (c < M.LIGHT)
pair = np.zeros_like(HEAVY)
pair[:, 1:] |= HEAVY[:, 1:] & light[:, :-1]
pair[:, :-1] |= HEAVY[:, :-1] & light[:, 1:]
print("   heavy pieces of the pairs", int(pair[keep].sum()), "  beside/usual", text(ranged([beside(seen, pair), beside(usual, pair)], lambda x, y: x / y)))

print("6. How many heavy pieces would have to be misnamed whales, if nothing else made the loss")
w0 = (usual * HEAVY).sum(1)[keep].sum() / HEAVY[keep].sum()
heavy_all, rich_all = int(((data.dose >= M.HEAVY) & data.heard).sum()), int(((W >= M.HEAVY) & H).sum())
print(f"   usual share of whales at the clock time of heavy pieces {w0:.3f}; rich whale pieces listed in the whole table {rich_all}")
for name, L, P in (("the loss of .409", .409, P7), ("the step of .111", .111, P1)):
    q = w0 * L / ((1 - L) * P)
    q = q / (1 + q)
    false = q * heavy_all
    print(f"   {name}: {q:.3f} of heavy pieces, {false:.0f} in the whole table, that is {false / (false + rich_all):.2f} of all rich whale pieces misnamed;"
          f" whales beside/usual would be {((1 - q) * w0 + q * P7) / w0:.2f}")
for top in (1.0, 1.029):
    q = (top - 1) * w0 / (P7 - w0)
    print(f"   if beside/usual is {top:.3f}: up to {q:.4f} of heavy pieces, a false loss of {q * P7 / ((1 - q) * w0 + q * P7):.3f}, a false step of {q * P1 / ((1 - q) * w0 + q * P1):.3f}")
