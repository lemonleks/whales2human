"""Trials asked for in review, all chosen AFTER the score of plan.md was known.

    python3 -I experiments/goat-calls/review_trials.py FILE [studies a row, 300]

1. What the 45 real calls themselves allow: scatter, ranges, and what they would have shown had each one stopped the herd.
2. Made-up calls that STOP the herd (the companions stand still from the call until 120 s after the last call of the bout),
   instead of adding metres. With errors: 11.3% of calls missed by the detector, one clock error for each goat and date
   (normal, 6.7 s, at most 34 s). A missed call still stops the herd, also inside "silent" moments.
3. T-2629's pair measure, each made-up call working from its own moment on, as that page did after its own repair.
"""
import importlib.util
import pathlib
import sys

import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("posthoc", pathlib.Path(__file__).resolve().parent / "posthoc.py")
Q = importlib.util.module_from_spec(spec)
sys.modules["posthoc"] = Q
spec.loader.exec_module(Q)
S = Q.S
MISSED, CLOCK, WORST = .113, 6.7, 34.0


def ready(day, h):
    """Which companions count at every row (as in score.herd), their gapless walk and their last 60 s."""
    P = day["P"]
    n, m, _ = P.shape
    have = ~np.isnan(P[:, :, 0])
    b6, b12 = S.V.back(P, 6), S.V.back(P, 12)
    known = have.copy()
    known[:, 30:] &= have[:, :-30]
    known[:, :30] = False
    known[:, :-S.W] &= have[:, S.W:]
    known[:, -S.W:] = False
    known &= ~np.isnan(b6[:, :, 0]) & ~np.isnan(b12[:, :, 0])
    F = P.copy()
    for j in range(n):
        ok = have[j]
        for c in (0, 1):
            F[j, :, c] = np.interp(np.arange(m), np.flatnonzero(ok), P[j, ok, c]) if ok.any() else 0
    step = np.zeros_like(F)
    step[:, :-1] = F[:, 1:] - F[:, :-1]
    h["step"], h["known"], h["P"], h["b6"] = step, known, P, b6


def stand(h, spans):
    """State and act of every row if the companions stood still in these spans (seconds). Places stay as they were."""
    m = h["m"]
    f = np.zeros(m)
    edge = np.arange(m) * 10.0
    for a, b in spans:
        f = np.maximum(f, np.clip(np.minimum(b, edge + 10) - np.maximum(a, edge), 0, 10) / 10)
    c = np.concatenate([np.zeros((S.N, 1, 2)), np.cumsum(h["step"] * f[None, :, None], 1)], 1)      # walk that did not happen
    F = np.concatenate([[0], np.cumsum(f)])
    i, t = h["i"], h["t"]
    hit = np.flatnonzero(F[t + S.W] - F[np.maximum(0, t - 30)] > 0)
    z, y = h["z"].copy(), h["y"].copy()
    if not len(hit):
        return z, y
    i, t = i[hit], t[hit]
    k = h["known"][:, t].T.copy()
    k[np.arange(len(t)), i] = False
    cnt = k.sum(1)
    pos = np.where(k[:, :, None], h["P"][:, t].transpose(1, 0, 2), 0)
    u = h["P"][i, t] - pos.sum(1) / cnt[:, None]
    u /= S.V.size(u)[:, None]
    lost = lambda a, b: c[:, b].transpose(1, 0, 2) - c[:, a].transpose(1, 0, 2)
    tow = lambda v: ((v * k[:, :, None]).sum(1) / cnt[:, None] * u).sum(1)
    y[hit] -= tow(lost(t, t + S.W))
    for col, back in ((5, 6), (6, 12), (7, 30)):
        z[hit, col] -= tow(lost(t - back, t))
    walk = S.V.size(np.where(k[:, :, None], h["b6"][:, t].transpose(1, 0, 2) - lost(t - 6, t), 0))
    z[hit, 8] = np.sqrt((walk * k).sum(1) / cnt)
    z[hit, 9] = ((walk > 5) & k).sum(1) / cnt
    return z, y


def spans_of(calls):
    """From the first call of a bout until 120 s after its last one."""
    out = []
    for s, _ in sorted(calls):
        if out and s - out[-1][1] <= 0:
            out[-1][1] = s + 120
        else:
            out.append([s, s + 120])
    return out


def trial(H, days, share, errors, seed):
    """One made-up study. share: how many of the bouts stop the herd (None: nobody hears them)."""
    g = np.random.default_rng(seed)
    fake = S.invent(H, days, "state", g)
    G, sil, gain = [], [], []
    for f, h in zip(fake, H):
        off = np.clip(g.normal(0, CLOCK, S.N), -WORST, WORST)
        marked = [(s + off[i], i) for s, i in f if g.random() >= MISSED] if errors else f
        sil.append(S.fake_silence([(max(0, s), i) for s, i in marked], h))
        works = [x for x in spans_of(f) if g.random() < share] if share else []
        z, y = stand(h, works) if works else (h["z"], h["y"])
        G.append({**h, "z": z, "y": y})
    rows = S.herd_rows(G, sil)[0]
    before = S.herd_rows(G, [S.mirrors(x)[0] for x in sil])[0]
    real = np.array([H[int(d)]["y"][int(c)] for d, c in zip(rows[:, 0], rows[:, 6])])
    return [S.extra(rows), 0, len(rows), 0, 0, 0, 0, S.extra(before), 0, S.without_heaviest(rows), (rows[:, 3] - real).mean(),
            slope(rows)]


def slope(r):
    """How many metres the herd really walks for each metre expected. 1: calls change nothing. 0: every call stops the herd."""
    return np.polyfit(r[:, 4], r[:, 3], 1)[0]


def main():
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    days = S.load(sys.argv[1])
    H, T = S.prepare(days)
    real = [h["real"] for h in H]
    S.hazard(H, real)
    for d, h in zip(days, H):
        ready(d, h)
    rows = S.herd_rows(H, real)[0]
    seen, x = S.extra(rows), rows[:, 3] - rows[:, 4]

    print("1. The 45 real calls")
    d = rows[:, 0].astype(int)
    k = len(x)
    by = np.array([(x[d == q] - x.mean()).sum() for q in sorted(set(d))])
    se1, se2 = x.std(ddof=1) / k ** .5, (by ** 2).sum() ** .5 / k
    print(f"   scatter {x.std(ddof=1):.1f} m a call; extra {seen:.2f} m; 95% range from the calls {seen - 2.015 * se1:.1f} to {seen + 2.015 * se1:.1f}, "
          f"from the {len(by)} dates {seen - 2.306 * se2:.1f} to {seen + 2.306 * se2:.1f}")
    g = np.random.default_rng([S.SEED, 60])
    print("   studies that would show as little as seen, if the scatter is that of the real calls (drawn from them; from whole dates):")
    c1 = g.choice(x - x.mean(), (100000, k)).mean(1)
    sums, num = np.array([(x[d == q] - x.mean()).sum() for q in sorted(set(d))]), np.array([(d == q).sum() for q in sorted(set(d))])
    w = g.integers(0, len(num), (100000, len(num)))
    c2 = sums[w].sum(1) / num[w].sum(1)
    for m in (2.5, 5, 7.5, 10):
        print(f"     pull {m:4.1f} m: {np.mean(m + c1 <= seen):6.1%}  {np.mean(m + c2 <= seen):6.1%}")
    lone = []
    for a in range(200):
        r = S.herd_rows(H, real, [Q.one(day, h, np.random.default_rng([S.SEED, 61, a])) for day, h in zip(days, H)])[0]
        lone.append((r[:, 3] - r[:, 4]).std(ddof=1))
    print(f"   scatter of one companion drawn by lot (200 draws): {np.median(lone):.1f} m a call")
    e = rows[:, 4]
    print(f"   expected walk: mean {e.mean():.1f}, middle {np.median(e):.1f}; without one date {min(e[d != q].mean() for q in set(d)):.1f} to {max(e[d != q].mean() for q in set(d)):.1f}")
    print(f"   seen walk for each metre expected: {slope(rows):.2f}; without one date {min(slope(rows[d != q]) for q in set(d)):.2f} to {max(slope(rows[d != q]) for q in set(d)):.2f}")
    out = {1: [], .5: []}
    for share in out:
        for a in range(500):
            g = np.random.default_rng([S.SEED, 62, a])
            r = rows.copy()
            for q, (h, day) in enumerate(zip(H, days)):
                off = np.clip(g.normal(0, CLOCK, S.N), -WORST, WORST)
                y = stand(h, [s for s in spans_of([(s - off[i], i) for s, i in day["C"]]) if g.random() < share])[1]
                r[d == q, 3] = y[r[d == q, 6].astype(int)]
            out[share].append((S.extra(r), slope(r)))
        v = np.array(out[share])
        print(f"   had {'every' if share == 1 else 'half'} of these bouts stopped the herd, with clock errors: extra {np.median(v[:, 0]):.1f} m "
              f"({np.percentile(v[:, 0], 2.5):.1f} to {np.percentile(v[:, 0], 97.5):.1f}), walk for each metre expected {np.median(v[:, 1]):.2f}", flush=True)

    print(f"\n2. Made-up calls that stop the herd, {n} studies a row, limits from {S.NULL} studies as planned")
    null = np.array([S.study(H, None, days, "state", 0, np.random.default_rng([S.SEED, 9, a])) for a in range(S.NULL)], float)
    print("state counts | bouts that stop the herd | errors | calls  metres gained  extra shown (middle 95%) |   YES     NO  undecided | as little as seen | walk for each metre expected (middle 95%), as high as seen", flush=True)
    was = [h["state"].copy() for h in H]
    for f in (1, 1.5, 2):
        for h, s in zip(H, was):
            h["state"] = s * f
        for share, errors in ((None, True), (.5, True), (1, True)) + (((1, False),) if f == 1 else ()):
            r = np.array([trial(H, days, share, errors, [S.SEED, 63, a]) for a in range(n)], float)
            say = [S.decide(v, null)["says"] for v in r]
            print(f"   x{f:<3} | {'none' if share is None else 'half' if share == .5 else 'all':4s} | {'yes' if errors else 'no ':3s} | {r[:, 2].mean():5.1f} {r[:, 10].mean():6.1f} "
                  f"{np.median(r[:, 0]):6.1f} ({np.percentile(r[:, 0], 2.5):.1f} to {np.percentile(r[:, 0], 97.5):.1f}) | {say.count('yes') / n:6.1%} {say.count('no') / n:6.1%} "
                  f"{say.count('undecided') / n:6.1%} | {np.mean(r[:, 0] <= seen):6.1%} | {np.median(r[:, 11]):.2f} ({np.percentile(r[:, 11], 2.5):.2f} to "
                  f"{np.percentile(r[:, 11], 97.5):.2f}) {np.mean(r[:, 11] >= slope(rows)):6.1%}", flush=True)
    for h, s in zip(H, was):
        h["state"] = s

    print(f"\n3. T-2629's pair measure, each made-up call working from its own moment on, {n} studies a row")
    def pair(plant, seed):
        g = np.random.default_rng(seed)
        fake = S.invent(H, days, "state", g)
        voice, act = [], []
        for f, t, day in zip(fake, T, days):
            first = S.V.voices(f, t["n"], t["m"])[0]
            voice.append((first, S.V.voices(sorted(f + day["C"]), t["n"], t["m"])[1]))
            y = (t["best"] >= S.V.COME).astype(float)
            base = y.mean()
            works = 2 * g.integers(2, size=first.shape)
            luck = g.random((t["n"], t["n"], t["m"]))
            for a in range(S.W):
                e = np.minimum(t["t"] + a, t["m"] - 1)
                hit = first[t["i"], e] & (t["t"] + a < t["m"])
                p = (plant - 1) * base * works[t["i"], e] * (1 - a / S.W) / (1 - base)
                y[hit & (luck[t["i"], t["j"], e] < p)] = 1
            act.append(y)
        r = S.pair_rows(T, voice, act=act)
        return S.V.ratio(r), len(r), r[:, 3].sum(), S.V.flip(S.V.total(r, len(H)), g)
    u = np.array([pair(1, [S.SEED, 64, a]) for a in range(500)])
    v = [S.V.voices(day["C"], t["n"], t["m"]) for day, t in zip(days, T)]
    r = S.pair_rows(T, v)
    print(f"   real: ratio {S.V.ratio(r):.2f}, pairs {len(r)}, came {r[:, 2].sum():.0f}, expected {r[:, 3].sum():.1f}")
    for plant in (1, 1.5, 2):
        q = np.array([pair(plant, [S.SEED, 65, a]) for a in range(n)])
        print(f"   planted {plant}: ratio {np.median(q[:, 0]):.2f}, expected acts {q[:, 2].mean():.1f}, noticed in {np.mean([S.above(a, u[:, 0]) <= .05 for a in q[:, 0]]):.1%}, "
              f"by dates {np.mean(q[:, 3] <= .05):.1%}", flush=True)


if __name__ == "__main__":
    main()
