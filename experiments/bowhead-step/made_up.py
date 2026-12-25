"""Made-up whales: bouts of deep and shallow diving on a daily clock, read through the authors' steps and the picture."""
import sys
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import hilbert
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import DAY, joint_p, rank, shifted, unit, flat

N = 24 * 144                                     # 24 days of 10 minutes
COL = np.round(np.arange(1460) * 144 / DAY).astype(int).clip(0, N - 1)
W = ((0, 432), (1113, 1460))                     # the near windows in columns, 7.1 and 5.7 days
HOUR = np.arange(N) / 6.


def whale(rng):
    return dict(peak=rng.normal(15, 2.5), k=rng.uniform(0, 1.6), up=np.exp(rng.uniform(np.log(.02), np.log(.3))), dn=np.exp(rng.uniform(np.log(.02), np.log(.3))),
                deep=rng.uniform(120, 330), sh=rng.uniform(10, 50), fast=rng.uniform(0, .35))


def pair(rng, copy=0., case="clock", depth=False):
    """copy: rate per hour at which a whale takes over the other's state, near days only."""
    P = [whale(rng), whale(rng)]
    near = np.zeros(N, bool)
    for a, b in W:
        near[COL[a]:COL[b - 1] + 1] = True
    s = [rng.random() < .5, rng.random() < .5]
    S = np.zeros((2, N), bool)
    U = rng.random((N, 2, 2))
    common = rng.normal(0, 4, 26)
    k = np.zeros((2, N))
    for w in (0, 1):
        peak = P[w]["peak"] + (common[np.arange(N) // 144] if case in ("day", "strong day") else 0)
        force = np.linspace(1.8, .3, N) if case == "season" else np.where(near, 1., 3.) if case == "middle" and w else 1.
        k[w] = (P[w]["k"] + 1.5 * (case == "strong day")) * force * np.cos((HOUR - peak) * np.pi / 12)
    for i in range(N):
        new = list(s)
        for w in (0, 1):
            h = (P[w]["dn"] * np.exp(-k[w, i]) if s[w] else P[w]["up"] * np.exp(k[w, i])) / 6
            if U[i, w, 0] < h:
                new[w] = not s[w]
            if copy and near[i] and (w or case != "one-way") and s[w] != s[1 - w] and U[i, w, 1] < copy / 6:
                new[w] = s[1 - w]
        s = new
        S[:, i] = s
    out = []
    for w in (0, 1):
        p = P[w]
        lev = np.where(S[w], p["deep"] * np.exp(rng.normal(0, .12, N)), p["sh"] * np.exp(rng.normal(0, .4, N)))
        lev[(rng.random(N) < p["fast"] / 2) & S[w]] = p["sh"]
        v = median_filter(lev, 13)               # two hours, as in the article
        z = np.exp(1j * np.angle(hilbert(v - v.mean())))
        z = uniform_filter1d(z.real, 15) + 1j * uniform_filter1d(z.imag, 15)   # a dot is about 2.5 hours wide on the page
        out.append((unit(z[COL]), v[COL]) if depth else unit(z[COL]))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1])
    cases = [("clock only", 0, "clock"), ("clock, shared season", 0, "season"), ("clock, stricter middle days", 0, "middle"),
             ("copies within 4 h", .25, "clock"), ("copies within 2 h", .5, "clock"), ("copies within 1 h", 1., "clock"),
             ("copies within 2 h, stricter middle", .5, "middle"), ("copies within 1 h, stricter middle", 1., "middle"),
             ("no link, shared day cause", 0, "day"), ("no link, strong shared day cause", 0, "strong day"),
             ("one whale copies within 4 h", .25, "one-way"), ("copies within 8 h", .125, "clock"), ("copies within 16 h", .0625, "clock")]
    if len(sys.argv) > 2:
        cases = cases[int(sys.argv[2]):]
    print("case | runs | p<=.02 | p<=.03 | p<=.05 | p>.20 | lock true day | lock wrong days | flat stretch, days | wrong days at least as flat")
    for name, c, case in cases:
        rng = np.random.default_rng(20261225)
        p, t, o, f, q = [], [], [], [], []
        m = n if c == 0 and "day" not in case else n // 3
        for j in range(m):
            a, b = pair(rng, c, case)
            v = [shifted(a, b, *w) for w in W]
            p.append(joint_p([rank(x) for x in v]))
            t += [x[0] for x in v]
            o += [np.median([y for k, y in x.items() if k]) for x in v]
            if j < 60:
                fl = {k: flat(a[max(0, -k * DAY):1460 - max(0, k * DAY)], b[max(0, k * DAY):1460 - max(0, -k * DAY)]) for k in range(-8, 9, 2)}
                f.append(fl[0]); q.append(np.mean([fl[k] >= fl[0] for k in fl if k]))
        p = np.array(p)
        print(f"{name} | {m} | {np.mean(p <= .02):.3f} | {np.mean(p <= .03):.3f} | {np.mean(p <= .05):.3f} | {np.mean(p > .2):.3f} | {np.median(t):.2f} | {np.median(o):.2f} | {np.median(f):.1f} | {np.mean(q):.2f}", flush=True)
