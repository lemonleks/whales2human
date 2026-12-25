"""Looks taken after the planned score. None changes it.

    python3 -I experiments/turns-elsewhere/later.py D > experiments/turns-elsewhere/results/later.txt

D as in elsewhere.py, which this program uses. It fetches five more tables there (loudness of each whale), pinned in loudness.sha256."""
import csv
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.request import urlopen

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import elsewhere as e  # noqa: E402


def edge(where):
    """How firmly is copying of a half excluded?"""
    d = e.ready(where)
    i = d["pairs"][:, 0]
    top, bottom = e.parts(d, d["b"])
    v = e.interval(top, bottom, d["week"][i], 50000, 1)
    print(f"1. the planned score with 50,000 draws: {v[0]:+.3f} ({v[3]:+.3f} to {v[4]:+.3f})")
    upper = [e.interval(top, bottom, d["week"][i], 2000, s)[4] for s in range(200)]
    print(f"   upper end over 200 seeds of 2,000 draws: {min(upper):+.3f} to {max(upper):+.3f}")
    t, m = top.sum(0), bottom.sum(0)
    weeks = sorted(set(d["week"][i]))
    j = np.array([e.solve(t - top[d["week"][i] == w].sum(0), m - bottom[d["week"][i] == w].sum(0))[0] for w in weeks])
    se = ((len(j) - 1) / len(j) * ((j - j.mean()) ** 2).sum()) ** .5
    print(f"   jackknife over weeks: standard error {se:.3f}, range {v[0] - 1.96 * se:+.3f} to {v[0] + 1.96 * se:+.3f}; any one week left out {j.min():+.3f} to {j.max():+.3f}")
    return v[0]


def value(a):
    where, mode, case, share, how, n = a
    return e.one(a)[0]


def odds(where, v, runs=400):
    print("4. how often a hidden world gives a value as low as the real one (the 400 runs of the plan again)")
    with ProcessPoolExecutor(2) as pool:
        for mode in ("plant", "hide"):
            for case, (share, how) in enumerate(e.CASES):
                if share >= .2:
                    r = np.array(list(pool.map(value, [(where, mode, case, share, how, n) for n in range(runs)], chunksize=5)))
                    print(f"   {mode:5s} {share:4.0%} {how:8s} average {r.mean():+.3f}, as low as {v:+.3f}: {(r <= v).mean():.1%}", flush=True)


def loud(where):
    """Is the slow wandering of a bearing movement? A near whale is loud, and its bearing moves more for the same turn. An error of the bearing would be
    larger for a faint whale. Level = snr + noise, less the median of its recorder, in four equal groups."""
    level = {}
    for line in (e.HERE / "loudness.sha256").read_text().splitlines():
        digest, name = line.split()
        path = where / name.split("/")[-1]
        if not path.exists():
            path.write_bytes(urlopen(e.URL + name, timeout=60).read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit("unexpected file: " + name)
        for r in csv.DictReader(open(path)):
            level[r["recording"], int(r["whale"])] = float(r["snr"]) + float(r["noise"])
    d, _ = e.load(where)
    x = np.array([level.get((n[0], n[3]), np.nan) for n in d["names"]])
    for r in set(d["recorder"]):
        x[d["recorder"] == r] -= np.nanmedian(x[d["recorder"] == r]) if np.isfinite(x[d["recorder"] == r]).any() else 0
    has = np.isfinite(x)
    print(f"2. single whales by loudness, {has.sum()} whales of the AEON recorders with a level")
    cut = np.quantile(x[has], [0, .25, .5, .75, 1])
    rng = np.random.default_rng(3)
    for lo, hi in zip(cut[:-1], cut[1:]):
        g = np.flatnonzero(has & (x >= lo) & ((x < hi) | (hi == cut[-1])))
        def size(k):
            q = e.prior(d["l"][k], 150).reshape(len(e.WANDER), len(e.ERROR))
            return (q.sum(1) @ e.WANDER ** 2) ** .5, (q.sum(0) @ e.ERROR ** 2) ** .5
        boot = np.array([size(rng.choice(g, len(g))) for _ in range(100)])
        a, s = size(g)
        print(f"   {np.median(x[g]):+5.1f} dB: drift wanders by {a:.2f} ({np.percentile(boot[:, 0], 2.5):.2f} to {np.percentile(boot[:, 0], 97.5):.2f}) degrees a minute, "
              f"a bearing is off by {s:.2f} ({np.percentile(boot[:, 1], 2.5):.2f} to {np.percentile(boot[:, 1], 97.5):.2f}) degrees, {len(g)} whales", flush=True)


def ratio(where):
    """Has the wandering the size of real turning? T-2229 knew the distances. There turning had 1.25, 0.97 and 0.59 times the variance of the course that
    lasts. Here the lasting drift is what is left of the drift of whole tracks after wandering and error have had their part."""
    d, _ = e.load(where)
    q = e.belief(d["l"], d["p"])
    a2, s2 = q @ np.repeat(e.WANDER ** 2, len(e.ERROR)), q @ np.tile(e.ERROR ** 2, len(e.WANDER))
    seen, part = [], []
    for n, m in enumerate(d["m"]):
        k = np.flatnonzero(abs(m).sum(0) > 0)
        w = 2 * (k - k.mean()) / ((k - k.mean()) ** 2).sum()                      # weights of the fitted drift, degrees a minute
        seen.append((w @ d["b"][n, k]) ** 2)
        part.append((a2[n] * (w @ e.SLOW[np.ix_(k, k)] @ w), s2[n] * (w @ e.FAST[np.ix_(k, k)] @ w)))
    seen, part = np.array(seen), np.array(part)
    print("3. size of the wandering against the drift that lasts, (degrees a minute) squared")
    for x in (None, *e.PLACE):
        g = np.ones(len(seen), bool) if x is None else d["place"] == x
        if g.sum() >= e.OWN:
            last = seen[g].mean() - part[g].sum(1).mean()
            print(f"   {e.PLACE.get(x, 'all'):28s} drift of whole tracks {seen[g].mean():.3f}, of it wandering {part[g, 0].mean():.3f}, error {part[g, 1].mean():.3f}, "
                  f"lasting {last:.3f}; wandering {a2[g].mean():.3f}, " + (f"{a2[g].mean() / last:.2f} times the lasting one" if last > 0 else "none lasting"))


FIT_PLACES = ("aeon2", "aeon4", "vac", "hat")        # where 3. gives the wandering the size of real turning


def part(a):
    where, mode, case, share, how, n = a
    if not hasattr(e, "DATA"):
        e.DATA = e.ready(where)
    d = e.DATA
    keep = np.isin(d["place"][d["pairs"][:, 0]], FIT_PLACES)
    b = e.world(d, np.random.default_rng([2616, 5, case, n]), mode, share, how)
    top, bottom = e.parts(d, b)
    return e.solve(top[keep].sum(0), bottom[keep].sum(0))[0]


def fitting(where):
    d = e.ready(where)
    i = d["pairs"][:, 0]
    keep = np.isin(d["place"][i], FIT_PLACES)
    top, bottom = e.parts(d, d["b"])
    print("5. only the four places where the wandering has the size of real turning, against tracks scrambled there, 200 runs")
    v = e.show("   real", top, bottom, d["week"][i], keep)[0]
    e.show("   the other places", top, bottom, d["week"][i], ~keep)
    with ProcessPoolExecutor(2) as pool:
        for case, (share, how) in enumerate(e.CASES):
            if share in (0, .5, .8, 1):
                r = np.array(list(pool.map(part, [(where, "hide", case, share, how, n) for n in range(200)], chunksize=5)))
                print(f"   {share:4.0%} {how:8s} average {r.mean():+.3f}, sd {r.std():.3f}, as low as the real value: {(r <= v).mean():.1%}", flush=True)


if __name__ == "__main__":
    where = Path(sys.argv[1]).resolve()
    v = edge(where)
    loud(where)
    ratio(where)
    odds(where, v)
    fitting(where)
