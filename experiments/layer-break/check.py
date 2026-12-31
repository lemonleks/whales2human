"""Independent nominal recount and post hoc bound on the update size."""

import sys
from bisect import bisect_right
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import fmean

import numpy as np
import rdata


def windows(path):
    d = rdata.read_rda(path)
    m = d["mtab"]
    m["ok"] = d["fitBool_baseline"] & m.BUZZ_pres.isin([0, 1])
    m["row"] = np.arange(len(m)) + 1
    m["usable"] = m.ok & np.isfinite(m.depth_first) & np.isfinite(m.fluken)
    for pair in ("241a 241b", "244a 245a", "255b 255c", "259a 259b"):
        for tag in pair.split():
            (other,) = set(pair.split()) - {tag}
            a, b = [m[m.ind == "sw19_" + k].sort_values("datetime") for k in (other, tag)]
            a_ok = a.usable.rolling(6).sum().eq(6)
            counts = a.BUZZ_pres.rolling(3).sum()
            ready = a_ok & counts.gt(0) & counts.shift(3).gt(0)
            valid = b.usable.rolling(9).sum().shift().eq(9) & b.BUZZ_pres.shift().eq(1)
            times = a.datetime.to_list()
            ends = np.flatnonzero(ready)
            indices = ends[:, None] + np.arange(-5, 1)
            paths = a.depth_first.to_numpy()[indices]
            marks = a.BUZZ_pres.to_numpy()[indices].reshape(-1, 2, 3)
            weights = marks / marks.sum(axis=2, keepdims=True) - 1 / 3
            for i in np.flatnonzero(valid & np.isfinite(b.depth_first)):
                t = b.datetime.iloc[i]
                j = bisect_right(times, t - 150) - 1
                if j < 5 or t - times[j] >= 210 or not ready.iloc[j]:
                    continue
                prev = b.iloc[i - 9 : i]
                ref = a.iloc[j - 5 : j + 1]
                pos = np.searchsorted(prev.datetime, ref.datetime)
                bz = prev.depth_first.to_numpy()[pos]
                az = ref.depth_first.to_numpy()
                z = b.depth_first.iloc[i]
                h = [
                    z / 200,
                    *prev.BUZZ_pres,
                    *np.diff([*prev.depth_first.tail(2).to_list(), z]) / 50,
                    *prev.fluken.tail(2) / 5,
                ]

                def change(v):
                    return (sum(v[3:]) - sum(v[:3])) / 3

                g = abs(az - bz)
                c = h + [
                    az[-1] / 200,
                    ref.fluken.iloc[-1] / 5,
                    counts.iloc[j - 3],
                    counts.iloc[j],
                    ref.BUZZ_pres.iloc[-1],
                    sum(g[:3]) / 300,
                    sum(g[3:]) / 300,
                    change(az) / 50,
                    change(bz) / 50,
                ]
                diff = change(
                    g
                    * ref.BUZZ_pres.to_numpy()
                    * np.repeat([3 / counts.iloc[j - 3], 3 / counts.iloc[j]], 3)
                ) - change(g)
                sign = 0 if abs(diff) <= 1e-8 else int(np.sign(diff))
                if i + 1 >= len(b) or not b.ok.iloc[i : i + 2].all():
                    continue
                y = int(b.BUZZ_pres.iloc[i : i + 2].sum() == 0)
                moved = y and i + 2 < len(b) and abs(b.depth_first.iloc[i + 2] - z) >= 50
                use = (abs(ends - j) >= 6) & (abs(paths[:, -1] - az[-1]) <= 50)
                distances = abs(paths[use] - paths[use, -1:] + az[-1] - bz)
                halves = (distances.reshape(-1, 2, 3) * weights[use]).sum(axis=2)
                dx = halves[:, 1] - halves[:, 0]
                fake = np.where(abs(dx) <= 1e-8, 0, np.sign(dx))
                yield pair[:3], b.row.iloc[i], ref.row.iloc[-1], h, c, sign, y, int(moved), fake


def optimum(p, slope, y, weights):
    """Minimum over all nonnegative multipliers, including clipping."""

    def loss(k):
        return weights @ ((np.clip(p + k * slope, 0, 1) - y) ** 2)

    cut = np.divide((slope > 0) - p, slope, out=np.zeros_like(p), where=slope != 0)
    knots = sorted({0.0, *cut})
    candidates = set(knots)
    for lo, hi in pairwise(knots):
        w = weights * (cut > lo)
        vertex = (w @ ((y - p) * slope)) / (w @ (slope**2))
        candidates.add(np.clip(vertex, lo, hi))
    k = min(candidates, key=loss)
    print("post hoc best step, loss, saving", k, loss(k), loss(0) - loss(k))


def peers(train, values, col):
    def distance(record):
        return sum(abs(x - z) for x, z in zip(values, record[col], strict=True))

    return sorted(train, key=distance)[:25]


def check(path, output):
    expected = {}
    for line in Path(output).read_text().splitlines():
        fields = line.split()
        if len(fields) == 10 and fields[0][:3].isdigit():
            expected[int(fields[1])] = [float(x) for x in fields[2:5] + fields[6:9]]
    data = sorted(windows(path), key=lambda r: r[1])
    sizes = Counter(r[0] for r in data)
    results = []
    matched = {k: [] for k in sizes}
    for group, row, donor, h, c, sign, y, moved, fake in data:
        train = [r for r in data if r[0] != group]

        own = fmean(r[6] for r in peers(train, h, 3))
        near = peers(train, c, 4)
        p = fmean(r[6] for r in near)
        slope = sign - fmean(r[5] for r in near)
        f = np.clip(p + 0.1 * slope, 0, 1)
        np.testing.assert_allclose([donor, sign, y, own, p, f], expected.pop(row), atol=1e-10)
        if len(fake):
            shifted = np.clip(p + 0.1 * (fake + slope - sign), 0, 1)
            matched[group].append([(f - y) ** 2, np.mean((shifted - y) ** 2)])
        results.append([own, p, f, slope, y, moved, 0.25 / sizes[group]])
    assert not expected
    own, p, f, slope, y, moved, weights = np.array(results).T
    print(sizes, "gaps, displaced", sum(y), sum(moved))
    print("H C F", *(weights @ ((v - y) ** 2) for v in (own, p, f)))
    print(
        "matched, F, shifted",
        sum(map(len, matched.values())),
        np.mean([np.mean(v, axis=0) for v in matched.values()], axis=0),
    )
    optimum(p, slope, y, weights)


if __name__ == "__main__":
    check(*sys.argv[1:])
