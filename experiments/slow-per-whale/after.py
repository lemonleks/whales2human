"""Made after the score of plan.md, on all three seasons. Nothing here was planned.

    python3 after.py        about a minute

1. Which others matter, those near a whale in direction or those far from it? Every hunting whale is a unit, whales of one day are compared.
2. The same inside one recording: which of its hunting whales makes the slow clicks? Season, hour, noise and size of the company are then equal.
3. Whales that hunt close together in direction, a cluster: how many slow clicks does a cluster of 1, 2, 3 or more make?
4. Calls seen for each number of whales, against an equal share for every whale of the day. These are the points of the figure.
5. The slope and the line of the published figure for all seasons together.
6. Whales close together: how common is each angle in the lists, and do they click at another pace? Pace from the recordings with slow clicks, callers left out.
7. Is there more noise when many whales hunt, so that slow clicks are lost? The slope of company.py with the noise held equal.
8. Why part 2 of company.py differs from the published score in the third digit.
9. The published sets for callers that hunt, others by their angle to that whale. A hunting whale has others near it more often in its own recording than an hour later,
   so the odds are set against those of any whale that hunts in the recordings of the set. Both by the direction in the list, which may lie up to 6 degrees from the caller.
10. Does the planned test hang on single weeks or on the season 2023? 22+24 in the parts above is without that season too."""
from multiprocessing import Pool

import numpy as np

from company import GAPS, LONG, MATCH, TURNS, company, draw, interval, line, meets, others, published, read, root, rows, sets, slopes, turn, week

NEAR = 30                                   # degrees
SEASONS = ("2022", "2023", "2024")
day = lambda r: (r.season, r.minute // 1440, r.seconds > LONG)
number = lambda v: np.unique(np.array([str(q) for q in v]), return_inverse=True)[1]
limits = lambda v: np.percentile(v, [2.5, 97.5], 0)


def shares(r):
    """Calls of each hunting whale of a recording: a caller goes to the nearest whale less than MATCH degrees away, less what falls to it by chance"""
    y = np.zeros(len(r.heard))
    for c in r.callers:
        d = abs(turn(r.heard - c))
        t = abs(turn(turn(r.heard - c) - TURNS[:, None]))
        there, by_chance = (d < MATCH) & (d == d.min()), (t < MATCH) & (t == t.min(1)[:, None])
        y += (there - by_chance.mean(0)) / (1 - by_chance.any(1).mean())
    return y


def angles(r):
    d = abs(turn(r.heard[:, None] - r.heard))
    np.fill_diagonal(d, 999)
    return d


def fit(y, X, k, v):
    """Poisson likelihood with a free rate for each block k and weights v, by Newton steps"""
    n, b = k.max() + 1, np.zeros(X.shape[1])
    total = np.bincount(k, v * y, n)
    for _ in range(40):
        e = v * np.exp(np.clip(X @ b, -20, 20))
        z = np.maximum(np.bincount(k, e, n), 1e-300)
        m = np.stack([np.bincount(k, e * x, n) / z for x in X.T], 1)
        mu = e * (total / z)[k]
        H = (X * mu[:, None]).T @ X - (m * total[:, None]).T @ m
        step = np.clip(np.linalg.solve(H + 1e-9 * np.eye(len(b)), X.T @ (v * y - mu)), -1, 1)
        b = b + step
        if abs(step).max() < 1e-7:
            break
    return b


def neighbours(a):
    name, seasons, inside, edges = a
    y, X, k, w = [], [], [], []
    for r in read(seasons):
        if len(r.heard) and (r.callers and len(r.heard) > 1 or not inside):
            y += list(shares(r))
            X += [np.histogram(d, edges)[0] for d in angles(r)]
            k += [(r.season, r.minute) if inside else day(r)] * len(r.heard)
            w += [week(r)] * len(r.heard)
    y, X, k, w = np.array(y), np.array(X, float), number(k), number(w)
    b = np.exp(fit(y, X, k, np.ones(len(y))))
    q = np.exp(limits([fit(y, X, k, d[w]) for d in draw(w.max() + 1, 400)]))
    return f"   {name:5s}{y.sum():4.0f} calls   " + "   ".join(f"{lo}-{min(hi, 181) - 1}: x{b[i]:.2f} ({q[0, i]:.2f} to {q[1, i]:.2f})" for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])))


def clusters(r):
    """[(whales, calls)]: directions with less than NEAR degrees to the next one belong together"""
    o = np.argsort(r.heard)
    h, y = r.heard[o], shares(r)[o]
    cut = np.flatnonzero(np.diff(np.r_[h, h[0] + 360]) >= NEAR)
    if len(cut) < 2:
        return [(len(h), y.sum())]
    return [(len(i), y[i].sum()) for a, b in zip(np.r_[cut[-1] - len(h), cut[:-1]], cut) for i in [np.arange(a + 1, b + 1) % len(h)]]


def by_cluster(a):
    name, seasons = a
    C = [(n, y, day(r), week(r)) for r in read(seasons) if len(r.heard) for n, y in clusters(r)]
    n, y = np.array([c[0] for c in C]), np.array([c[1] for c in C])
    h, lo, hi = interval(slopes(np.log(n), [c[2] for c in C], [c[3] for c in C])(y))
    return (f"   {name:6s}calls for 100 clusters of 1, 2, 3, 4 or more whales: " + ", ".join(f"{100 * y[g].mean():.1f} of {g.sum()}" for g in (n == 1, n == 2, n == 3, n > 3))
            + f".   Calls of a cluster = rate of its day x size ** h, h {h:.2f} ({lo:.2f} to {hi:.2f})")


def seen(R):
    """{name: [(label, whales, calls, calls / expected, low, high, the same if a company called like one whale)]}. Expected: an equal share for every hunting whale of the day"""
    Q = [r for r in R if len(r.heard)]
    n = np.array([len(r.heard) for r in Q for _ in r.heard])
    near = np.concatenate([(angles(r) < NEAR).sum(1) for r in Q])
    y, k, w = np.concatenate([shares(r) for r in Q]), number([day(r) for r in Q for _ in r.heard]), number([week(r) for r in Q for _ in r.heard])
    total = np.bincount(k, y)
    equal = (total / np.bincount(k))[k]                               # every whale of the day
    voice = (total / np.bincount(k, 1 / n))[k] / n                    # every recording of the day with a whale or more
    times, out = draw(w.max() + 1, 4000), {}
    for name, v, last in (("hunting whales in the recording", n, 6), ("others closer than 30 degrees", near, 2)):
        out[name] = []
        for c in range(v.min(), last + 1):
            g = (v == c) | (c == last) & (v > last)
            s, e = (np.bincount(w[g], q[g], w.max() + 1) for q in (y, equal))
            lo, hi = limits((times @ s) / (times @ e))
            out[name].append((f"{c}{' or more' if c == last else ''}", g.sum(), s.sum(), s.sum() / e.sum(), lo, hi, voice[g].sum() / e.sum()))
    return out


def close_together(R):
    d = np.concatenate([angles(r)[np.triu_indices(len(r.heard), 1)] for r in R if len(r.heard) > 1])
    print("6. pairs of hunting whales for each degree of angle: " + ", ".join(f"{a}-{b - 1}: {((d >= a) & (d < b)).sum() / (min(b, 180) - a):.0f}" for a, b in ((13, 16), (16, 20), (20, 30), (30, 60), (60, 181))))
    L, out = {}, ([], [])
    for s in SEASONS:
        for r in rows("slow-listeners", f"{s}-listeners"):
            if r["who"] == "listener":
                p = np.array(r["pace_in_10s_ms"].split(), int)
                L.setdefault(r["recording"], []).append((float(r["bearing"]), np.median(p[p > 0]) if (p > 0).sum() > 2 else np.nan))
    for v in L.values():
        for i, (b, p) in enumerate(v):
            out[any(abs(turn(b - c)) < NEAR for j, (c, _) in enumerate(v) if j != i)].append(p)
    print("   middle interval between usual clicks: " + ", ".join(f"{np.nanmedian(v):.0f} ms with {name} closer than 30 degrees, {np.isfinite(v).sum()} whales" for name, v in zip(("no other", "another"), out)))


def noise(seasons):
    """Noise of a recording in dB as published, in the order of read()"""
    z = np.array([v[r["recording"]] for s in seasons for v in [{r["recording"]: float(r["noise"]) for r in rows("slow-listeners", f"{s}-recordings")}] for r in rows("slow-audience", f"{s}-around")])
    R = read(seasons)
    i = [i for i, r in enumerate(R) if len(r.heard)]
    Q, z = [R[j] for j in i], z[i]
    size, k, w = np.log([len(r.heard) for r in Q]), number([day(r) for r in Q]), number([week(r) for r in Q])
    y, times = np.array([meets(r.heard, r.callers, MATCH) for r in Q]), draw(w.max() + 1, 1000)
    inside = lambda v: v - (np.bincount(k, v) / np.bincount(k))[k]
    a, b = (np.bincount(w, inside(size) * inside(v)) for v in (z, size))
    X = np.c_[size, z - z.mean()]
    lo, hi = limits([fit(y, X, k, d[w])[0] for d in times])
    return (f"   {' and '.join(seasons)}: {a.sum() / b.sum() * np.log(2):+.2f} dB ({' to '.join(f'{v:+.2f}' for v in limits(times @ a / (times @ b)) * np.log(2))}) when twice as many whales hunt, same day. "
            f"With the noise held equal g {fit(y, X, k, np.ones(len(y)))[0]:.2f} ({lo:.2f} to {hi:.2f})")


def every_row(seasons):
    """The published score. The published program measures the 90 degrees from every row of slow clicks, company.py from one direction for each caller"""
    S = sets(read(seasons))
    x = [[np.array([others(r, c) for r in q], float) for _, q in S for c in [b(q[0])]] for b in (lambda r: r.callers, lambda r: [v[1] for v in r.bouts])]
    print("8. the published score: " + ", ".join("{} x{:.3f} ({:.2f} to {:.2f})".format(name, *np.exp(interval(published(S, v)))) for name, v in zip(("from one direction for each caller", "from every row of slow clicks"), x))
          + f". {sum((a != b).any() for a, b in zip(*x))} of {len(S)} sets differ")


def by_angle(edges, trials=100):
    lo, hi = edges
    R, rng, S = read(SEASONS), np.random.default_rng(0), []
    at = {(r.season, r.minute): r for r in R}
    count = lambda Q, c: np.array([((d >= lo) & (d < hi)).sum() for r in Q for d in [abs(turn(r.heard - c))]], float)
    for r in R:
        controls = [at[q] for g in GAPS for q in [(r.season, r.minute + g)] if q in at and not at[q].callers]
        for c in r.callers:
            d = abs(turn(r.heard - c))
            if controls and len(d) and d.min() < MATCH:
                Q = [r, *controls]
                S.append((week(r), count(Q, r.heard[d.argmin()]), [np.r_[x[i], np.delete(x, i)] for i, q in enumerate(Q) for b in q.heard for x in [count(Q, b)]]))
    odds = lambda x: published([(w, None) for w, *_ in S], x)
    b, l, h = interval(odds([x for _, x, _ in S]))
    any_whale = np.mean([root(odds([x[rng.integers(len(x))] for *_, x in S]).sum(0)[None])[0] for _ in range(trials)])
    show = lambda *v: "x{:.2f} ({:.2f} to {:.2f})".format(*np.exp(v))
    return f"   {lo}-{hi - 1}: seen {show(b, l, h)}, any hunting whale x{np.exp(any_whale):.2f}, ratio {show(b - any_whale, l - any_whale, h - any_whale)}, {len(S)} callers"


def hangs_on():
    slope = lambda Q: company(Q)([meets(r.heard, r.callers, MATCH) for r in Q])
    some = lambda seasons: [r for r in read(seasons) if len(r.heard)]
    show = lambda u: "{:.2f} ({:.2f} to {:.2f})".format(*interval(u))
    Q, n = some(SEASONS[1:]), {}
    u = slope(Q)                                                      # weeks in the order in which they first appear
    calls = np.bincount([n.setdefault(week(r), len(n)) for r in Q], [meets(r.heard, r.callers, MATCH) for r in Q])
    one = root(u.sum(0) - u)
    print(f"10. the planned test, g {show(u)}: without any one week {one.min():.2f} to {one.max():.2f}, without the three busiest weeks {show(u[np.argsort(-calls)[3:]])}. "
          f"2022 and 2024 together, without 2023: {show(slope(some(('2022', '2024'))))}")


def main():
    S = [(s, (s,)) for s in SEASONS] + [("22+24", ("2022", "2024")), ("all", SEASONS)]
    wide, fine = (0, NEAR, 90, 200), (0, 16, 20, 30, 45, 90, 200)
    with Pool(4) as p:
        one = p.map_async(neighbours, [(*s, False, wide) for s in S] + [(*S[-1], False, fine)], chunksize=1)
        same = p.map_async(neighbours, [(*s, True, wide[:3]) for s in S], chunksize=1)
        group = p.map_async(by_cluster, S)
        print("1. slow clicks of a hunting whale for each other one, by the angle between them in degrees, whales of one day compared. Two whales of a list are 13 degrees apart or more", *one.get(), sep="\n")
        print("2. the same, whales of one recording compared", *same.get(), sep="\n")
        print("3. clusters", *group.get(), sep="\n")
        loud, angle = p.map_async(noise, (SEASONS[1:], SEASONS)), p.map(by_angle, ((13, NEAR), (NEAR, 90), (90, 181)), chunksize=1)
    R = read(SEASONS)
    print("4. calls seen / expected if every hunting whale of the day made as many")
    for name, v in seen(R).items():
        print(f"   {name}\n" + "\n".join(f"      {a:10s} {n:6d} whales {c:4.0f} calls   {o:.2f} ({lo:.2f} to {hi:.2f})" + (f"   {u:.2f} if a company called like one whale" if name[0] == "h" else "") for a, n, c, o, lo, hi, u in v))
    Q = [r for r in R if len(r.heard)]
    print("5. all seasons: g {:.2f} ({:.2f} to {:.2f})".format(*interval(company(Q)([meets(r.heard, r.callers, MATCH) for r in Q]))))
    line(R)
    close_together(R)
    print("7. noise", *loud.get(), sep="\n")
    every_row(SEASONS[1:])
    print("9. the published sets, callers that hunt, odds of slow clicks for each other whale by its angle to the caller", *angle, sep="\n")
    hangs_on()


if __name__ == "__main__":
    main()
