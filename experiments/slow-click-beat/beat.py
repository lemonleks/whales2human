"""Does the beat of a hunting whale keep step with the slow clicks of another whale? Rules in plan.md

    python3 beat.py clicks SEASON WORK        from the audio, only the recordings of cases-SEASON.csv; keeps click times and directions
    python3 beat.py trains SEASON WORK        the hunting clicks and slow clicks of every case, to trains-SEASON.csv.gz
    python3 beat.py develop CASES STUDIES     sizes and planted reactions on 2023 with the slow clicks of other days, never the real pairs
    python3 beat.py score SEASON [SEASON ...] the rule of plan.md

A case is one row of slow clicks (a bout of T-2038) and one whale with hunting clicks 15 degrees or more away at the same time."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "slow-listeners"
sys.path[:0] = [str(TABLES), str(HERE.parent / "adeon")]

LEAST = 15                 # hunting clicks in a case
USUAL = 0.25, 1.6          # s between hunting clicks, as in T-2038
NEAR = 0.15                # an interval counts for the delay if it is within this (log) of the middle of its neighbours
PAUSE = 3.5                # times the middle of its neighbours: a pause
SIDE = 2                   # neighbours on each side
WAVES = 8, 4               # harmonics of the slow-click cycle, for the delay and for the pause
DRAWS = 400                # deaf partners for every case
PLANT = dict(size=0.020), dict(lost=0.25)     # the smallest reactions we care about, one for each score
LIMIT = 2.24               # errors
HOLD = 1.96                # errors a yes must keep without the second after each slow click
REAL = 0.75                # share of the listed rows that are slow clicks of one whale (T-2038: up to a quarter may be chance rows)
FAR = 10.0                 # s, longest extra way of the sound
turn = lambda x: (x + 180) % 360 - 180


# ------------------------------------------------------------------ one case
def fill(s, gap):
    """Slow clicks heard, and the ones missed in between by the beat"""
    x = [s[0]]
    for a, b in zip(s[:-1], s[1:]):
        n = max(1, int(round((b - a) / gap)))
        x += [a + (b - a) * k / n for k in range(1, n + 1)]
    return np.array(x)


def beats(t):
    """For every hunting click but the outer ones: its time, how much longer than its neighbours the interval after it is (nan if not usual), and 1 if a pause begins"""
    d = np.diff(t)
    ok = (d > USUAL[0]) & (d < USUAL[1])
    time, late, stop = [], [], []
    for k in range(len(d)):
        near = [d[j] for j in range(k - SIDE, k + SIDE + 1) if j != k and 0 <= j < len(d) and ok[j]]
        if len(near) < 2:
            continue
        r = np.log(d[k] / np.median(near))
        time.append(t[k])
        late.append(r if abs(r) < NEAR else np.nan)
        stop.append(float(np.log(PAUSE) < r < np.log(12)))
    return np.array(time), np.array(late), np.array(stop)


def phase(t, s):
    """Place of every time in the cycle of the slow clicks, 0 to 1, nan outside the row"""
    i = np.searchsorted(s, t, "right") - 1
    ok = (i >= 0) & (i < len(s) - 1)
    j = np.clip(i, 0, len(s) - 2)
    return np.where(ok, (t - s[j]) / (s[j + 1] - s[j]), np.nan)


def power(y, P, waves):
    """Do the values y lie unevenly over the cycle? For every row of places P: over the harmonics, the squared size of the sum less what the same values in random order give.
    A value counts if it has a place in every row"""
    P = np.atleast_2d(P)
    m = np.isfinite(y) & np.isfinite(P).all(0)
    y, P = y[m], P[:, m]
    n = len(y)
    if n < 10 or y.std() == 0:
        return np.zeros(len(P)), 0
    z = np.clip((y - y.mean()) / y.std(), -3, 3)
    z = z - z.mean()
    e = np.exp(2j * np.pi * P)
    f, x = np.ones_like(e), np.zeros(len(P))
    for _ in range(waves):
        f = f * e
        x += abs(f @ z) ** 2 - np.sum(z**2) * n / (n - 1) * (1 - abs(f.mean(1)) ** 2)
    return x, n


def lay(s, begin, end, rng):
    """The slow clicks of another recording from begin on, going on with their own gaps until end is covered"""
    g = np.diff(s)
    x = list(begin + s - s[0])
    while x[-1] < end:
        x.append(x[-1] + rng.choice(g))
    return np.array(x)


def plant(t, s, rng, size=0.0, lost=0.0, wander=0.0):
    """A reaction in REAL of the cases. After every slow click, at a lag that is unknown but steady in a case (the way of the sound, up to FAR s), the next hunting click and all later ones come size s later.
    Or the whale is silent for 1.5 to 5 s after a share lost of them"""
    if rng.random() > REAL:
        return t
    t = t.copy()
    lag = rng.uniform(0, FAR)
    for x in s:
        at = x + lag + rng.normal(0, wander)
        if size:
            t[t > at] += size
        if lost and rng.random() < lost:
            t = t[(t < at) | (t > at + rng.uniform(1.5, 5))]
    return t


# ------------------------------------------------------------------ all cases
def one(a):
    """Scores of one case: real, the mean of its deaf partners, all of them, clicks behind each. Columns delay, pause.
    hush leaves out what a loud slow click could do to our detector: every interval that touches the time from 0.1 s before to 1 s after it reaches the recorder, and every pause that begins from 1 s before to 1 s after"""
    c, rows, seed, how, hush = a
    rng = np.random.default_rng([seed, c["key"]])
    pick = rng.integers(0, len(rows), DRAWS)
    laid = [lay(rows[o], c["slow"][0], c["slow"][-1], rng) for o in pick]
    t = c["hunt"]
    for h in how or ():
        t = plant(t, c["slow"], np.random.default_rng([seed, c["key"], 7]), **h)
    time, late, stop = beats(t)
    real, deaf, n = np.zeros(2), np.zeros((DRAWS, 2)), np.zeros(2)
    if not len(time):
        return real, deaf, n
    p = phase(time, c["slow"])
    P = np.array([p] + [phase(time, x) for x in laid])
    P[:, ~np.isfinite(p)] = np.nan
    after = t[np.minimum(np.searchsorted(t, time) + 1, len(t) - 1)]            # the click that ends the interval
    for j, y in enumerate((late, stop)):
        Q = P.copy()
        if hush:                                                               # delay: the interval touches the time; pause: it begins there
            a, b = ((after, time), (time + 1.0, time))[j]
            Q[:, ((b[:, None] < c["slow"] + 1.0) & (a[:, None] > c["slow"] - (0.1, 0.0)[j])).any(1)] = np.nan
        x, n[j] = power(y, Q, WAVES[j])
        real[j], deaf[:, j] = x[0], x[1:]
    return real, deaf, n


def totals(C, seed=0, how=None, hush=False, pool=None):
    days = {}
    for c in C:
        days.setdefault(c["day"], [x["slow"] for x in C if x["day"] != c["day"]])
    r = list((pool.imap if pool else map)(one, [(c, days[c["day"]], seed, how, hush) for c in C], *([16] if pool else [])))
    return tuple(np.array(x) for x in zip(*r))


def error(x, w, week):
    """Sum of x for each unit of w, and its error from leaving out each week"""
    u = np.unique(week)
    j = np.array([x[week != v].sum() / w[week != v].sum() for v in u])
    return x.sum() / w.sum(), np.sqrt((len(u) - 1) / len(u) * ((j - j.mean()) ** 2).sum())


def judge(T, P, week, j):
    """The rule for score j: T the real cases, P the same with the planted reaction. Returns the word and the numbers"""
    x, w = T[0][:, j] - T[1][:, :, j].mean(1), T[2][:, j]
    y = P[0][:, j] - P[1][:, :, j].mean(1)
    s, e = error(x, w, week)
    p = (1 + (T[1][:, :, j].sum(0) >= T[0][:, j].sum()).sum()) / (1 + T[1].shape[1])
    more, me = error(y - x, w, week)
    # planted over nothing, less what the real clicks did
    both = np.hypot(e, me)
    yes = s > LIMIT * e and p <= 0.0125
    no = more - s > LIMIT * both and more > LIMIT * me
    return "undecided" if yes == no else "yes" if yes else "no", s, e, p, more, me


def rule(C, seed=0, pool=None):
    """The rule of plan.md: for delay and pause the word, the numbers, and the word after the check of a yes"""
    week = np.array([c["week"] for c in C])
    T, H = totals(C, seed, pool=pool), totals(C, seed, hush=True, pool=pool)
    out = []
    for j, h in enumerate(PLANT):
        r = judge(T, totals(C, seed, (h,), pool=pool), week, j)
        x, e = error(H[0][:, j] - H[1][:, :, j].mean(1), H[2][:, j], week)
        out.append(r + (x, e, "undecided" if r[0] == "yes" and not x > HOLD * e else r[0]))
    return out, T, H


def read(seasons):
    C = {}
    for s in seasons:
        for r in csv.DictReader(gzip.open(HERE / f"trains-{s}.csv.gz", "rt")):
            C[s, r["recording"], r["case"]] = dict(season=s, rec=r["recording"], day=r["recording"].split(".")[1][:8], bearing=float(r["listener"]), caller=float(r["caller"]), snr=float(r["snr"]),
                                                   hunt=np.array(r["hunting_clicks"].split(), float), slow=np.array(r["slow_clicks"].split(), float))
    out = list(C.values())
    for c in out:
        d = np.datetime64(f"{c['day'][:4]}-{c['day'][4:6]}-{c['day'][6:]}")
        c["week"] = int((d - np.datetime64("2022-01-03")).astype(int) // 7)
    for k, c in enumerate(out):
        c["key"] = k
    return out


# ------------------------------------------------------------------ from the tables and the audio to the cases
def listing(season):
    """Cases by the published tables alone: recordings in which a listener has LEAST hunting clicks or more during a bout"""
    import slow
    R, S, L = slow.read([str(TABLES / season)])
    out = {}
    for rec, rows in sorted(S.items()):
        for v in rows:
            i, j = int(v["begin"] // 5), int(np.ceil(v["end"] / 5))
            for who, c, n, _ in L.get(rec, []):
                if who == "listener" and n[i:j].sum() >= LEAST:
                    out.setdefault(rec, []).append((v, c))
    return out


def fetch(a):
    """Clicks of one recording by the published detector. The sound is not kept"""
    import lander
    import slow
    rec, target = a
    if not target.exists():
        try:
            part = target.with_suffix(".part.npz")
            slow.clicks((rec, part))
            part.rename(target)
        except Exception as e:                                                 # told, never skipped in silence
            return f"{rec} {e!r}"[:200]


def hunting(t, az, snr, bearing):
    """Clicks of one direction, echoes within 0.2 s left out: the first of a group that is within 6 dB of its strongest"""
    m = abs(turn(az - bearing)) < 6
    t, snr = t[m], snr[m]
    o = np.argsort(t)
    t, snr = t[o], snr[o]
    keep, i = [], 0
    while i < len(t):
        j = i
        while j + 1 < len(t) and t[j + 1] - t[i] < 0.2:
            j += 1
        g = np.arange(i, j + 1)
        k = g[snr[g] >= snr[g].max() - 6][0]
        keep.append(t[k])
        i = j + 1
    return np.array(keep)


def calls(t, az, snr, low, v):
    """The slow clicks of a published bout, by its own rule: short, low, alone in their direction for 2.5 s"""
    import slow
    m = abs(turn(az - v["bearing"])) < 6
    b, e, _, l, a = slow.events(t[m], snr[m], low[m], az[m])
    gap = np.r_[99, b[1:] - e[:-1]]
    ok = (e - b < 0.6) & (gap > 2.5) & (np.r_[gap[1:], 99] > 2.5) & (l > 0.55) & (b >= v["begin"] - 0.02) & (b <= v["end"] + 0.02)
    return b[ok]


def cases(a):
    import lander
    rec, rows, path, cal = a
    d, u = lander.directions(np.load(path)["d"], cal, 11.8)
    o = np.argsort(d[:, 0])
    d, az = d[o], lander.azel(u, cal["up"])[0][o]
    t, out = d[:, 0].astype(float), []
    for k, (v, c) in enumerate(rows):
        s = calls(t, az, d[:, 1], d[:, 9], v)
        if len(s) < 4:
            continue
        s = fill(s, v["gap"])
        h = hunting(t, az, d[:, 1], c)
        h = h[(h > s[0] - 8) & (h < s[-1] + 8)]
        if ((h >= s[0]) & (h <= s[-1])).sum() >= LEAST:
            out.append((rec, k, f"{v['bearing']:.1f}", f"{c:.1f}", f"{v['snr']:.1f}", " ".join(f"{x:.4f}" for x in s), " ".join(f"{x:.4f}" for x in h)))
    return out


def trains(season, work):
    from multiprocessing import Pool
    cal = {k: np.array(v) for k, v in json.loads((TABLES / "array.json").read_text())[season].items()}
    jobs = [(r, v, Path(work) / season / f"{r}.npz", cal) for r, v in listing(season).items()]
    have = [j for j in jobs if j[2].exists()]
    with Pool(6) as p:
        rows = [x for r in p.imap(cases, have, chunksize=4) for x in r]
    with gzip.GzipFile(HERE / f"trains-{season}.csv.gz", "wb", mtime=0) as f:
        f.write(("recording,case,caller,listener,snr,slow_clicks,hunting_clicks\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)).encode())
    print(season, len(have), "of", len(jobs), "recordings,", len(rows), "cases")


# ------------------------------------------------------------------ what the test can find, with partners of other days only
WORLDS = (("nothing", ()), ("10 ms later", (dict(size=.01),)), ("20 ms later", (dict(size=.02),)), ("20 ms sooner", (dict(size=-.02),)), ("30 ms later", (dict(size=.03),)), ("silence after 1 in 10", (dict(lost=.1),)),
          ("silence after 1 in 4", (dict(lost=.25),)), ("silence after 1 in 3", (dict(lost=.33),)), ("20 ms later, the moment wanders by 0.5 s", (dict(size=.02, wander=.5),)))


def deafened(C, rng, n):
    """n cases drawn from C, each with the slow clicks of another day laid over its own: none of these whales can have reacted"""
    day, out = np.array([c["day"] for c in C]), []
    for i, k in enumerate(rng.integers(0, len(C), n) if n > len(C) else rng.permutation(len(C))[:n]):
        c = C[k]
        o = rng.choice(np.flatnonzero(day != c["day"]))
        out.append(dict(c, key=i, slow=lay(C[o]["slow"], c["slow"][0], c["slow"][-1], rng), week=c["week"] + 1000 * (i // len(C))))
    return out


def world(a):
    global DRAWS
    DRAWS = 100
    seed, n, how, seasons = a
    rng = np.random.default_rng(seed)
    D = deafened(read(seasons), rng, n)
    for c in D:                                                                # the reaction that is there
        for h in how:
            c["hunt"] = plant(c["hunt"], c["slow"], rng, **h)
    return [r[:3] + (r[-1],) for r in rule(D, seed)[0]]


def develop(seasons, n=0, studies=48, worlds=None, cores=10):
    from multiprocessing import Pool
    C = read(seasons)
    n = n or len(C)
    late, stop = (np.concatenate([beats(c["hunt"])[j] for c in C]) for j in (1, 2))
    print(f"{len(C)} cases, {len(set(c['rec'] for c in C))} recordings, {len(set(c['week'] for c in C))} weeks. Middle interval {np.median(np.concatenate([np.diff(c['hunt']) for c in C])):.3f} s, "
          f"usual scatter of an interval {np.nanstd(late):.3f} (log), {np.isnan(late).mean():.0%} left out, pauses begin after {stop.mean():.1%} of the clicks, slow clicks a case {np.median([len(c['slow']) for c in C]):.0f}")
    print(f"{studies} studies of {n} cases a row. Planted for the rule: {PLANT[0]['size'] * 1000:.0f} ms, one slow click in {1 / PLANT[1]['lost']:.0f}")
    with Pool(cores) as p:
        for name, how in WORLDS if worlds is None else [WORLDS[int(k)] for k in worlds]:
            r = p.map(world, [(100 + k, n, how, seasons) for k in range(studies)], 1)
            print(f"{name:42s} " + " | ".join(f"{w} {np.mean([x[j][1] for x in r]):+.3f} ± {np.mean([x[j][2] for x in r]):.3f} (spread {np.std([x[j][1] for x in r]):.3f}) yes {np.mean([x[j][0] == 'yes' for x in r]):4.0%}, checked {np.mean([x[j][3] == 'yes' for x in r]):4.0%} "
                                              f"no {np.mean([x[j][0] == 'no' for x in r]):4.0%}" for j, w in enumerate(("delay", "pause"))), flush=True)


# ------------------------------------------------------------------ the test
def line(name, C, pool):
    r, T, H = rule(C, pool=pool)
    print(f"{name:34s} {len(C):4d} cases {len(set(c['week'] for c in C)):3d} weeks | " + " | ".join(
        f"{w} {x[0]:9s} {x[1]:+.3f} ± {x[2]:.3f}, deaf as high {x[3]:.4f}, planted {x[4]:+.3f} ± {x[5]:.3f} over it, checked {x[6]:+.3f} ± {x[7]:.3f} -> {x[8]}" for w, x in zip(("delay", "pause"), r)), flush=True)
    return r, T


def score(seasons):
    from multiprocessing import Pool
    C = read(seasons)
    week = np.array([c["week"] for c in C])
    print(f"{len(C)} cases, {len(set(c['rec'] for c in C))} recordings, {len(set(week))} weeks, {sum(len(c['hunt']) for c in C)} hunting clicks, {sum(len(c['slow']) for c in C)} slow clicks")
    with Pool(12) as p:
        r, T = line("ALL, THE RULE", C, p)
        for j, w in enumerate(("delay", "pause")):                             # without a vote from here on
            for size in ((.005, .01, .015, .02, .03, .04), (.05, .1, .15, .2, .3, .5))[j]:
                how = dict(size=size) if j == 0 else dict(lost=size)
                x = judge(T, totals(C, 0, (how,), pool=p), week, j)
                print(f"  {w} planted {size}: adds {x[4]:+.3f} ± {x[5]:.3f}, {'excluded' if x[4] - x[1] > LIMIT * np.hypot(x[2], x[5]) else 'not excluded'}")
        for s in seasons:
            line(f"season {s}", [c for c in C if c["season"] == s], p)
        if len(seasons) > 1:
            line("without 2023", [c for c in C if c["season"] != "2023"], p)
        line("eight slow clicks or more", [c for c in C if len(c["slow"]) >= 8], p)
        loud = np.median([c["snr"] for c in C])
        line("louder half of the rows", [c for c in C if c["snr"] >= loud], p)
        x = T[0][:, 0] - T[1][:, :, 0].mean(1)
        top = max(set(week), key=lambda v: x[week == v].sum())
        line(f"without week {top}", [c for c in C if c["week"] != top], p)
    print("by time since the slow click reached the recorder, s: middle change of the interval in ms, pauses per 100 clicks, with errors by week")
    rows = [(c["week"], a - c["slow"][i], l * 1000 * np.median(np.diff(c["hunt"])), q) for c in C for a, l, q in zip(*beats(c["hunt"])) for i in [np.searchsorted(c["slow"], a, "right") - 1] if 0 <= i < len(c["slow"]) - 1]
    w, t, l, q = (np.array(v) for v in zip(*rows))
    for b in np.arange(0, 6, .5):
        m = (t >= b) & (t < b + .5)
        k = m & np.isfinite(l)
        a, d = error(l[k], np.ones(k.sum()), w[k]), error(q[m], np.ones(m.sum()), w[m])
        print(f"  {b:.1f} {a[0]:+6.2f} ± {a[1]:.2f}   {100 * d[0]:5.2f} ± {100 * d[1]:.2f}   {m.sum()}")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "clicks":
        from multiprocessing import Pool
        (Path(a[1]) / a[0]).mkdir(parents=True, exist_ok=True)
        with Pool(12) as p:
            bad = [x for x in p.imap_unordered(fetch, [(r, Path(a[1]) / a[0] / f"{r}.npz") for r in listing(a[0])]) if x]
        print(a[0], len(bad), "failed", *bad, sep="\n")
    elif what == "trains":
        trains(*a)
    elif what == "develop":
        develop(["2023"], *[int(x) for x in a[:2]], worlds=a[2:] or None, cores=3 if a[2:] else 10)
    elif what == "score":
        score(a)
