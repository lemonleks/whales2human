"""Do neighbouring hunting whales turn together away from the Blake Escarpment? Bearings only. Every rule is in plan.md.

    python3 -I experiments/turns-elsewhere/elsewhere.py fetch D            download ten public tables into D, check SHA-256
    python3 -I experiments/turns-elsewhere/elsewhere.py fit D              one whale at a time: slow wandering and bearing error
    python3 -I experiments/turns-elsewhere/elsewhere.py plant D [N]        copied turns hidden in made-up whales, N runs
    python3 -I experiments/turns-elsewhere/elsewhere.py hide D [N]         copied turns hidden in the real tracks, each mirrored or not by a coin
    python3 -I experiments/turns-elsewhere/elsewhere.py straight D [N]     made-up whales that share a straight course, or a recorder that turns
    python3 -I experiments/turns-elsewhere/elsewhere.py score D            the planned score, once

D is a directory outside the checkout. Needs numpy."""
import csv
import gzip
import hashlib
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
URL = "https://raw.githubusercontent.com/abarsegov/whales2human/"
SPOTS, LEAST = 17, 5                            # half-minute marks 30, 60 ... 510 s of a recording; marks a whale needs. Longer recordings are cut into pieces
MEMORY, DELAY = 120.0, 60.0                     # s, as in T-2229
LIKE = (1.0, 0.58, 0.16, 0.03)                  # likeness of the bearing errors 0, 30, 60, 90 s apart, from single whales
WANDER = np.array([0, .07, .15, .25, .4, .65, 1., 1.6, 2.5])        # sd of the slow part of the drift, degrees a minute
ERROR = np.array([.08, .15, .25, .4, .6, .9, 1.3, 2., 3.])          # sd of one bearing, degrees
APART, TOGETHER, POINTS = 12.0, 120.0, 4        # a pair, as in far.py: degrees apart, seconds together, bearings each in that time
LEFT_OUT = {("chb", "AMAR706"), ("jax", "AMAR511")}   # used by T-2229; bearings disputed in #1782
PLACE = {"aeon1": "Northeast Channel", "aeon2": "Gulf of Maine, 85 km inside", "aeon3": "Georges Basin", "aeon4": "Jordan Basin", "aeon5": "Wilkinson Basin",
         "vac": "Virginia canyons", "hat": "Hatteras", "jax": "Jacksonville", "chb": "Charleston Bump", "wil": "Wilmington"}
OWN = 300                                       # whales a place needs for sizes of its own, otherwise those of all
CASES = ((0, "copy"), (.1, "copy"), (.2, "copy"), (.3, "copy"), (.5, "copy"), (.8, "copy"), (1, "together"))


def fetch(where):
    where.mkdir(parents=True, exist_ok=True)
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = where / name.split("/")[-1]
        if not path.exists():
            path.write_bytes(urlopen(URL + name, timeout=60).read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit("unexpected file: " + name)
        print("checked", name)


# ------------------------------------------------------------------ what a common turn looks like in bearings
def integrated(delay=0.0, memory=MEMORY, dt=5.0):
    """Covariance of the mean bearing in windows of 60 s, 30 s apart, if the drift of one whale wanders with sd 1 degree a minute and that of
    the other does the same `delay` seconds earlier or later (both orders, half each). Minutes squared."""
    n = int((SPOTS - 1) * 30 / dt + 60 / dt)
    late = np.subtract.outer(np.arange(n), np.arange(n)) * dt
    speed = (np.exp(-abs(late - delay) / memory) + np.exp(-abs(late + delay) / memory)) / 2
    place = speed.cumsum(0).cumsum(1) * (dt / 60) ** 2
    mean = np.zeros((SPOTS, n))
    for k in range(SPOTS):
        mean[k, int(k * 30 / dt):int((k * 30 + 60) / dt)] = dt / 60
    return mean @ place @ mean.T


SLOW = integrated()
FAST = np.array([[LIKE[abs(a - b)] if abs(a - b) < 4 else 0.0 for b in range(SPOTS)] for a in range(SPOTS)])


@lru_cache(None)
def frame(k):
    """For whales heard at the marks k: a rotation that takes off a constant drift and makes error and wandering independent."""
    k = np.array(k)
    free = np.linalg.qr(np.c_[np.ones(len(k)), k - k.mean()], mode="complete")[0][:, 2:]
    c = np.linalg.inv(np.linalg.cholesky(free.T @ FAST[np.ix_(k, k)] @ free))
    lam, u = np.linalg.eigh(c @ free.T @ SLOW[np.ix_(k, k)] @ free @ c.T)
    m = np.zeros((SPOTS - 2, SPOTS))
    m[:len(lam), k] = u.T @ c @ free.T
    return m, np.r_[np.maximum(lam, 0), np.full(SPOTS - 2 - len(lam), np.nan)]


# ------------------------------------------------------------------ data
def turn(x):
    return (np.asarray(x) + 180) % 360 - 180


def load(where, tilt=0):
    """Every whale, and the pairs by the rule of far.py. No recording is in two tables."""
    rows = defaultdict(list)
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        with gzip.open(where / line.split("/")[-1], "rt") as f:
            for r in csv.DictReader(f):
                if int(r["tilt"]) == tilt and (r["station_day"][:-8], r["recording"][:7]) not in LEFT_OUT:
                    mark = round(float(r["second"]) / 30) - 1
                    rows[r["recording"], mark // SPOTS, r["station_day"], int(r["whale"])].append((mark % SPOTS, float(r["bearing"])))
    names = sorted(n for n in rows if len(rows[n]) >= LEAST)
    k = [np.array(rows[n])[:, 0].astype(int) for n in names]
    b = np.zeros((len(names), SPOTS))
    for q, n in enumerate(names):
        x = np.array(rows[n])[:, 1]
        b[q, k[q]] = x[0] + np.r_[0, np.cumsum(turn(np.diff(x)))]
    files, pairs = defaultdict(list), []
    for q, n in enumerate(names):
        files[n[:2]].append(q)
    for v in files.values():
        for x, i in enumerate(v):
            for j in v[:x]:
                lo, hi = max(k[i][0], k[j][0]), min(k[i][-1], k[j][-1])
                if (hi - lo) * 30 >= TOGETHER:
                    p, q = (w[(w >= lo) & (w <= hi)] for w in (k[i], k[j]))
                    gap = float(turn(b[i, p].mean() - b[j, q].mean()))
                    if len(p) >= POINTS and len(q) >= POINTS and abs(gap) >= APART:
                        pairs.append((i, j, gap))
    fr = [frame(tuple(x)) for x in k]
    day = np.array([date(int(n[2][-8:-4]), int(n[2][-4:-2]), int(n[2][-2:])).toordinal() for n in names])
    place = np.array([n[2][:5] if n[2].startswith("aeon") else n[2][:3] for n in names])
    d = dict(names=names, b=b, m=np.array([x[0] for x in fr]), lam=np.array([x[1] for x in fr]), mean=np.array([b[q, x].mean() for q, x in enumerate(k)]), day=day, place=place,
             drift=np.array([2 * np.polyfit(x, b[q, x], 1)[0] for q, x in enumerate(k)]),
             week=np.array([f"{p}-{(x - date(1970, 1, 1).toordinal()) // 7}" for p, x in zip(place, day)]), recorder=np.array([f"{n[2][:-8]} {n[0][:7]}" for n in names]))
    d["l"] = chances(d, b)[0]
    everyone = prior(d["l"])
    d["p"] = np.tile(everyone, (len(names), 1))
    for x in PLACE:
        if (place == x).sum() >= OWN:
            d["p"][place == x] = prior(d["l"][place == x])
    return d, np.array(pairs)


def ready(where, tilt=0):
    """Only whales with a partner, numbered anew."""
    d, pairs = load(where, tilt)
    who, i = np.unique(pairs[:, :2].astype(int), return_inverse=True)
    out = {x: [v[q] for q in who] if x == "names" else v[who] for x, v in d.items()}
    return dict(out, pairs=i.reshape(-1, 2), gap=pairs[:, 2])


# ------------------------------------------------------------------ one whale at a time
def chances(d, b):
    """log chance of every whale's track for every size of wandering and of error; and the rotated track"""
    z = np.einsum("qab,qb->qa", d["m"], b)
    lam = np.nan_to_num(d["lam"])
    on = ~np.isnan(d["lam"])
    v = WANDER[:, None, None, None] ** 2 * lam + ERROR[None, :, None, None] ** 2
    return -.5 * np.where(on, np.log(v) + z ** 2 / v, 0).sum(-1).reshape(-1, len(z)).T, z, v, on


def prior(l, rounds=300):
    """How common each size is among all whales (nonparametric maximum likelihood)."""
    x = np.exp(l - l.max(1, keepdims=True))
    p = np.full(l.shape[1], 1 / l.shape[1])
    for _ in range(rounds):
        q = x * p
        p = (q / q.sum(1, keepdims=True)).mean(0)
    return p


def belief(l, p):
    q = np.exp(l - l.max(1, keepdims=True)) * p
    return q / q.sum(1, keepdims=True)


def weigh(d, b):
    """Each whale's track, weighed by the inverse of its own scatter, averaged over what its size of wandering and error may be."""
    l, z, v, on = chances(d, b)
    q = belief(l, d["p"]).T.reshape(len(WANDER), len(ERROR), -1)
    out = {}
    for name, size in (("turn", WANDER[:, None] * np.ones(len(ERROR))), ("jitter", np.ones(len(WANDER))[:, None] * ERROR), ("rock", np.ones((len(WANDER), len(ERROR))))):
        w = np.where(on, np.einsum("asq,as,asqn->qn", q, size, 1 / v), 0)
        out[name] = np.einsum("qn,qnk->qk", w * z, d["m"]), np.einsum("qn,qnk,qnl->qkl", w, d["m"], d["m"]), np.einsum("asq,as->q", q, size)
    return out


# ------------------------------------------------------------------ two whales
def parts(d, b, common=SLOW):
    """Per pair: three products of the two weighed tracks, and what each gives if turns are common, if errors are common, if the recorder turns."""
    w, (i, j), c = weigh(d, b), d["pairs"].T, np.cos(np.radians(d["gap"]))
    kinds = (("turn", common, c), ("jitter", FAST, np.ones(len(c))), ("rock", SLOW, np.ones(len(c))))
    top, bottom = np.zeros((len(c), 3)), np.zeros((len(c), 3, 3))
    for a, (name, kernel, f) in enumerate(kinds):
        x, m, _ = w[name]
        top[:, a] = f * np.einsum("pk,kl,pl->p", x[i], kernel, x[j])
        for e, (other, shape, g) in enumerate(kinds):
            size = w[other][2] if other != "rock" else np.ones(len(b))
            bottom[:, a, e] = f * g * size[i] * size[j] * np.einsum("pkl,plk->p", m[i] @ shape, m[j] @ kernel)
    return top, bottom


def solve(top, bottom):
    """Three equations. Draws of a few weeks that cannot be solved are left out of an interval (added after the first run stopped there)."""
    size = np.sqrt(abs(np.einsum("...aa->...a", bottom)))
    good = (size > 0).all(-1)
    size = np.where(size > 0, size, 1)
    even = bottom / size[..., None] / size[..., None, :]
    good &= abs(np.linalg.det(even)) > 1e-9
    out = np.linalg.solve(np.where(good[..., None, None], even, np.eye(3)), (top / size)[..., None])[..., 0] / size
    return np.where(good[..., None], out, np.nan)


def interval(top, bottom, unit, reps=2000, seed=0):
    """Shared part of the turning, 95% range over whole weeks, and the two nuisances."""
    u, i = np.unique(unit, return_inverse=True)
    t, m = np.zeros((len(u), 3)), np.zeros((len(u), 3, 3))
    np.add.at(t, i, top)
    np.add.at(m, i, bottom)
    k = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), reps)
    s = solve(np.einsum("ru,ua->ra", k, t), np.einsum("ru,uab->rab", k, m))[:, 0]
    return (*solve(t.sum(0), m.sum(0)), *np.nanpercentile(s, [2.5, 97.5]))


# ------------------------------------------------------------------ made-up whales
def moves(rng, n):
    """Slow wandering of n whales in two directions, sd 1 in each: drift every 5 s, from 60 s before the recording."""
    dt = 5.0
    steps = int(((SPOTS - 1) * 30 + 60 + DELAY) / dt)
    x, keep = rng.normal(size=(n, steps, 2)), np.exp(-dt / MEMORY)
    for t in range(1, steps):
        x[:, t] = keep * x[:, t - 1] + (1 - keep ** 2) ** .5 * x[:, t]
    return x


def bearings(x):
    """Drift every 5 s, degrees a minute -> mean bearing in every window"""
    s = np.cumsum(x, 1) * 5 / 60
    return np.stack([s[:, k * 6:k * 6 + 12].mean(1) for k in range(SPOTS)], 1)


def wandering(d, rng, size, share, how):
    """Turns of made-up whales at the real places. copy: a whale repeats part of what its neighbour nearest in bearing did 60 s before.
    together: all whales of a recording turn as one."""
    n, late = len(d["b"]), int(DELAY / 5)
    x = moves(rng, n)
    if how == "together":
        first = {}
        lead = np.array([first.setdefault(r[:2], q) for q, r in enumerate(d["names"])])
        new = share * x[lead] + (1 - share ** 2) ** .5 * x
    else:
        near = np.full(n, -1)
        for q in np.argsort(-abs(d["gap"]), kind="stable"):                     # the nearest is written last
            i, j = d["pairs"][q]
            near[i], near[j] = j, i
        new, has = x.copy(), near >= 0
        new[has, late:] = share * x[near[has], :-late] + (1 - share ** 2) ** .5 * x[has, late:]
    a = np.radians(d["mean"])
    along = -np.sin(a)[:, None] * new[..., 0] + np.cos(a)[:, None] * new[..., 1]
    return size[:, None] * bearings(along[:, late:])


def sizes(d, rng):
    """For every real whale one size of wandering and one of error, drawn from what its own track allows."""
    q = belief(d["l"], d["p"])
    c = (q.cumsum(1) < rng.random(len(q))[:, None]).sum(1).clip(0, q.shape[1] - 1)
    return WANDER[c // len(ERROR)], ERROR[c % len(ERROR)]


def jitter(rng, size, tail=5.0):
    n = len(size)
    x = rng.normal(size=(n, SPOTS)) @ np.linalg.cholesky(FAST + 1e-9 * np.eye(SPOTS)).T
    return size[:, None] * x * ((tail - 2) / rng.chisquare(tail, (n, SPOTS))) ** .5


def world(d, rng, mode, share, how):
    a, s = sizes(d, rng)
    if mode == "plant":
        return wandering(d, rng, a, share, how) + jitter(rng, s)
    b = d["b"] * rng.choice([-1, 1], len(d["b"]))[:, None]
    return b + wandering(d, rng, a, share, how) if share else b


def straight(d, rng, how):
    """No common turning. course: all whales of a recording swim one straight way at 1.2 m/s, so that their bearings bend as they pass. A whale's
    distance follows from its real drift. rocking: the recorder itself turns, slowly, by a drift of sd 0.2 degrees a minute."""
    a, s = sizes(d, rng)
    first = {}
    lead = np.array([first.setdefault(r[:2], q) for q, r in enumerate(d["names"])])
    b = wandering(d, rng, a, 0, "copy") + jitter(rng, s)
    if how == "rocking":
        return b + bearings(.2 * moves(rng, len(a))[lead][:, int(DELAY / 5):, 0])
    way = rng.uniform(0, 2 * np.pi, len(a))[lead]
    far = (1.2 * 2 / np.pi * 60 / np.radians(np.maximum(abs(d["drift"]), .01))).clip(500, 15000)          # m, closest approach not known
    t = (np.arange(SPOTS) - 8)[None] * 30.
    x = far[:, None] * np.exp(1j * np.radians(d["mean"]))[:, None] + 1.2 * t * np.exp(1j * way)[:, None]
    return b + np.degrees(np.unwrap(np.angle(x), axis=1)) - d["mean"][:, None]


def one(a):
    global DATA
    where, mode, case, share, how, n = a
    if "DATA" not in globals():
        DATA = ready(where)
    d = DATA
    rng = np.random.default_rng([2616, {"plant": 0, "hide": 1, "straight": 2}[mode], case, n])
    b = straight(d, rng, how) if mode == "straight" else world(d, rng, mode, share, how)
    return interval(*parts(d, b), d["week"][d["pairs"][:, 0]], 400, n)


def trials(where, mode, runs):
    cases = ((0, "course"), (0, "rocking")) if mode == "straight" else CASES
    print(f"{mode}: {runs} runs each. 'Seen': 95% range above 0. 'Below': 95% range below 0")
    print("copied               average    sd    seen  below   95% of runs         recorder turning, average")
    with ProcessPoolExecutor(2) as pool:
        for case, (share, how) in enumerate(cases):
            r = np.array(list(pool.map(one, [(where, mode, case, share, how, n) for n in range(runs)], chunksize=5)))
            print(f"{share:4.0%} {how:12s}  {r[:, 0].mean():+.3f}   {r[:, 0].std():.3f}  {(r[:, 3] > 0).mean():4.0%}  {(r[:, 4] < 0).mean():4.0%}   "
                  f"{np.percentile(r[:, 0], 2.5):+.3f} to {np.percentile(r[:, 0], 97.5):+.3f}    {r[:, 2].mean():+.4f}", flush=True)


def fit(where):
    d, _ = load(where)
    print(f"{len(d['names'])} whales, {len({n[:2] for n in d['names']})} recordings or pieces")
    for x, name in PLACE.items():
        if (d["place"] == x).sum() >= OWN:
            q = d["p"][d["place"] == x][0].reshape(len(WANDER), len(ERROR))
            print(f"  {name:28s} {(d['place'] == x).sum():5d} whales: drift wanders by {np.sqrt(q.sum(1) @ WANDER ** 2):.2f} degrees a minute (rms), a bearing is off by {np.sqrt(q.sum(0) @ ERROR ** 2):.2f} degrees")
    d = ready(where)
    i = d["pairs"][:, 0]
    print("supply, no product looked at")
    for x in (None, *PLACE):
        m = np.ones(len(i), bool) if x is None else d["place"][i] == x
        print(f"  {PLACE.get(x, 'all'):28s} {m.sum():5d} pairs, {len({d['names'][q][:2] for q in i[m]}):4d} recordings or pieces, {len(set(zip(d['place'][i[m]], d['day'][i[m]]))):3d} days, {len(set(d['week'][i[m]])):3d} weeks")


# ------------------------------------------------------------------ the score
def show(label, top, bottom, unit, keep=None):
    keep = np.ones(len(top), bool) if keep is None else keep
    if len(set(unit[keep])) < 5:
        return print(f"{label:52s} {keep.sum()} pairs in {len(set(unit[keep]))} weeks, not computed")
    v, e, r, lo, hi = interval(top[keep], bottom[keep], unit[keep])
    print(f"{label:52s} {v:+.3f} ({lo:+.3f} to {hi:+.3f})  {keep.sum()} pairs, {len(set(unit[keep]))} weeks", flush=True)
    return v, e, r


def score(where):
    d = ready(where)
    i, j = d["pairs"].T
    week, gap, place = d["week"][i], abs(d["gap"]), d["place"][i]
    top, bottom = parts(d, d["b"])
    v, e, r = show("all places (the planned score)", top, bottom, week)
    rng = np.random.default_rng(2617)
    s = np.array([solve(*(x.sum(0) for x in parts(d, d["b"] * rng.choice([-1, 1], len(d["b"]))[:, None])))[0] for _ in range(1000)])
    print(f"  tracks mirrored by a coin, 1,000 times: 95% within {np.percentile(s, 2.5):+.3f} to {np.percentile(s, 97.5):+.3f}, {np.mean(s >= v):.1%} as high as the real one")
    print(f"  common bearing error {e:+.4f} of its size, recorder turning {r:+.5f} (degrees a minute) squared")
    print("planned attempts to break it")
    for x in (25, 45):
        show(f"  bearings at least {x} degrees apart", top, bottom, week, gap >= x)
    load_of = {u: bottom[week == u, 0, 0].sum() for u in set(week)}
    heavy = sorted(load_of, key=load_of.get)[::-1]
    for q in (1, 2, 5):
        show(f"  without the {q} heaviest week(s)", top, bottom, week, ~np.isin(week, heavy[:q]))
    for x, name in PLACE.items():
        show(f"  {name} alone", top, bottom, week, place == x)
    gulf = np.char.startswith(place.astype(str), "aeon")
    show("  AEON recorders", top, bottom, week, gulf)
    show("  ADEON recorders and Wilmington", top, bottom, week, ~gulf)
    for x in sorted(set(d["recorder"][i])):
        year = sorted({date.fromordinal(t).year for t in d["day"][i][d["recorder"][i] == x]})
        show(f"    {x} {year[0]}-{year[-1]}", top, bottom, week, d["recorder"][i] == x)
    show("  same side of the recorder (under 90 degrees)", top, bottom, week, gap < 90)
    show("  opposite sides (90 degrees and more)", top, bottom, week, gap >= 90)
    count = defaultdict(int)
    for n in d["names"]:
        count[n[:2]] += 1
    show("  recordings with exactly two whales", top, bottom, week, np.array([count[d["names"][x][:2]] == 2 for x in i]))
    order = np.array([d["day"][x] for x in i])
    unit, last, names = {}, {}, {}
    for pl, t in sorted(set(zip(place, order))):
        name, before = last.get(pl, (t, -99))
        names[pl, t] = f"{pl}-{name if t - before <= 3 else t}"
        last[pl] = (name if t - before <= 3 else t), t
    show("  encounters instead of weeks (days up to 3 apart)", top, bottom, np.array([names[x] for x in zip(place, order)]))
    print("described, not judged")
    for x in (60.0, 120.0, 240.0):
        show(f"  a turn copied {x:.0f} s later, by either", *parts(d, d["b"], integrated(x)), week)
    for x in range(1, 7):
        q = ready(where, x)
        t = parts(q, q["b"])
        print(f"  vertical of the recorder wrong by 10 degrees, way {x}: {solve(t[0].sum(0), t[1].sum(0))[0]:+.3f}")
    print("  without allowing for a common error or a turning recorder", f"{top[:, 0].sum() / bottom[:, 0, 0].sum():+.3f}")
    print("  weight of the heaviest week", f"{load_of[heavy[0]] / sum(load_of.values()):.0%}", heavy[0])


if __name__ == "__main__":
    what, where = sys.argv[1], Path(sys.argv[2]).resolve()
    if HERE.parents[1] in (where, *where.parents):
        raise SystemExit("choose a directory outside the checkout")
    if what in ("plant", "hide", "straight"):
        trials(where, what, int(sys.argv[3]) if len(sys.argv) > 3 else 400)
    else:
        dict(fetch=fetch, fit=fit, score=score)[what](where)
