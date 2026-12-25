"""Second calculation of the planned score, written from plan.md. Shares no code with elsewhere.py.

    python3 -I experiments/turns-elsewhere/check.py D

Differences on purpose: covariances of the wandering by a closed formula and not by steps of 5 s, each whale's 81 likelihoods by direct inversion
of the full matrix, pairs and pieces by plain loops. So small differences in the third decimal are expected. Needs numpy."""
import collections
import csv
import datetime
import gzip
import math
import pathlib
import sys

import numpy as np

A = [0, .07, .15, .25, .4, .65, 1, 1.6, 2.5]
S = [.08, .15, .25, .4, .6, .9, 1.3, 2, 3]
SIZES = [(a, s) for a in A for s in S]
TABLES = "sides-tracks tracks last-tracks inner-tracks again-tracks course-tracks third-tracks far-development far-test far-first-test".split()


def wander(lag, tau=2.0, w=1.0):
    """Covariance of window means of a position whose speed has sd 1 and memory tau, up to a constant and a line in time, which are projected out anyway.
    Minutes. The variogram of the position is tau² (h/tau − 1 + exp(−h/tau)), here averaged over two windows of length w."""
    n = 200
    u = (np.arange(n) + .5) / n * w
    h = abs(lag + u[:, None] - u[None])
    return -(tau ** 2 * (h / tau - 1 + np.exp(-h / tau))).mean()


G1 = [wander(k / 2) for k in range(17)]
E1 = [1, .58, .16, .03] + [0] * 13
G = np.array([[G1[abs(i - j)] for j in range(17)] for i in range(17)])
E = np.array([[E1[abs(i - j)] for j in range(17)] for i in range(17)], float)


def wrap(x):
    return (x + 180) % 360 - 180


def read(folder):
    tracks = collections.OrderedDict()
    for t in TABLES:
        for r in csv.DictReader(gzip.open(folder / f"{t}.csv.gz", "rt")):
            site, day = r["station_day"][:-8], r["station_day"][-8:]
            if r["tilt"] != "0" or (site == "chb" and "AMAR706" in r["recording"]) or (site == "jax" and "AMAR511" in r["recording"]):
                continue
            mark = int(float(r["second"])) // 30 - 1
            place = site[:5] if site[:4] == "aeon" else site
            tracks.setdefault((r["recording"], mark // 17, place, day, r["whale"]), []).append((mark % 17, float(r["bearing"])))
    out = []
    for key, v in tracks.items():
        if len(v) >= 5:
            k, b = [v[0][0]], [v[0][1]]
            for m, x in v[1:]:
                k.append(m)
                b.append(b[-1] + wrap(x - b[-1]))
            out.append((key, k, np.array(b)))
    return out


PROJ = {}


def matrices(k):
    """P for each of the 81 sizes: inverse of the covariance after a constant and a line are projected out, and its log determinant."""
    k = tuple(k)
    if k not in PROJ:
        x = np.column_stack([np.ones(len(k)), np.array(k, float)])
        g, e, out = G[np.ix_(k, k)], E[np.ix_(k, k)], []
        for a, s in SIZES:
            # G is a negative variogram: adding a constant changes nothing once constants are projected out, and makes the matrix positive
            c = a * a * (g + 400.0) + s * s * e
            i = np.linalg.inv(c)
            q = x.T @ i @ x
            p = i - i @ x @ np.linalg.inv(q) @ x.T @ i
            out.append((p, -.5 * (np.linalg.slogdet(c)[1] + np.linalg.slogdet(q)[1])))
        PROJ[k] = np.array([o[0] for o in out]), np.array([o[1] for o in out])
    return PROJ[k]


def main(folder):
    whales = read(folder)
    like = np.array([matrices(k)[1] - .5 * np.einsum("i,sij,j->s", b - b.mean(), matrices(k)[0], b - b.mean()) for _, k, b in whales])
    like = np.exp(like - like.max(1, keepdims=True))

    def common(rows):
        p = np.full(81, 1 / 81)
        for _ in range(300):
            q = like[rows] * p
            p = (q / q.sum(1, keepdims=True)).mean(0)
        return p

    places = collections.defaultdict(list)
    for n, w in enumerate(whales):
        places[w[0][2]].append(n)
    everyone = common(range(len(whales)))
    prior = {p: common(r) if len(r) >= 300 else everyone for p, r in places.items()}
    rooms = collections.defaultdict(list)
    for n, w in enumerate(whales):
        rooms[w[0][:2]].append(n)

    a, s = np.array(SIZES, float).T
    made = {}

    def weighed(n):
        if n not in made:
            key, k, b = whales[n]
            q = like[n] * prior[key[2]]
            q = q / q.sum()
            p = matrices(k)[0]
            t, j, r = (np.einsum("s,sij->ij", q * x, p) for x in (a, s, np.ones(81)))
            made[n] = k, [(t, t @ (b - b.mean())), (j, j @ (b - b.mean())), (r, r @ (b - b.mean()))], (q @ a, q @ s, 1.0)
        return made[n]

    weeks, pairs = collections.defaultdict(lambda: [np.zeros(3), np.zeros((3, 3))]), 0
    for room in rooms.values():
        for x in range(len(room)):
            for y in range(x):
                (kx, bx), (ky, by) = whales[room[x]][1:], whales[room[y]][1:]
                lo, hi = max(kx[0], ky[0]), min(kx[-1], ky[-1])
                u, v = [b for m, b in zip(kx, bx) if lo <= m <= hi], [b for m, b in zip(ky, by) if lo <= m <= hi]
                if hi - lo < 4 or len(u) < 4 or len(v) < 4:
                    continue
                gap = wrap(sum(u) / len(u) - sum(v) / len(v))
                if abs(gap) < 12:
                    continue
                pairs += 1
                (ki, wi, zi), (kj, wj, zj) = weighed(room[x]), weighed(room[y])
                c = math.cos(math.radians(gap))
                shapes = [(c, G[np.ix_(ki, kj)]), (1, E[np.ix_(ki, kj)]), (1, G[np.ix_(ki, kj)])]
                key = whales[room[x]][0]
                day = (datetime.date(int(key[3][:4]), int(key[3][4:6]), int(key[3][6:])) - datetime.date(1970, 1, 1)).days
                top, bottom = weeks[key[2], day // 7]
                for m in range(3):
                    f, shape = shapes[m]
                    top[m] += f * wi[m][1] @ shape @ wj[m][1]
                    for o in range(3):
                        g, other = shapes[o]
                        bottom[m, o] += f * g * zi[o] * zj[o] * np.trace(wi[m][0] @ other @ wj[m][0] @ shape.T)
    t, b = np.array([v[0] for v in weeks.values()]), np.array([v[1] for v in weeks.values()])
    value = np.linalg.solve(b.sum(0), t.sum(0))
    rng, draws = np.random.default_rng(99), []
    for _ in range(2000):
        k = rng.integers(len(t), size=len(t))
        draws.append(np.linalg.solve(b[k].sum(0), t[k].sum(0))[0])
    print(f"{len(whales)} whales, {pairs} pairs, {len(weeks)} weeks")
    print(f"common part of the turning {value[0]:+.3f} ({np.percentile(draws, 2.5):+.3f} to {np.percentile(draws, 97.5):+.3f})")
    print(f"common error {value[1]:+.4f}, recorder turning {value[2]:+.5f}")


main(pathlib.Path(sys.argv[1]))
