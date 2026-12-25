"""Trials on made-up sightings: real ships, dates and positions, invented whales.

python3 -I synthetic.py DATA_FOLDER TRIALS [WORLD,WORLD]
No real sighting enters, except the overall share of days with sperm whales and with other kinds.
"""
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402
import score as M  # noqa: E402

KM = 111.2


def smooth(rng, x, y, t, km, days):
    """Random normal field with patches: links vanish beyond about 2 x km and 2 x days."""
    f = [x / km + rng.uniform(0, 99), y / km + rng.uniform(0, 99), t / days + rng.uniform(0, 99)]
    i = [np.floor(v).astype(np.int64) for v in f]
    r = [v - j for v, j in zip(f, i)]
    key = rng.integers(1, 2 ** 62, 4) | 1
    z = np.zeros(len(x)); n = np.zeros(len(x))
    for c in range(8):
        d = [(c >> s) & 1 for s in range(3)]
        w = np.prod([v if e else 1 - v for v, e in zip(r, d)], axis=0)
        h = (sum((j + e).astype(np.uint64) * np.uint64(k) for j, e, k in zip(i, d, key)) ^ np.uint64(key[3]))
        h = (h ^ (h >> np.uint64(31))) * np.uint64(0x9E3779B97F4A7C15)
        h = (h ^ (h >> np.uint64(29))) * np.uint64(0xBF58476D1CE4E5B9)
        a = ((h >> np.uint64(34)).astype(float) + .5) / 2 ** 30
        b = ((h & np.uint64(0x3FFFFFFF)).astype(float) + .5) / 2 ** 30
        z += w * np.sqrt(-2 * np.log(a)) * np.cos(2 * np.pi * b); n += w * w
    return z / np.sqrt(n)


def ar(rng, D, days):
    """A slowly changing number of each ship's own."""
    o = np.lexsort((D["day"], D["ship"])); z = rng.normal(size=len(o)); s, t = D["ship"][o], D["day"][o]
    f = np.where(np.r_[True, s[1:] != s[:-1]], 0, np.exp(-np.r_[1, np.diff(t)].clip(0) / days))
    e = np.sqrt(1 - f * f) * z; x = np.empty(len(o)); p = 0.0
    for k in range(len(o)):
        p = f[k] * p + e[k]; x[k] = p
    out = np.empty(len(o)); out[o] = x
    return out


def world(rng, D, kind):
    """Sightings of sperm whales and of other kinds. Every world has rich and poor grounds, seasons, years,
    keen and lazy crews, streaks of each ship's own, and wrong positions as large as those of ships that met."""
    n = len(D["day"]); cos = np.cos(np.radians(D["lat"]))
    y = D["lat"] * KM + rng.normal(size=n) * np.where(rng.random(n) < .65, 10, 45)
    x = D["lon"] * KM * cos + 57 * ar(rng, D, 30)
    t = D["day"].astype(float); zero = np.zeros(n)

    def back():
        return (.8 * smooth(rng, x, y, zero, 600, 1) + .4 * smooth(rng, x, y, t % 365.25, 600, 60)
                + .4 * smooth(rng, x, y, t, 800, 700)
                + .5 * rng.normal(size=len(D["names"]))[D["ship"]] + .6 * ar(rng, D, 5))
    s, o = back(), back()
    name, _, size = kind.partition(" "); size = float(size or 0)
    if name == "weather":
        v = size * smooth(rng, x, y, t, 700, 2); s += v; o += v
    if name == "uneven":       # weather that touches sperm whale sightings three times as much as the others
        v = size * smooth(rng, x, y, t, 700, 2); s += v; o += v / 3
    if name == "patch":        # gatherings some 70 km wide for about ten days
        s += size * smooth(rng, x, y, t, 35, 7)
    if name == "patchmonth":   # the same, two months and more
        s += size * smooth(rng, x, y, t, 35, 60)
    if name == "wide":         # gatherings some 550 km wide for about ten days
        s += size * smooth(rng, x, y, t, 275, 7)
    if name == "widemonth":
        s += size * smooth(rng, x, y, t, 275, 60)
    if name == "both":         # small patches inside wide ones
        s += size * smooth(rng, x, y, t, 35, 7) + .6 * smooth(rng, x, y, t, 275, 7)

    def draw(l, k):
        p = np.exp(l - l.mean()); p *= k / p.sum()
        for _ in range(9):
            p = np.minimum(p, .9); p *= k / p.sum()
        return rng.random(n) < p
    S, O = draw(s, D["sperm"].sum()), draw(o, D["other"].sum())
    if name == "company":      # ships near each other share a sighting: this share of pairs
        for a, b in D["close"][rng.random(len(D["close"])) < size]:
            S[a] = S[b] = S[a] | S[b]
    return S, O


KINDS = ["none", "weather 0.3", "weather 0.5", "uneven 0.6", "company 0.3", "patch 1.1", "patch 1.8", "patch 2.4", "patchmonth 1.8",
         "wide 0.6", "wide 0.8", "wide 1.0", "widemonth 0.8", "widemonth 1.2", "both 1.8"]


def main():
    base = sys.argv[1].rstrip("/") + "/"; trials = int(sys.argv[2])
    D, _ = P.read(base); M.add_blocks(D)
    T, _ = P.pair_table(D, P.spoken(base, D["names"]))
    m = (T["lag"] == 0) & (T["ns"] < 30) & (T["a"] < T["b"])
    D["close"] = np.stack([T["a"][m], T["b"][m]], 1)
    Q = M.plan(D, T); del T
    for kind in (sys.argv[3].split(",") if len(sys.argv) > 3 else KINDS):
        w, l, v, t0 = Counter(), Counter(), [], time.time()
        for r in range(trials):
            rng = np.random.default_rng([20261224, r, *kind.encode()])
            out, c, a, b = M.decide(D, Q, *world(rng, D, kind))
            w[a] += 1; l[b] += 1; v.append([out[k][0] for k in (*Q, "far, other kinds")])
        q = np.nanpercentile(v, [10, 50, 90], axis=0).round(2)
        print(f"{kind:15s} width {dict(w)} | lasting {dict(l)}")
        print("     lifts 10/50/90%:", "; ".join(f"{k} {'/'.join(map(str, q[:, i]))}" for i, k in enumerate((*Q, "far other"))),
              f"[{(time.time() - t0) / trials:.1f} s each]", flush=True)


if __name__ == "__main__":
    main()
