"""Second reconstruction. No imports from the forecasting or linkage implementations."""

import csv
import gzip
from collections import Counter, defaultdict
from itertools import combinations
from fractions import Fraction as F
import math


def source(folder):
    root = folder / "experiments/whale-minutes"

    def data(group, device=None):
        if device is None:
            f = (root / (group + ".csv")).open("rt")
        else:
            f = gzip.open(root / group / (device + ".csv.gz"), "rt")
        with f:
            yield from csv.DictReader(f)

    veto = {(r["recorder"], r["day"]) for r in data("days") if r["kind"] == "other"}
    lengths = {}
    all_depths = {}
    opportunities = {}
    distance = 1.0
    for device in ["BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705"]:
        for r in data("recordings", device):
            if r["fit"] and int(r["fit"]) >= 70 and (device, r["recording"][:8]) not in veto:
                lengths[device, r["recording"]] = int(r["seconds"])
        available = {
            (r["recording"], int(r["whale"])): int(r["first"]) + 150
            for r in data("whales", device)
            if int(r["steady"]) >= 60 and r["uneven"] and F("0.5") <= F(r["uneven"]) < 10
        }
        units = {}
        lookup = {}
        units_by_time = defaultdict(list)
        for t in data("minutes", device):
            f = t["recording"]
            who = int(t["whale"])
            key = (device, f)
            m = int(t["minute"])
            if t["depth"]:
                all_depths[key, m, who] = int(t["depth"])
            if key not in lengths or (f, who) not in available:
                continue
            if (
                not all(t[j] for j in ("bearing", "height", "interval", "loud"))
                or int(t["clicks"]) < 15
            ):
                continue
            a, h = math.radians(float(t["bearing"])), math.radians(float(t["height"]))
            assert (f, m, who) not in lookup
            lookup[f, m, who] = t
            if available[f, who] <= 60 * (m + 1) and t["depth"]:
                units_by_time[f, m].append(who)
            units[f, m, who] = (a, h)
        for (f, m, who), curr in lookup.items():
            key = (device, f)
            if (
                (f, m - 1, who) not in lookup
                or available[f, who] > 60 * (m + 1)
                or m < 1
                or (m + 2) * 60 > lengths[key]
            ):
                continue
            last = lookup[f, m - 1, who]
            az, h = units[f, m, who]
            neighbours = {}
            for j in units_by_time[f, m]:
                if j == who:
                    continue
                a, u = units[f, m, j]
                cosine = math.sin(h) * math.sin(u) + math.cos(h) * math.cos(u) * math.cos(a - az)
                limit = math.cos(math.pi / 12)
                distance = min(distance, abs(cosine - limit))
                if cosine <= limit:
                    neighbours[j] = all_depths[key, m, j]
            if not neighbours:
                continue

            def values(names):
                return tuple(F(d[k]) for k in names for d in (last, curr))

            predictors = values(("interval", "clicks", "loud"))
            elevation = values(("height",))
            opportunities[key, m, who] = dict(
                peers=neighbours,
                h=predictors,
                e=elevation,
                now=all_depths.get((key, m, who)),
                prior=all_depths.get((key, m - 1, who)),
                y=all_depths.get((key, m + 1, who)),
            )
    assert distance > 1e-11
    return opportunities, all_depths, lengths, distance


def independent_pairs(issues):
    slots = defaultdict(list)
    for file, m, b in issues:
        slots[file, m].append(b)
    pairs = []
    for (file, m), tracks in sorted(slots.items()):
        for i, j in combinations(sorted(tracks), 2):
            left, right = (issues[file, m, u] for u in (i, j))

            def remove(d):
                return [z for k, z in d["peers"].items() if k != i and k != j]

            f, g = remove(left), remove(right)
            if not f or not g:
                continue

            def delta(a, b):
                return tuple(u - v for u, v in zip(a, b, strict=True))

            h = delta(left["h"], right["h"]) + (F(len(f) - len(g)),)
            e = h + delta(left["e"], right["e"])
            past = tuple(
                left[k] - right[k]
                for k in ("prior", "now")
                if left[k] is not None and right[k] is not None
            )
            a, b = left["peers"], right["peers"]
            pairs.append(
                dict(
                    file=file,
                    slot=m,
                    ids=(i, j),
                    y=(left["y"], right["y"]),
                    history=h,
                    elevation=e,
                    measured=e + past if len(past) == 2 else None,
                    outside=F(sum(f), len(f)) - F(sum(g), len(g)),
                    cross=F(sum(a.values()), len(a)) - F(sum(b.values()), len(b)),
                )
            )
    return pairs


def normal(A, b):
    """Gauss-Jordan elimination over exact rationals. Free variables set to zero."""
    matrix = [list(row) + [value] for row, value in zip(A, b, strict=True)]
    if not matrix:
        return []
    n = len(A[0])
    sol = [F(0)] * n
    pivots = []
    for col in range(n):
        ix = len(pivots)
        candidate = next((i for i in range(ix, len(matrix)) if matrix[i][col]), None)
        if candidate is None:
            continue
        matrix[ix], matrix[candidate] = matrix[candidate], matrix[ix]
        q = F(matrix[ix][col])
        pivot = [v / q for v in matrix[ix]]
        matrix[ix] = pivot
        for j, x in enumerate(matrix):
            if j != ix and x[col]:
                factor = x[col]
                matrix[j] = [u - factor * v for u, v in zip(x, pivot, strict=True)]
        pivots.append(col)
    for r in matrix[len(pivots) :]:
        assert not any(r)
    for i, j in enumerate(pivots):
        sol[j] = matrix[i][-1]
    return sol


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def exact_fit(dev, keys):
    """RMS standardisation at λ=1 adds the covariance diagonal to the Gram matrix."""
    nf = Counter(r["file"] for r in dev)
    dim = len(keys(dev[0]))
    G = [[F(0)] * dim for i in range(dim)]
    rhs = [F(0)] * dim
    for r in dev:
        x = keys(r)
        z = r["y"][0] - r["y"][1]
        for j, v in enumerate(x):
            w = F(v, nf[r["file"]])
            rhs[j] += w * z
            for k in range(j + 1):
                G[j][k] += w * x[k]
    for j in range(dim):
        G[j][j] *= 2
        for k in range(j):
            G[k][j] = G[j][k]
    beta = normal(G, rhs)
    assert all(dot(row, beta) == u for row, u in zip(G, rhs, strict=True))
    return beta


def exact_predictions(all_pairs, model):
    train = [
        r
        for r in all_pairs
        if r["file"][1] < "2019" and None not in r["y"] and r[model] is not None
    ]
    test = [r.copy() for r in all_pairs if r["file"][1] >= "2019" and r[model] is not None]
    for key in ("own", "outside", "cross"):

        def features(item):
            return item[model] + ((item[key],) if key != "own" else ())

        beta = exact_fit(train, features)
        for r in test:
            r[key + "_hat"] = dot(features(r), beta)
    return test
