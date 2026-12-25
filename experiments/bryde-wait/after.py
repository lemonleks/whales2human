"""Checks chosen AFTER the score. They try to break the result and to see its shape. They do not change the verdict.

usage: python3 -I after.py CALLS_CSV      (numpy; bryde.py must lie in the same folder)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bryde as b

R = 200                      # made-up worlds


def edge(tr, km=(3, 45), top=60, seen=False):
    """Every two calls of two whales at most 2 min apart, once: time between them, travel time of the sound"""
    out = []
    for i, j in b.overlapping(tr):
        if i > j:
            continue
        ta, xa, ya = tr[i]
        tb, xb, yb = tr[j]
        d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
        for k in np.flatnonzero((d >= km[0]) & (d < km[1])):
            for m in np.flatnonzero(np.abs(ta - tb[k]) < 120):
                out.append((abs(ta[m] - tb[k]), d[k] / b.C, i * 1000 + j))
    return np.array(out, float).reshape(-1, 3)


def due_edge(tr, rng, f, n=R):
    return np.array([f(edge(b.moved(tr, rng))) for _ in range(n)])


def gaps(tr, lo=0, hi=90):
    """Gaps between a listener's calls in which a neighbour's call (3-45 km) arrived and the listener was then due within lo..hi s.
    Due = last call + usual gap (middle of the two gaps before and the two after). Returns gap / usual and wait after arrival."""
    out = []
    for i in range(len(tr)):
        ta, xa, ya = tr[i]
        arr = []
        for a, j in ((i, j) for i2, j in LINK[id(tr)] if i2 == i for a in (0,)):
            tb, xb, yb = tr[j]
            d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
            arr.append((tb + d / b.C)[(d >= 3) & (d < 45)])
        if not arr:
            continue
        arr = np.sort(np.concatenate(arr))
        g = np.diff(ta)
        for k in range(len(g)):
            near = np.r_[g[max(k - 2, 0):k], g[k + 1:k + 3]]
            if len(near) < 3:
                continue
            u = np.median(near)
            z = arr[(arr > ta[k]) & (arr < ta[k + 1])]
            z = z[(ta[k] + u - z >= lo) & (ta[k] + u - z < hi)]
            if len(z):
                out.append((g[k] / u, ta[k + 1] - z[0], u))
    return np.array(out, float).reshape(-1, 3)


LINK = {}


def with_links(tr):
    LINK.clear()
    LINK[id(tr)] = b.overlapping(tr)
    return tr


def dead(tr, X, reach, block, need=6):
    """Each recorder is deaf for X s after another whale's call from up to `block` km has arrived. A call stays if `need` recorders within reach catch it."""
    keep = [np.ones(len(t), bool) for t, _, _ in tr]
    A = [np.hypot(x[:, None] - b.GRID[:, 0], y[:, None] - b.GRID[:, 1]) for _, x, y in tr]
    for i in range(len(tr)):
        t = tr[i][0]
        arr, ok = t[:, None] + A[i] / b.C, A[i] <= reach
        alone = ok.sum(1)
        for i2, j in b.overlapping(tr):
            if i2 != i:
                continue
            u = tr[j][0]
            for k in range(len(t)):
                m = np.flatnonzero(np.abs(u - t[k]) < X + 40)
                if len(m):
                    lag = arr[k] - (u[m, None] + A[j][m] / b.C)
                    ok[k] &= ~((lag > 0) & (lag < X) & (A[j][m] <= block)).any(0)
        keep[i] = (ok.sum(1) >= need) | (alone < need)
        keep[i][[0, -1]] = True
    return [(t[k], x[k], y[k]) for (t, x, y), k in zip(tr, keep)], 1 - np.mean(np.concatenate(keep))


QUIET = [0, .9, .9, .9, .9, .9, .8, .8, .8, .6, .6, .6, .58, .58, .58, .4, .4, .4]    # share put off, 5 s steps from arrival, read off part 1


def late(tr, rng):
    """A listener due in the quiet 90 s puts the call off by 10 to 60 s and tries again. Its later gaps are its own."""
    new = list(tr)
    for g in b.groups(tr):
        made, due = {i: [] for i in g}, {i: (tr[i][0][0], 0) for i in g}
        while due:
            i = min(due, key=lambda z: due[z][0])
            now, k = due[i]
            t, x, y = tr[i]
            px, py, stay = np.interp(now, t, x), np.interp(now, t, y), 1.
            for j in g:
                for s, u, v in (made[j][-3:] if j != i else ()):
                    d = np.hypot(px - u, py - v)
                    lag = now - s - d / b.C
                    if 3 <= d < 45 and 0 <= lag < 90:
                        stay *= 1 - QUIET[int(lag // 5)]
            if rng.random() > stay:
                due[i] = (now + rng.uniform(10, 60), k)
                continue
            made[i].append((now, px, py))
            if k + 1 < len(t):
                due[i] = (now + t[k + 1] - t[k], k + 1)
            else:
                del due[i]
        for i in g:
            new[i] = tuple(np.array(z) for z in zip(*made[i]))
    return new


def main(path):
    tr = b.load(path)
    rng = np.random.default_rng(1)

    print("1. every two calls of two whales 3 to 45 km apart, once: seconds between the calls less the travel time of the sound")
    bins = np.r_[-30, -20, -10, 0, 5, 10, 20, 30, 45, 60, 75, 90]
    f = lambda e: np.histogram((e[:, 0] - e[:, 1])[e[:, 0] < 120], bins)[0]
    o, due = f(edge(tr)), due_edge(tr, rng, f).mean(0)
    for k in range(len(bins) - 1):
        print(f"   {bins[k]:4d} to {bins[k + 1]:3d}: {o[k]:3d} seen, {due[k]:5.1f} due, {o[k] / due[k]:.2f}")

    print("2. what sets the edge, the travel time or a fixed time? calls 0 to 60 s apart")
    def table(e, all_travel):
        T = all_travel
        out = {}
        for name, grid, g in (("travel time at speed", np.arange(.5, 6.01, .05), lambda v, tt: tt * b.C / v),
                              ("fixed seconds", np.arange(1, 41, .5), lambda v, tt: np.full(len(tt), v))):
            L = []
            for v in grid:
                w, W = g(v, e[:, 1]), np.minimum(g(v, T), 60)
                ins = e[:, 0] <= w
                n1, n2 = ins.sum(), (~ins).sum()
                L.append(n1 * np.log(max(n1, .5) / W.sum()) + n2 * np.log(max(n2, .5) / (60 - W).sum()))
            L = np.array(L)
            ok = grid[L > L.max() - 1.92]
            out[name] = (L.max(), grid[np.argmax(L)], ok.min(), ok.max())
        return out
    for km, skip in (((10, 45), None), ((3, 45), None), ((3, 45), 105106)):
        T = []
        for i, j in b.overlapping(tr):
            if i < j and i * 1000 + j != skip:
                (ta, xa, ya), (tb, xb, yb) = tr[i], tr[j]
                d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
                T.append(d[(tb > ta[0]) & (tb < ta[-1]) & (d >= km[0]) & (d < km[1])] / b.C)
        T = np.concatenate(T)
        e = edge(tr, km)
        e = e[(e[:, 0] < 60) & (e[:, 2] != skip)]
        print(f"   {km[0]} to {km[1]} km{', without tracks 105 and 106 (see 5)' if skip else ''}: {len(e)} pairs of calls, {np.sum(e[:, 0] <= e[:, 1])} closer in time than sound can travel")
        for name, (L, v, lo, hi) in table(e, T).items():
            print(f"      {name}: best {v:.2f}, log likelihood {L:.1f}")
        D, pairs = [], np.unique(e[:, 2])
        for _ in range(1000):
            q = table(np.concatenate([e[e[:, 2] == p] for p in rng.choice(pairs, len(pairs))]), T)
            D.append((q["travel time at speed"][1], q["travel time at speed"][0] - q["fixed seconds"][0]))
        D = np.array(D)
        print(f"      whole pairs drawn again 1000 times: speed {np.percentile(D[:, 0], 2.5):.2f} to {np.percentile(D[:, 0], 97.5):.2f} km/s; "
              f"travel time fits better than fixed seconds in {np.mean(D[:, 1] > 0):.3f}")

    print("3. lost or late? gaps in which the listener was due 0 to 90 s after an arrival (gap / its usual gap)")
    def line(name, tr):
        q = gaps(with_links(tr))
        print(f"   {name}: {len(q)} gaps; under 1.05 {np.mean(q[:, 0] < 1.05):.2f}, 1.05 to 1.6 {np.mean((q[:, 0] >= 1.05) & (q[:, 0] < 1.6)):.2f}, "
              f"1.6 to 2.4 {np.mean((q[:, 0] >= 1.6) & (q[:, 0] < 2.4)):.2f}, more {np.mean(q[:, 0] >= 2.4):.2f}; middle gap {np.median(q[:, 0]):.2f}, "
              f"middle wait after arrival {np.median(q[:, 1]):.0f} s")
        return q
    line("real", tr)
    line("link cut", b.moved(tr, rng))
    for X, reach, block in ((90, 12, 12), (90, 25, 25), (60, 12, 60), (90, 12, 60), (90, 25, 60)):
        S = []
        for _ in range(20):
            t2, lost = dead(b.moved(tr, rng), X, reach, block)
            q = b.rows(t2)
            g = gaps(with_links(t2))
            S.append((b.ratio(q), b.ratio(q, 5, 6), b.ratio(q, 8, 9), lost, np.mean((g[:, 0] >= 1.05) & (g[:, 0] < 1.6)), np.mean((g[:, 0] >= 1.6) & (g[:, 0] < 2.4))))
        S = np.mean(S, 0)
        print(f"   recorders deaf {X} s after a call, caught up to {reach} km, deafened from up to {block} km: ratio {S[0]:.2f}, neither has heard {S[1]:.2f}, first 10 s {S[2]:.2f}, "
              f"calls lost {S[3]:.2f}; gaps 1.05 to 1.6 {S[4]:.2f}, 1.6 to 2.4 {S[5]:.2f}")
    g = np.concatenate([np.diff(t) for t, _, _ in tr])
    print(f"   a whale's own gaps: {len(g)}, under 60 s {np.sum(g < 60)}, 60 to 90 s {np.sum(g < 90) - np.sum(g < 60)}, 90 to 120 s {np.sum(g < 120) - np.sum(g < 90)}, shortest {g.min():.0f} s")

    print("4. can deaf recorders give the same picture? calls 90 to 150 s after arrival, 10 to 45 km, and gaps of 1.6 or more usual gaps")
    def two(tr):
        g = gaps(with_links(tr))[:, 0]
        return b.ratio(b.rows(tr, win=(90, 150))), np.mean(g >= 1.6), np.mean((g >= 1.6) & (g < 2.4)), b.ratio(b.rows(tr)), np.median(g)
    real = two(tr)
    q = b.rows(tr, win=(90, 150))
    c = max((b.spread(q, k, rng) for k in (2, 3)), key=lambda z: z[1] - z[0])
    print(f"   real: {q[:, 0].sum():.0f} / {q[:, 1].sum():.1f} = {real[0]:.2f} ({c[0]:.2f} to {c[1]:.2f}); gaps of 1.6 or more {real[1]:.2f}, 1.6 to 2.4 {real[2]:.2f}; middle gap {real[4]:.2f}")
    for name, make in (("link cut", lambda: b.moved(tr, rng)),
                       ("recorders deaf 90 s, caught up to 12 km, deafened from 60 km", lambda: dead(b.moved(tr, rng), 90, 12, 60)[0]),
                       ("same, whales sharing a rhythm", lambda: dead(b.in_step(b.moved(tr, rng), rng), 90, 12, 60)[0])):
        W = np.array([two(make()) for _ in range(R)])
        print(f"   {name}, {R} worlds: calls 90 to 150 s {W[:, 0].mean():.2f} (95% {np.percentile(W[:, 0], 2.5):.2f} to {np.percentile(W[:, 0], 97.5):.2f}), as high as real {np.sum(W[:, 0] >= real[0])}; "
              f"gaps 1.6 to 2.4 {W[:, 2].mean():.2f}, as few as real {np.sum(W[:, 2] <= real[2])}; gaps of 1.6 or more {W[:, 1].mean():.2f}, as few as real {np.sum(W[:, 1] <= real[1])}; "
              f"middle gap {W[:, 4].mean():.2f}; quiet-time ratio {W[:, 3].mean():.2f}", flush=True)
    words = [b.verdict(dead(b.moved(tr, rng), 90, 12, 60)[0], rng, 199)["word"] for _ in range(50)]
    print(f"   what the frozen rule says of deaf recorders (90 s, 12 and 60 km), 50 worlds: 'wait' in {words.count('wait')}")

    print("4b. a cleaner base: whales that called alone, two of them put at the same hours. Nothing was ever lost to a neighbour in their tracks")
    met = {i for i, j in b.overlapping(tr)}
    lone = [tr[i] for i in range(len(tr)) if i not in met]
    def duos():
        o, out = rng.permutation(len(lone)), []
        for n in range(0, len(o) - 1, 2):
            (t1, x1, y1), (t2, x2, y2) = lone[o[n]], lone[o[n + 1]]
            m = round((t1[0] + t1[-1]) / 2 - (t2[0] + t2[-1]) / 2) + rng.integers(-900, 901)
            base = (n + 1) * 10 ** 6 - t1[0]                      # every duo at its own time, so that duos never meet
            out += [(t1 + base, x1, y1), (t2 + m + base, x2, y2)]
        return out
    print(f"   {len(lone)} lone tracks, {sum(len(t[0]) for t in lone)} calls")
    def shape(tr):
        g = gaps(with_links(tr))[:, 0]
        return np.mean(g < 1.05), np.mean((g >= 1.05) & (g < 1.6)), np.mean(g >= 1.6), np.median(g), b.ratio(b.rows(tr))
    s = shape(tr)
    print(f"   real neighbours: gaps under 1.05 {s[0]:.2f}, 1.05 to 1.6 {s[1]:.2f}, 1.6 or more {s[2]:.2f}, middle {s[3]:.2f}")
    for name, make in (("lone whales put together", duos),
                       ("same, WAITING: a call due in the quiet time comes later", lambda: late(duos(), rng)),
                       ("same, recorders deaf 60 s", lambda: dead(duos(), 60, 12, 60)[0]),
                       ("same, recorders deaf 90 s", lambda: dead(duos(), 90, 12, 60)[0]),
                       ("same, sharing a rhythm, deaf 90 s", lambda: dead(b.in_step(duos(), rng), 90, 12, 60)[0])):
        W = np.array([shape(make()) for _ in range(R)])
        print(f"   {name}, {R} worlds: gaps under 1.05 {W[:, 0].mean():.2f}, 1.05 to 1.6 {W[:, 1].mean():.2f} (as many as real {np.sum(W[:, 1] >= s[1])}), "
              f"1.6 or more {W[:, 2].mean():.2f} (as few as real {np.sum(W[:, 2] <= s[2])}), middle {W[:, 3].mean():.2f}; quiet-time ratio {W[:, 4].mean():.2f}", flush=True)
    for name, S in (("lone tracks", lone), ("tracks with a neighbour", [tr[i] for i in sorted(met)])):
        g = [np.diff(t[0]) for t in S]
        a = np.concatenate(g)
        print(f"   own gaps in {name}: {len(a)}; under 30 s {np.sum(a < 30)}, 30 to 90 s {np.sum((a >= 30) & (a < 90))} in {sum(bool(((z >= 30) & (z < 90)).any()) for z in g)} tracks; middle {np.median(a):.0f} s, mean {a.mean():.0f} s")

    print("5. one call placed twice? pairs of tracks with 5 or more calls closer in time than sound travels")
    for i, j in b.overlapping(tr):
        if i < j:
            e1 = edge([tr[i], tr[j]])
            e1 = e1[e1[:, 0] <= e1[:, 1] + 5] if len(e1) else e1
            if len(e1) >= 5:
                print(f"   tracks {i} and {j}: {len(e1)} such pairs of calls, seconds apart {sorted(e1[:, 0].astype(int).tolist())}, travel {e1[:, 1].mean():.0f} s")

    print("6. independent groups of whales (tracks joined by overlap in time), 10 to 45 km, seen / due; and the four calls inside the quiet time")
    q, S = b.rows(tr), []
    for g in b.groups(tr):
        s = np.isin(q[:, 7], g)
        if s.any():
            S.append((q[s, 0].sum(), q[s, 1].sum()))
    S = np.array(S)
    print(f"   {len(S)} groups, fewer than due in {np.sum(S[:, 0] < S[:, 1])}:", "; ".join(f"{o:.0f}/{d:.1f}" for o, d in S))
    print("   days of the 4:", sorted({str(np.datetime64(int(z), "D")) for z in q[q[:, 0] > 0, 2]}), "distances", np.round(q[q[:, 0] > 0, 4], 1).tolist())

    print("7. the planned ratio with the steps changed")
    for name, kw in (("window 5 to 35 s", dict(win=(5, 35))), ("window 0 to 60 s", dict(win=(0, 60))), ("usual from 200 to 300 s", dict(base=(200, 300)))):
        q = b.rows(tr, **kw)
        print(f"   {name}: {q[:, 0].sum():.0f} / {q[:, 1].sum():.1f} = {b.ratio(q):.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
