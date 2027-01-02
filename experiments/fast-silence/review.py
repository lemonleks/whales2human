"""The third addition of plan.md: checks 8 to 11, after the review of 1 January 2027.

    python3 review.py read OUT.csv        checks 8 and 10: fetches the sound around 42 moments again. No sound is kept
    python3 review.py score IN.csv        checks 8 to 10
    python3 review.py hour [N]            check 11, N made-up worlds a line (300)"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ARGS = sys.argv[1:]
sys.argv = [sys.argv[0], "none"]
import after                                                                       # noqa: E402

fast, js, sound, E = after.fast, after.js, after.sound, after.E
LAST = {(t[0], t[4]): t[6] for t in sound.ends()}                                  # direction at the end, as in ends-sound.csv
OVERLAP = .06                                                                      # two beams of .03


def moments():
    """the moments of after.py with the names of the whales, so that the directions at the end can be looked up"""
    F, lab = after.gulf_ends()
    size = {t[:2]: t[2:4] for t in sound.ends()}
    out = []
    for (f, day, x, y, z, ids), c in zip(F, lab):
        site, name = f.split("/")
        a, s = js.start(name), [LAST.get((site, k)) for k in ids]
        for i in range(len(x)):
            if c[i] is not True:
                continue
            if all(abs(y[i] - y[j]) > 300 for j in range(len(x)) if j != i):
                out.append(("single", site, name, *size[site, name], y[i] - a, y[i] - a, (ids[i], ids[i]), (s[i], s[i]), (z[i], z[i])))
            for j in range(i):
                if c[j] is True and abs(z[i] - z[j]) >= js.APART and min(y[i], y[j]) - max(x[i], x[j]) >= 300 and abs(y[i] - y[j]) <= 120:
                    p, q = (i, j) if y[i] <= y[j] else (j, i)
                    out.append(("joint", site, name, *size[site, name], y[p] - a, y[q] - a, (ids[p], ids[q]), (s[p], s[q]), (z[p], z[q])))
    return out


def one(m):
    """minute by minute: clicks elsewhere in three ways, the background, and how far one train repeats the other, beside moved trains"""
    import soundfile as sf
    vla, tracks, noise = (fast.module(n, E / p) for n, p in (("vla", "gulf-pace/vla.py"), ("tracks", "gulf-pace/tracks.py"), ("noise", "joint-silence/noise.py")))
    kind, site, name, path, size, t1, t2, ids, end, mid = m
    fs, far = int(vla.FS), noise.Far(noise.URL + path, size)
    f = sf.SoundFile(far)
    R = {"end": [], "both": [], "wide": [], "back": [], "echo_end": [], "echo_mid": []}
    share = lambda u, v: max(tracks.most(u, v), tracks.most(v, u)) / min(len(u), len(v))
    for minute, start in [(k, t1 + 60 * k) for k in range(-6, 0)] + [(k, t2 + 60 * k) for k in range(1, 6)]:       # -1 is the last minute before the first end
        if minute == -1 and kind == "single":
            continue
        try:
            f.seek(int(start * fs))
            x = f.read(60 * fs, dtype="float32", always_2d=True)
        except sf.LibsndfileError:
            far.seek(0)
            f = sf.SoundFile(far)
            continue
        d, n = vla.clicks(x)
        s = tracks.sine(d) if len(d) else np.zeros(0)
        off = lambda C, w: int(np.all([abs(s - c) >= w for c in C], 0).sum())
        if minute != -1:
            R["end"].append((minute, off(end, .05)))
            R["both"].append((minute, off(end + mid, .05)))
            R["wide"].append((minute, off(end, .10)))
            R["back"].append((minute, float(20 * np.log10(np.median(n[:, 1])))))
        if kind == "joint" and minute < 0 and len(d):
            for key, C in (("echo_end", end), ("echo_mid", mid)):
                p, q = (np.sort(d[abs(s - c) <= .03, 0].astype(float)) for c in C)
                if min(len(p), len(q)) >= 10:
                    R[key].append((minute, len(p), len(q), share(p, q), float(np.mean([share(p, np.sort((q + h) % 60)) for h in (20, 30, 40, 50)]))))
    return [kind, site, name, f"{t1:.0f}", f"{t2:.0f}", *ids, *(f"{v:.4f}" for v in (*end, *mid)), *(json.dumps(v) for v in R.values())]


def read(path):
    M = moments()
    with ProcessPoolExecutor(2) as p, open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("kind site file first_end second_end whale_1 whale_2 end_1 end_2 mid_1 mid_2 elsewhere_end elsewhere_both elsewhere_wide background echo_end echo_mid".split())
        for r in p.map(one, M):
            w.writerow(r)
            f.flush()


# ---- pairs that may not count: a yes or no for each two hunts of a block
plain = fast.tab


def tab(S, b, y, near=None, lag=None):
    if not hasattr(b, "clear"):
        return plain(S, b, y, near, lag)
    i, j = np.triu_indices(len(b.x), 1)
    m = (abs(b.z[i] - b.z[j]) >= S.apart - 1e-9) & b.clear[i, j]
    i, j = i[m], j[m]
    p = np.minimum(y[:, i], y[:, j]) - np.maximum(b.x[i], b.x[j]) >= 300
    return p.sum(1), (p & (abs(y[:, i] - y[:, j]) <= (near or S.near))).sum(1)


fast.tab = tab


def cut(S, keep):
    out = []
    for b, k in zip(S.blocks, keep):
        k = np.asarray(k, bool)
        if k.sum() > 1:
            c = fast.Block(b.group, b.x[k], b.y[k], b.z[k], b.ok)
            c.clear = b.clear[np.ix_(k, k)]
            out.append(c)
    return fast.Set(S.name, out, S.near, S.cell, S.least, S.apart, S.step, S.deal)


def score(path):
    R = list(csv.DictReader(open(path)))
    for q in R:
        for k in ("elsewhere_end", "elsewhere_both", "elsewhere_wide", "background", "echo_end", "echo_mid"):
            q[k] = json.loads(q[k])
        q["ambiguous"] = q["kind"] == "joint" and abs(float(q["end_1"]) - float(q["end_2"])) < OVERLAP
    side = lambda q, k: [np.median([v for m, v in q[k] if (m < 0) == s]) if any((m < 0) == s for m, _ in q[k]) else np.nan for s in (True, False)]
    left = lambda q, k: side(q, k)[1] / side(q, k)[0] if side(q, k)[0] >= 10 else np.nan
    rise = lambda q: side(q, "background")[1] - side(q, "background")[0]
    J, L = ([q for q in R if q["kind"] == k] for k in ("joint", "single"))
    print("8. What is left of the clicks from elsewhere after the ends, and the rise of the background. Middle values (quartiles)")
    for text, T in (("12 pairs", J), ("pairs without ambiguous ones", [q for q in J if not q["ambiguous"]]), ("single ends", L)):
        W = []
        for k in ("elsewhere_end", "elsewhere_both", "elsewhere_wide"):
            v = np.array([left(q, k) for q in T])
            W.append(f"{k[10:]} {np.nanmedian(v):.2f} ({np.nanpercentile(v, 25):.2f} to {np.nanpercentile(v, 75):.2f}, {(~np.isnan(v)).sum()} told)")
        print(f"   {text}, {len(T)}: {', '.join(W)}, background {np.nanmedian([rise(q) for q in T]):+.2f} dB")
    print("   each pair: directions at the end, elsewhere before and after (end, both, wide), background; 10. echo: excess over moved trains, minutes told")
    F, lab = after.gulf_ends()
    out = set()
    for q in J:
        X = {}
        for k in ("echo_end", "echo_mid"):
            v = q[k]
            X[k] = (np.median([a[3] for a in v]) - np.median([a[4] for a in v]), len(v)) if v else (np.nan, 0)
        if X["echo_end"][0] >= .15 and not q["ambiguous"]:
            out.add((q["site"], q["whale_1"], q["whale_2"]))
        print(f"   {q['site']}/{q['file']} {q['first_end']} and {q['second_end']} s, {float(q['end_1']):+.3f} and {float(q['end_2']):+.3f} (middle {float(q['mid_1']):+.3f} and {float(q['mid_2']):+.3f}){' AMBIGUOUS' if q['ambiguous'] else ''}: "
              + ", ".join("{:.0f} to {:.0f}".format(*side(q, k)) for k in ("elsewhere_end", "elsewhere_both", "elsewhere_wide")) + f"; {rise(q):+.1f} dB; echo {X['echo_end'][0]:+.3f} in {X['echo_end'][1]}, with middle directions {X['echo_mid'][0]:+.3f} in {X['echo_mid'][1]}")
    print(f"10. may be a whale and its echo, excess .15 or more with the directions at the end, ambiguous pairs aside: {len(out)}")
    S = fast.gulf()
    S.step = 30.
    both = near = 0
    for b, (f, day, x, y, z, ids) in zip(S.blocks, F):
        assert len(b.x) == len(x) and np.allclose(b.y, y)
        site = f.split("/")[0]
        s = np.array([LAST.get((site, k), np.nan) for k in ids])
        b.clear = ~(abs(s[:, None] - s[None]) < OVERLAP)
        for i in range(len(ids)):
            for j in range(len(ids)):
                if (site, ids[i], ids[j]) in out or (site, ids[j], ids[i]) in out:
                    b.clear[i, j] = False
    print("9. ambiguous pairs out")
    say = lambda U, **k: fast.text(fast.result(*fast.count_local(U, **k)[1:]))
    print("   no vote, all ends as planned, on 30 s:", say(S))
    keep = [[c is True or c == "alone" for c in k] for k in lab]
    T = cut(S, keep)
    print("   confirmed ends alone:", say(T))
    G, D = sorted({b.group for b in T.blocks}), []
    for g in G:
        r = fast.result(*fast.count_local(cut(S, [[c and b.group != g for c in k] for b, k in zip(S.blocks, keep)]), draws=1200)[1:])
        D.append((r["e"], r["lo"], g))
    print(f"   one day left out: {min(D)[0]:+.1f} ({min(D)[1]:+.1f}) without {min(D)[2]} to {max(D)[0]:+.1f}, lower end above 0 in {sum(q[1] > 0 for q in D)} of {len(D)}")
    total = lambda U: np.sum([np.array(fast.tab(U, b, b.y[None]))[:, 0] for b in U.blocks], 0)
    rng, O = np.random.default_rng(11), total(T)
    day = np.array([b.group for b, k in zip(S.blocks, lab) for c in k if c != "alone"])
    flat, more = np.array([c is True for k in lab for c in k if c != "alone"]), []
    for _ in range(2000):
        new = flat.copy()
        for g in np.unique(day):
            new[day == g] = rng.permutation(new[day == g])
        it = iter(new)
        a = total(cut(S, [[True if c == "alone" else next(it) for c in k] for k in lab]))
        more.append(a[1] / max(a[0], 1))
    print(f"   labels dealt anew within days: as high as {O[1]:.0f} of {O[0]:.0f} in {np.mean(np.array(more) >= O[1] / O[0]):.1%} of 2000")
    up = {(q["site"], q["whale"]): float(q["background_after"]) - float(q["background_before"]) if q["background_after"] and q["background_before"] else np.nan for q in csv.DictReader(open(after.HERE / "after-ends.csv"))}
    for dB in (1, 2, 3):
        quiet = [[c and not up.get((f[0].split("/")[0], i), np.nan) >= dB for c, i in zip(k, f[5])] for k, f in zip(keep, F)]
        print(f"   confirmed ends, without those in a rise of {dB} dB or more:", say(cut(S, quiet)))


LAGS = ((0, 120.001), (0, 300.001), (300.001, 900.001))


def beyond(S, draws, seed):
    """pairs beyond dealt hunts at three distances, for 100 pairs heard at once"""
    rng, o, n = np.random.default_rng([seed, 77]), np.zeros(3), 0
    for b in S.blocks:
        y = np.stack([b.y] + [S.deal(b, b.y.copy(), rng) for _ in range(draws)])
        c = plain(S, b, y, lag=LAGS)
        o += c[:, 0] - c[:, 1:].mean(1)
        n += plain(S, b, b.y[None])[0][0]
    return 100 * o / n


def hours(S, size, false, rng, tau=60.):
    """nobody follows. All clocks of a block run faster and slower together by exp(size * u), u wanders over about tau minutes. A share `false` of the hunts keeps its own clock"""
    out = []
    for b in S.blocks:
        own = S.deal(b, b.y.copy(), rng)
        g = np.arange(b.x.min() - 60, own.max() + 6 * 3600, 30.)
        a, n = np.exp(-.5 / tau), rng.standard_normal(len(g))
        u = [n[0]]
        for v in n[1:]:
            u.append(a * u[-1] + (1 - a * a) ** .5 * v)
        A = np.r_[0, np.cumsum(np.exp(size * np.array(u) - size ** 2 / 2)[:-1] * 30)]
        y = np.where(rng.random(len(own)) < false, own, np.interp(np.interp(b.x, g, A) + own - b.x, A, g))
        k = (y - b.x >= S.least) & b.ok(y)
        if k.sum() > 1:
            c = fast.Block(b.group, b.x[k], y[k], b.z[k], b.ok)
            if hasattr(b, "four"):
                c.four, c.day = b.four[k], b.day
            out.append(c)
    return fast.Set(S.name, out, S.near, S.cell, S.least, S.apart, S.step, S.deal)


def task(a):
    size, false, seed = a
    rng = np.random.default_rng([seed, int(1000 * size), int(100 * false), 5536])
    return [beyond(hours(S, size, false, rng), 60, seed) for S in (fast.gulf(), fast.oregon())]


def hour(N):
    real = [beyond(S, 2000, 1) for S in (fast.gulf(), fast.oregon())]
    print("11. Pairs beyond dealt hunts, for 100 pairs heard at once, ends up to 2, up to 5 and 5 to 15 minutes apart")
    for n, r in zip(("Gulf", "Oregon"), real):
        print(f"   real ends, {n}: " + ", ".join(f"{v:+.1f}" for v in r))
    for size, false in ((0., 0.), (.5, 0.), (1., 0.), (1., .5)):
        with ProcessPoolExecutor(2) as p:
            Q = np.array(list(p.map(task, [(size, false, s) for s in range(N)], chunksize=5)))
        for k, n in enumerate(("Gulf", "Oregon")):
            print(f"   shared hour of size {size:g}{', half of the ends false' if false else ''}, {n}: " + ", ".join(f"{np.median(Q[:, k, i]):+.1f} (as low as real in {np.mean(Q[:, k, i] <= real[k][i]):.0%}, as high in {np.mean(Q[:, k, i] >= real[k][i]):.0%})" for i in range(3)), flush=True)


if __name__ == "__main__":
    {"read": lambda: read(ARGS[1]), "score": lambda: score(ARGS[1]), "hour": lambda: hour(int(ARGS[1]) if len(ARGS) > 1 else 300)}[ARGS[0]]()
