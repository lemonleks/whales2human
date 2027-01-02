"""Read the scored lines from scratch and solve the error programs."""
from collections import Counter
import csv
from decimal import Decimal
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import score


def read(root):
    expected = [r.split() for r in (here/"result.txt").read_text().splitlines()]
    table = root / "S19A" / score.p.swing["TABLE"]
    with table.open(encoding="utf-8-sig", newline="") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    data = {}
    def speeds(line, delay):
        mark = calls[line]
        tag = mark["Tag"][2:]
        if tag not in data:
            d = loadmat(root/"S06"/f"sw15_{tag}prh10.mat", variable_names=["p"])
            data[tag] = d["p"].ravel()
        stop = floor(10*(float(mark["TsTo"])+sum(float(mark[f"ICI{i}"])
                     for i in range(1, 5))+delay))
        def depth(t):
            return float(sorted(data[tag][t-4:t+1])[2])
        return [(depth(t)-depth(t-50))/5 for t in range(stop-50, stop+50*delay+1, 50)]

    def span(n):
        return sum(Decimal(calls[n][f"ICI{i}"]) for i in range(1, 5))

    parent = score.replay(root, score.inputs(root)[0])
    lines = {(key[1], key[3]): r for key, r in parent.items()}
    out = []
    for row in expected:
        if row[0] != "case":
            continue
        i, j, group, cue, copy = map(int, row[1:6])
        r = lines[i, j]
        a0, a = speeds(i, 0)
        b0, b, y = speeds(j, 1)
        assert np.allclose([a0, b0, a, b, y], [*r.history[2:], r.outcome], rtol=0, atol=1e-13)
        for n, prev, flag in zip((i, j), r.prior, (cue, copy)):
            assert (span(prev)-span(n) > Decimal(".004")) == bool(flag)
        own = b-b0
        delta = cue*(a-a0-own)
        assert all(abs(abs(y-b-own/4-w*delta/4)-float(z)) < 5.1e-10
                   for w, z in zip((0, .5), row[-2:]))
        out.append((int(r.tag[:3]), group, y-b, own, delta))
    assert len(out) == len(lines) == 102
    return np.array(out)


def design(rows):
    day, group, y, own, delta = rows.T
    sizes = Counter(group)
    counts = Counter(d for d, g in set(zip(day, group)))
    weights = np.array([1/(len(counts)*counts[d]*sizes[g]) for d, g in zip(day, group)])
    assert abs(weights.sum()-1) < 1e-12
    return weights, y, own, delta


def loss(rows, h, k):
    w, y, own, delta = design(rows)
    return w @ abs(y-h*own-k*delta)


def fit(rows, borrow, fixed=False):
    w, y, own, delta = design(rows)
    # h is total extrapolation, k is the part borrowed on a shorter repeat.
    x = np.column_stack([own, delta])
    eye = np.eye(len(rows))
    matrix = np.vstack([np.c_[x, -eye], np.c_[-x, -eye], np.r_[-1, 1, w*0]])
    bounds = [(.25, .25) if fixed else (0, 1), (0, int(borrow))] + [(0, None)]*len(w)
    sol = linprog(np.r_[0, 0, w], matrix, np.r_[y, -y, 0], bounds=bounds, method="highs")
    assert sol.success and abs(loss(rows, *sol.x[:2])-sol.fun) < 1e-9
    return sol.x[:2]


def slope(rows):
    w, y, own, delta = design(rows)
    r = y-own/4
    return w @ np.where(r == 0, abs(delta), -np.sign(r)*delta)/4


def main(root):
    for y, optimum in [(1, 1), (-1, 0)]:
        assert score.profile(np.array([float(y)]), np.ones(1), np.ones(1))[4] == optimum
    data = read(root)
    dates = sorted(set(data[:, 0]))
    print("date n slope optimal-share error after dropping a burst: min-max slope and nonpositive count")
    for d in [0, *dates]:
        group = data[data[:, 0] == d] if d else data
        cuts = [(slope(group[group[:, 1] != g]), int(g)) for g in sorted(set(group[:, 1]))]
        h, k = fit(group, True, True)
        print(int(d), len(group), f"{slope(group):.9f}", f"{k/h:.6f}", f"{loss(group,h,k):.9f}",
              *(f"{v:.9f}@{g}" for v, g in [min(cuts), max(cuts)]), sum(v <= 0 for v, _ in cuts))
    for g in sorted(set(data[:, 1])):
        reduced = data[data[:, 1] != g]
        if slope(reduced) < 0:
            h, k = fit(reduced, True, True)
            print("omitting", int(g), "own, half, best, share",
                  *(f"{v:.9f}" for v in (loss(reduced,h,0), loss(reduced,h,h/2),
                                         loss(reduced,h,k), k/h)))
    print("held: own h error, mixed h k error")
    results = []
    for d in [0, *dates]:
        train = data[data[:, 0] != d]
        test = data[data[:, 0] == d] if d else data
        h, _ = fit(train, False)
        a, b = fit(train, True)
        values = h, loss(test, h, 0), a, b, loss(test, a, b)
        print(int(d), *(f"{v:.9f}" for v in values))
        if d:
            results.append(values)
    print("held errors", *(f"{v:.9f}" for v in np.mean(results, axis=0)[[1, 4]]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
