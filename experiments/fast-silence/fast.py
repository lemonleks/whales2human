"""Do hunting sperm whales fall silent together faster than a shared hour explains? All rules are in plan.md.

    python3 fast.py count     what the tables hold, and made-up worlds. Two real ends are never compared
    python3 fast.py score     the planned score and the readings without a vote

Reads only tables of this repository: experiments/gulf-pace, joint-silence, slope-silence, oregon-ends and who-clicks."""
import csv
import gzip
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

E = Path(__file__).resolve().parents[1]
MIN = 60.0
DRAWS, PHASES, BOOT = 3000, 6, 4000


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(m)
    return m


js = module("joint_silence", E / "joint-silence" / "joint_silence.py")
slope = module("slope_score", E / "slope-silence" / "score.py")


class Block:
    """hunts of one recording (Gulf), day (Oregon) or night and group (Norway). x begins, y ends, z tells two whales apart"""

    def __init__(self, group, x, y, z, ok, pairs=None, low=None):
        self.group, self.x, self.y, self.z, self.ok = group, np.asarray(x, float), np.asarray(y, float), np.asarray(z, float), ok
        self.pairs, self.low = pairs, low


class Set:
    """near: ends this close count as together. cell: the local clock. least: shortest hunt. apart: how far z differs. step: grid of ends"""

    def __init__(self, name, blocks, near, cell, least, apart, step, deal):
        self.name, self.blocks, self.near, self.cell, self.least, self.apart, self.step, self.deal = name, blocks, near, cell, least, apart, step, deal


# ---------------------------------------------------------------- the three collections, by the rules of their owners

def gulf():
    F, _ = slope.old(E / "gulf-pace", E / "joint-silence" / "noise.csv")
    begin = defaultdict(list)
    for q in csv.DictReader(open(E / "gulf-pace" / "inputs.csv")):
        d, n = q["file"].rsplit("/", 1)
        begin[d.split("_ngomexpam_")[1].split("/")[0]].append(js.start(n[5:-5]))
    out = []
    for f, day, x, y, z, _ in F:
        site, name = f.split("/")
        t = np.sort(begin["shru_2019_slope" if site == "slope2019" else "shru_2019_canyon" if site == "canyon2019" else "shru_2018_canyon"])
        a = js.start(name)
        end = min([*t[t > a + 1][:1], a + 13740])
        out.append(Block(day, x, y, z, lambda v, e=end: v <= e - js.AFTER))
    return Set("Gulf of Mexico", out, 120., 900., 480., js.APART, 15., lambda b, y, rng: b.x + rng.permutation(y - b.x))


def oregon():
    track = module("track", E / "oregon-ends" / "track.py")
    sc = module("oregon_score", E / "oregon-ends" / "score.py")
    out = []
    for d, stay, x, y, z, _, blocks, w in sc.load(str(E / "oregon-ends" / "tracks")):
        b = Block(stay, x, y, z, lambda v, w=w: track.allowed(np.ravel(v), *w).reshape(np.shape(v)))
        b.four, b.day = blocks, d
        out.append(b)

    def deal(b, y, rng):
        L = y - b.x
        for u in np.unique(b.four):
            k = np.flatnonzero(b.four == u)
            L[k] = L[rng.permutation(k)]
        return b.x + L
    return Set("off Oregon", out, 120., 900., 480., .06, 15., deal)


def norway():
    """visits by rule 19 of who-clicks/plan.md, pairs by rule 21"""
    R = np.genfromtxt(gzip.open(E / "who-clicks" / "voices.csv.gz", "rt"), delimiter=",", names=True, dtype=None, encoding=None)
    night = ((R["time"] + 4 * 3600) // 86400).astype(int) - 1
    good = (R["quality"] >= 2) & (R["voice"] > 5.75) & (R["share"] < .3)
    v, gap = R["voice"], lambda a, b: np.round(abs(a - b), 6)
    turn = lambda i, j: round(abs((R["way"][i] - R["way"][j] + 180) % 360 - 180), 6)
    out = []
    for s in "AB":
        for n in np.unique(night):
            seen = []
            for i in sorted(np.flatnonzero(good & (R["site"] == s) & (night == n)), key=lambda i: (R["time"][i], v[i])):
                c = [(d, k) for k, w in enumerate(seen) if R["time"][i] - R["time"][w[-1]] <= 2700 and (d := gap(np.median(v[w[-9:]]), v[i])) <= .12]
                if not c:
                    seen.append([i])
                elif R["time"][seen[min(c)[1]][-1]] < R["time"][i]:
                    seen[min(c)[1]].append(i)
            W = [w for w in seen if len(w) >= 4]
            if len(W) < 2:
                continue
            at = lambda i: 60 * round((R["time"][i] - (n + 1) * 86400) / 60, 1)                      # s after midnight UTC
            M = [{at(i): i for i in w} for w in W]
            x, y, z = [min(m) for m in M], np.array([max(m) for m in M]), np.array([np.median(v[w]) for w in W])
            P, low = [], np.full(len(W), -1e9)
            for j in range(len(W)):
                for i in range(j):
                    both = M[i].keys() & M[j].keys()
                    if both and gap(z[i], z[j]) >= .25 and max(y[i], y[j]) < 195 * 60 and max(turn(M[i][k], M[j][k]) for k in both) >= 3:
                        P.append((i, j))
                        low[[i, j]] = np.maximum(low[[i, j]], min(both))                             # both were heard by then
            out.append(Block(n, x, y, z, lambda e: e < 195 * 60, np.array(P, int).reshape(-1, 2), low))
    return Set("off Norway", out, 600., 1800., 180., .25, 60., None)


# ---------------------------------------------------------------- pairs and the two kinds of chance

def tab(S, b, y, near=None, lag=None):
    """y: ends, a row for each draw. Pairs heard at once for 5 minutes (Norway: in the same minute), and those with near ends"""
    if b.pairs is None:
        i, j = np.triu_indices(len(b.x), 1)
        m = abs(b.z[i] - b.z[j]) >= S.apart - 1e-9
        i, j = i[m], j[m]
        p = np.minimum(y[:, i], y[:, j]) - np.maximum(b.x[i], b.x[j]) >= 300
    else:
        i, j = b.pairs.T
        p = np.ones((len(y), len(i)), bool)
    d = abs(y[:, i] - y[:, j])
    if lag is not None:
        return np.stack([(p & (d >= a) & (d < c)).sum(1) for a, c in lag])
    return p.sum(1), (p & (d <= (near or S.near))).sum(1)


def clock(S):
    """density of the length of a hunt, from all hunts of the collection: a Gaussian of .25 over the logarithm"""
    L = np.log(np.concatenate([b.y - b.x for b in S.blocks]))
    g = np.linspace(L.min() - 1, L.max() + 1, 400)
    d = np.exp(-.5 * ((g[:, None] - L) / .25) ** 2).sum(1)
    return lambda s: np.interp(np.log(np.maximum(s, 1)), g, d, left=0, right=0) / np.maximum(s, 1)


def local(S, b, f, draws, rng, cell, phases=PHASES):
    """every end drawn anew inside its own cell of the clock, by the density of lengths, at moments at which a hunt may end"""
    k = np.arange(-int(cell // S.step), int(cell // S.step) + 1) * S.step
    t = b.y[:, None] + k
    L = t - b.x[:, None]
    w0 = f(L) * (L >= S.least - 1e-6) * b.ok(t)
    if b.low is not None:
        w0 = w0 * (t >= b.low[:, None] - 1e-6)
    w0[:, len(k) // 2] = np.maximum(w0[:, len(k) // 2], 1e-12)                                       # the real end itself is always possible
    out = []
    for q in range(phases):
        phi = q * cell / phases
        w = w0 * (np.floor((t - phi) / cell) == np.floor((b.y[:, None] - phi) / cell))
        c = np.cumsum(w, 1)
        u = rng.random((draws // phases, len(b.y))) * c[:, -1]
        pick = np.stack([np.searchsorted(c[i], u[:, i], side="right") for i in range(len(b.y))], 1).clip(0, len(k) - 1)
        out.append(b.y + k[pick])
    return np.concatenate(out)


def count_local(S, draws=DRAWS, seed=1, cell=None, near=None, phases=PHASES):
    rng, f = np.random.default_rng(seed), clock(S)
    G = sorted({b.group for b in S.blocks})
    O, D = np.zeros((len(G), 2)), np.zeros((len(G), 2, draws // phases * phases))
    for b in S.blocks:
        g = G.index(b.group)
        O[g] += np.array(tab(S, b, b.y[None], near))[:, 0]
        D[g] += tab(S, b, local(S, b, f, draws, rng, cell or S.cell, phases), near)
    return G, O, D


def count_dealt(S, draws=400, seed=1, near=None):
    """the published kind of chance: lengths dealt over the beginnings of a recording or of four hours"""
    rng = np.random.default_rng(seed)
    G = sorted({b.group for b in S.blocks})
    O, D = np.zeros((len(G), 2)), np.zeros((len(G), 2, draws))
    for b in S.blocks:
        g = G.index(b.group)
        O[g] += np.array(tab(S, b, b.y[None], near))[:, 0]
        D[g] += tab(S, b, np.stack([S.deal(b, b.y.copy(), rng) for _ in range(draws)]), near)
    return G, O, D


LAGS = ((0, 120.001), (300, 900))


def flank(W, draws=200, seed=2):
    """pairs beyond dealt hunts for each minute of distance, ends 0 to 2 and 5 to 15 minutes apart, Gulf and Oregon together"""
    rng, o, d = np.random.default_rng(seed), np.zeros(2), np.zeros(2)
    for S in W[:2]:
        for b in S.blocks:
            o += tab(S, b, b.y[None], lag=LAGS)[:, 0]
            d += tab(S, b, np.stack([S.deal(b, b.y.copy(), rng) for _ in range(draws)]), lag=LAGS).mean(1)
    return (o - d) / [2, 10]


share = lambda v: v[..., 1] / np.maximum(v[..., 0], 1e-9)


def result(O, D, boot=BOOT):
    """excess in 100 pairs, its error over groups, 95% over groups, one-sided p, pairs, near, expected, groups with pairs"""
    m = O[:, 0] > 0
    o, d = O[m], D[m].mean(2)
    e = 100 * (share(o.sum(0)) - share(d.sum(0)))
    c = np.random.default_rng(0).multinomial(len(o), np.ones(len(o)) / len(o), size=boot).astype(float)
    r = 100 * (share(c @ o) - share(c @ d))
    s = share(D.sum(0).T)
    p = (1 + (s >= share(O.sum(0)) - 1e-12).sum()) / (1 + len(s))
    return dict(e=e, se=r.std(), lo=np.percentile(r, 2.5), hi=np.percentile(r, 97.5), p=p, pairs=int(o[:, 0].sum()), near=int(o[:, 1].sum()), want=o[:, 0].sum() * share(d.sum(0)), groups=len(o))


def pool(R):
    """collections weighted by 1 / error squared. And with a spread between collections (DerSimonian and Laird)"""
    e, v = np.array([r["e"] for r in R]), np.array([r["se"] for r in R]) ** 2
    w = 1 / v
    m = (w * e).sum() / w.sum()
    q = (w * (e - m) ** 2).sum()
    t = max(0, (q - (len(e) - 1)) / (w.sum() - (w ** 2).sum() / w.sum())) if len(e) > 1 else 0
    u = 1 / (v + t)
    k = (u * e).sum() / u.sum()
    return m, m - 1.96 * w.sum() ** -.5, m + 1.96 * w.sum() ** -.5, k, k - 1.96 * u.sum() ** -.5, k + 1.96 * u.sum() ** -.5


def text(r):
    return f"{r['e']:+.1f} in 100 ({r['lo']:+.1f} to {r['hi']:+.1f}), p {r['p']:.3f}, near ends {r['near']} of {r['pairs']} pairs, {r['want']:.1f} expected, {r['groups']} groups"


# ---------------------------------------------------------------- made-up worlds: lengths are dealt, two real ends are never compared

def world(S, kind, size, rng, tau=60., false=0.):
    """kind own: every whale by its own clock. slow: all clocks of a block run faster and slower together, over about tau minutes, by a factor
    exp(size * u). joint: as own, but a whale that still clicks when another one stops follows within three minutes in a share size of cases. false: this share of the hunts of the Gulf and Oregon ends by its own clock all the same"""
    out = []
    every = np.concatenate([b.y - b.x for b in S.blocks])
    for b in S.blocks:
        y = S.deal(b, b.y.copy(), rng) if S.deal else b.x + rng.choice(every, len(b.x))
        if kind == "slow":
            g = np.arange(b.x.min() - 60, max(y.max(), b.y.max()) + 6 * 3600, 30.)
            a, n = np.exp(-.5 / tau), rng.standard_normal(len(g))
            u = np.empty(len(g))
            u[0] = n[0]
            for i in range(1, len(g)):
                u[i] = a * u[i - 1] + (1 - a * a) ** .5 * n[i]
            A = np.concatenate([[0], np.cumsum(np.exp(size * u - size ** 2 / 2)[:-1] * 30)])
            y = np.interp(np.interp(b.x, g, A) + y - b.x, A, g)
        if kind == "joint":
            alone = y.copy()
            for i in np.argsort(y):
                for j in range(len(y)):
                    if y[j] > y[i] and y[i] - max(b.x[i], b.x[j]) >= 300 and abs(b.z[i] - b.z[j]) >= S.apart and rng.random() < size:
                        y[j] = min(y[j], y[i] + rng.uniform(0, 180))
            if false and S.step != 60:
                y = np.where(rng.random(len(y)) < false, alone, y)
        if S.step == 60:
            y = b.x + np.round((y - b.x) / 60) * 60
        k = (y - b.x >= S.least) & b.ok(y)
        if k.sum() > 1:
            c = Block(b.group, b.x[k], y[k], b.z[k], b.ok)
            if hasattr(b, "four"):
                c.four = b.four[k]
            out.append(c)
    return Set(S.name, out, S.near, S.cell, S.least, S.apart, S.step, S.deal)


LIMIT = 1.5


def verdict(R, without, sides):
    """R: results of the collections. without: the pooled result with the heaviest group of each collection left out. sides: see flank()"""
    m = pool(R)
    if m[1] > 0 and all(r["e"] > 0 for r in R) and all(q[1] > 0 for q in without) and sides[1] < sides[0] / 2:
        return "faster than the shared hour"
    return "no fast habit of 10 in 100" if m[2] < LIMIT else "undecided"


def judge(C, sides):
    """C: (groups, O, D) of each collection"""
    R = [result(O, D) for _, O, D in C]
    light = [result(np.delete(O, O[:, 0].argmax(), 0), np.delete(D, O[:, 0].argmax(), 0)) for _, O, D in C]
    return R, verdict(R, [pool(light)], sides), light


def worlds(a):
    kind, size, tau, false, seed = a
    rng = np.random.default_rng([seed, int(1000 * size), int(tau), {"own": 0, "slow": 1, "joint": 2}[kind]])
    W = [world(S, kind, size, rng, tau, false) for S in SETS]
    R, v, _ = judge([count_local(S, 300, seed) for S in W], flank(W, 100))
    dealt = [result(*count_dealt(S, 200, seed, 300)[1:], boot=500) for S in W[:2]]
    return v, pool(R), [r["e"] for r in R], [(r["e"], r["p"] <= .05 and r["lo"] > 0) for r in dealt]


def count():
    from multiprocessing import Pool
    for S in SETS:
        n = sum(len(b.x) for b in S.blocks)
        L = np.concatenate([b.y - b.x for b in S.blocks]) / 60
        print(f"{S.name}: {n} hunts in {len(S.blocks)} blocks, {len({b.group for b in S.blocks})} groups, length {np.percentile(L, 25):.0f}, {np.median(L):.0f}, {np.percentile(L, 75):.0f} min (quartiles)")
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    print(f"\n{N} made-up worlds a line. Local chance: verdicts of the plan, and the excess it finds. Dealt chance: ends within 5 minutes, how often the first condition of the owners (p .05 and range above 0) is met")
    for kind, size, tau, false in (("own", 0., 60, 0), ("slow", .5, 60, 0), ("slow", 1., 60, 0), ("slow", 1., 120, 0), ("slow", 1., 30, 0), ("joint", .05, 60, 0), ("joint", .1, 60, 0), ("joint", .2, 60, 0), ("joint", .1, 60, .5), ("joint", .2, 60, .5)):
        with Pool() as p:
            Q = p.map(worlds, [(kind, size, tau, false, s) for s in range(N)])
        v = [q[0] for q in Q]
        m = np.array([q[1][0] for q in Q])
        e = np.median([q[2] for q in Q], 0)
        d = np.array([[x for x, _ in q[3]] for q in Q])
        t = np.array([[x for _, x in q[3]] for q in Q])
        print(f"{kind} {size:g}" + (f" over {tau:g} min" if kind == "slow" else "") + (", half of the ends false" if false else "") + f": faster {v.count('faster than the shared hour') / N:.0%}, no fast habit {v.count('no fast habit of 10 in 100') / N:.0%}, pooled {np.median(m):+.1f} ({np.percentile(m, 2.5):+.1f} to {np.percentile(m, 97.5):+.1f}), "
              f"each {', '.join(f'{x:+.1f}' for x in e)} | dealt: Gulf {np.median(d[:, 0]):+.1f}, met in {t[:, 0].mean():.0%}; Oregon {np.median(d[:, 1]):+.1f}, {t[:, 1].mean():.0%}", flush=True)


# ---------------------------------------------------------------- the score

def mirror(S):
    """the same hunts with time turned round: beginnings take the place of ends"""
    out = []
    for b in S.blocks:
        out.append(Block(b.group, -b.y, -b.x, b.z, lambda v: np.ones(np.shape(v), bool)))
    return Set(S.name, out, S.near, S.cell, S.least, S.apart, S.step, None)


def third(S, draws=600, seed=4):
    """two whales stop within 2 minutes. Another one, 10 minutes or more into its hunt and still clicking at the first of the two ends: does it go on for
    5 minutes after the second? As it is, and with all ends drawn anew by the local chance"""
    rng, f = np.random.default_rng(seed), clock(S)
    O, D = np.zeros(2), np.zeros(2)
    for b in S.blocks:
        if len(b.x) < 3:
            continue
        i, j = np.triu_indices(len(b.x), 1)
        m = abs(b.z[i] - b.z[j]) >= S.apart - 1e-9
        i, j = i[m], j[m]
        for real, Y in ((True, b.y[None]), (False, local(S, b, f, draws, rng, S.cell))):
            for y in Y:
                lo, hi = np.minimum(y[i], y[j]), np.maximum(y[i], y[j])
                for q in np.flatnonzero((hi - lo <= S.near) & (lo - np.maximum(b.x[i], b.x[j]) >= 300)):
                    c = (b.x <= lo[q] - 600) & (y >= lo[q]) & (abs(b.z - b.z[i[q]]) >= S.apart) & (abs(b.z - b.z[j[q]]) >= S.apart)
                    c[[i[q], j[q]]] = False
                    (O if real else D)[:] += c.sum(), (c & (y > hi[q] + 300)).sum()
    return O, D


def score():
    C = [count_local(S) for S in SETS]
    sides = flank(SETS, 2000)
    R, v, light = judge(C, sides)
    print("PLANNED. Ends within 2 minutes (Norway 10), against ends drawn anew within 15 minutes (Norway 30)")
    for S, r in zip(SETS, R):
        print(f"  {S.name}: {text(r)}")
    say = lambda m: f"{m[0]:+.2f} in 100 ({m[1]:+.2f} to {m[2]:+.2f}); with a spread between collections {m[3]:+.2f} ({m[4]:+.2f} to {m[5]:+.2f})"
    print("  pooled:", say(pool(R)))
    print("  pooled, without the heaviest group of each:", say(pool(light)))
    print(f"  pairs beyond dealt hunts for a minute of distance, Gulf and Oregon: 0 to 2 minutes {sides[0]:+.1f}, 5 to 15 minutes {sides[1]:+.1f}")
    print("  VERDICT:", v)
    print("\nWITHOUT A VOTE")
    for k, S in enumerate(SETS):
        print(f"  pooled without {S.name}:", say(pool([r for i, r in enumerate(R) if i != k])))
    for near, cell in ((120, 600), (120, 1800), (300, 900), (300, 1800), (60, 900)):
        Q = [result(*count_local(S, near=near, cell=cell)[1:]) for S in SETS[:2]]
        print(f"  ends within {near // 60} min, drawn within {cell // 60}: " + "; ".join(f"{S.name} {text(r)}" for S, r in zip(SETS, Q)) + f"; both {say(pool(Q))}")
    for S in SETS[:2]:
        print(f"  dealt hunts, the owners' chance, within 2 min, {S.name}: {text(result(*count_dealt(S, 2000)[1:]))}; within 5: {text(result(*count_dealt(S, 2000, near=300)[1:]))}")
    print("  distance of two ends, pairs as they are / local chance / dealt hunts")
    edges = [(0, 60), (60, 120), (120, 300), (300, 600), (600, 900), (900, 1200), (1200, 1800)]
    for S in SETS[:2]:
        rng, f = np.random.default_rng(6), clock(S)
        o, d, e = np.zeros(len(edges)), np.zeros(len(edges)), np.zeros(len(edges))
        for b in S.blocks:
            o += tab(S, b, b.y[None], lag=edges)[:, 0]
            d += tab(S, b, local(S, b, f, 1200, rng, S.cell), lag=edges).mean(1)
            e += tab(S, b, np.stack([S.deal(b, b.y.copy(), rng) for _ in range(500)]), lag=edges).mean(1)
        print(f"    {S.name}: " + ", ".join(f"{a // 60}-{c // 60} min {x:.0f}/{y:.1f}/{z:.1f}" for (a, c), x, y, z in zip(edges, o, d, e)))
    for S in SETS[:2]:
        print(f"  beginnings in place of ends, {S.name}: {text(result(*count_local(mirror(S))[1:]))}")
    for S in SETS[:2]:
        o, d = third(S)
        print(f"  a third whale at two joint ends, {S.name}: goes on in {o[1]:.0f} of {o[0]:.0f}, by local chance {d[1] / max(d[0], 1):.0%}")


if __name__ == "__main__":
    SETS = [gulf(), oregon(), norway()]
    {"count": count, "score": score, "none": lambda: None}[sys.argv[1]]()
