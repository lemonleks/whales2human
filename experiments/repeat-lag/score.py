"""Does a real previous label explain the one-step rotation?"""
from collections import defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from hashlib import sha1, sha256
from io import StringIO
from itertools import pairwise
from math import floor
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E), str(E/"deep-coda-gap-attribution")]
import paired_speed_change as old
import settings as cfg


class Row(NamedTuple):
    caller: str
    other: str
    key: tuple
    prior: tuple
    flag: bool
    tick: int
    issue: D  # tenths on the other clock
    sign: int
    expected: tuple


def roster(path, pin):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(f"blob {len(data)}\0".encode()+data).hexdigest() == pin
    return [r.split() for r in data.decode().splitlines() if r.startswith("case ")]


def inputs(root, extra, paired, camera):
    calls = old.swing["markers"](root/"S19A")
    marks = {m.line: m for seq in calls.values() for m in seq}
    data, groups, edges = {}, defaultdict(list), defaultdict(int)
    pairs = {}
    for a, b, lag in old.PAIRS:
        with redirect_stdout(StringIO()):
            linked = old.links(calls[a], calls[b], lag, .5)
        for c, r in [(a, b), (b, a)]:
            data[c] = old.sensors(root/"S06", c)
            seq = [(x, y) if a == c else (y, x) for x, y in linked]
            seq = [(x, y) for x, y in seq if x.role == "A"]
            for x, y in seq:
                prior = old.predecessor(seq, x, y)
                if prior:
                    pairs[x.line, y.line] = c, r, prior
    for row in roster(paired, "8a790882e700405fb09f3c331e6edf60b87513e5"):
        i, j = map(int, row[1:3])
        c, r, (u, v) = pairs.pop((i, j))
        x, y = marks[i], marks[j]
        flag = old.shortened(u, x)
        assert int(row[4]) == flag
        groups[r[:3]].append(Row(c, r, (i, j), (u.line, v.line), flag,
                                 floor(10*x.end), D(str(10*(y.end+1))), 0,
                                 tuple(map(float, row[-2:]))))
    assert not pairs
    mapping = {}
    for _, x, y, offset, edge in cfg.PAIRS[1:]:
        for c, r, sign in [(x, y, -1), (y, x, 1)]:
            path = extra/(c+"prh10.mat")
            assert sha256(path.read_bytes()).hexdigest() == cfg.DIGESTS[c]
            data[c] = loadmat(path, variable_names=["p"])["p"].ravel().astype(float)
            mapping[c] = r, sign, D(offset)
            edges[c[5:8]] = int(10*edge)
    for row in roster(camera, "11c635e62d295635fa3b9968e067ca3074976236"):
        c = row[1]
        r, sign, offset = mapping[c]
        prev, i = map(int, row[2:4])
        x = marks[i]
        end = D(str(x.start)) + old.span(x)
        flag = old.shortened(marks[prev], x)
        assert int(row[4]) == flag
        groups[c[5:8]].append(Row(c, r, (i,), (prev,), flag, floor(10*end),
                                  10*(end+sign*offset+1), sign, tuple(map(float, row[-2:]))))
    for group in groups.values():
        group.sort(key=lambda x: (x.other, x.issue if x.sign else floor(x.issue), x.key[-1]))
    return groups, edges, data


def features(rows):
    current = np.array([r.flag for r in rows])
    wrap = np.array([i == 0 or r.other != rows[i-1].other for i, r in enumerate(rows)])
    valid = np.array([not wrap[i] and rows[i-1].key == r.prior for i, r in enumerate(rows)])
    rotated = current.copy()
    for other in {r.other for r in rows}:
        mask = np.array([r.other == other for r in rows])
        rotated[mask] = np.roll(current[mask], 1)
    interior = valid & np.roll(valid, -1)
    later = interior & np.array([rows[(i+1)%len(rows)].issue-10 > floor(r.issue)
                                 for i, r in enumerate(rows)])
    flags = np.column_stack([np.zeros_like(valid), current, rotated, valid & rotated,
                             valid & current, np.roll(current, -1)])
    return flags, wrap, valid, interior, later


def fmt(v):
    return " ".join(f"{x:.9f}" for x in v)


def panel(rows, radius, data, details=False):
    flags, wrap, valid, interior, later = features(rows)
    knots = {D(0), D(-radius), D(radius)}
    changes = []
    for r in rows:
        t = floor(r.issue)
        if r.sign:
            for k in range(t-radius, t+radius+1):
                shift = (k-r.issue)*r.sign
                if abs(shift) <= radius:
                    knots.add(shift)
        def speed(tag, end):
            return old.speed(data[tag], end)
        a = speed(r.caller, r.tick)-speed(r.caller, r.tick-50)
        costs = []
        for j in range(t-radius, t+radius+1):
            b = speed(r.other, j)
            change = b-speed(r.other, j-50)
            y = speed(r.other, j+50)-b
            costs.append((abs(y-change/4), abs(y-(change+a)/8)))
        changes.append(costs)
    costs = np.array(changes)
    grid = sorted(knots | {(u+v)/2 for u, v in pairwise(sorted(knots))})
    ticks = np.array([[floor(r.issue+r.sign*z) for r in rows] for z in grid])
    first = (np.diff(ticks, axis=1, prepend=-1000) >= 50) | wrap
    ids = first.cumsum()-1
    weights = 1/np.bincount(ids)[ids].reshape(ticks.shape)/first.sum(axis=1)[:, None]
    index = ticks-ticks[grid.index(0)]+radius
    own, mixed = costs[np.arange(len(rows)), index].transpose(2, 0, 1)
    means = own*weights
    effect = mixed-own
    scores = means.sum(axis=1)[:, None]+(effect*weights) @ flags
    diff = scores[:, [3]]-scores[:, [0, 1, 4]]
    j = grid.index(0)
    errors = own[j, :, None]+effect[j, :, None]*flags
    assert np.allclose(errors[:, :2], [r.expected for r in rows], atol=5.1e-10, rtol=0)
    if details:
        return flags, valid, first, weights, -effect, j
    return (flags, wrap, valid, interior, later, first[j], weights[j], errors, scores[j],
            diff.min(axis=0), diff.max(axis=0), len(grid))


def main(*paths):
    groups, edges, data = inputs(*paths)
    cyclic = dict(zip(sorted(groups), [.028803200, .071192231, .063719748, .051175151, .166616164]))
    results, interiors = {}, defaultdict(list)
    print("day n bursts valid triggers own current cyclic previous restricted_current")
    print("range: previous minus own, current, restricted_current")
    for day, rows in sorted(groups.items()):
        flags, wrap, valid, inner, later, first, w, errors, avg, lo, hi, n = panel(rows, edges[day], data)
        assert abs(avg[2]-cyclic[day]) < 5.1e-10
        results[day] = avg[:5]
        print(day, len(rows), first.sum(), valid.sum(), flags[:, 3].sum(), fmt(avg[:5]))
        print("first", day, fmt(errors[first, :5].mean(axis=0)))
        print("range", day, n, fmt(lo), fmt(hi))
        for label, mask in [("chain", valid), ("jump", ~valid & ~wrap), ("wrap", wrap)]:
            print(label, day, mask.sum(), fmt([w[mask] @ (errors[mask, k]-errors[mask, 1])
                                              for k in (2, 3)]))
        for label, mask in [("interior", inner), ("later", later)]:
            if not mask.any():
                print(label, day, "empty")
                continue
            ids = first.cumsum()
            vec = np.mean([errors[mask & (ids == i)].mean(axis=0)
                           for i in np.unique(ids[mask])], axis=0)
            interiors[label].append(vec)
            print(label, day, mask.sum(), sum(mask & (flags[:, 3] != flags[:, 5])),
                  fmt(vec[[3, 5, 0]]))
        for i, r in enumerate(rows):
            print("case", r.caller, r.key[0], "wrap" if wrap[i] else "chain" if valid[i] else "jump",
                  *(int(x) for x in flags[i, 1:4]), fmt(errors[i, :4]))
    for label, seq in interiors.items():
        print(label, "mean previous next own", fmt(np.mean(seq, axis=0)[[3, 5, 0]]))
    for drop in ["none", *results]:
        others = [v for d, v in results.items() if d not in ("114", drop)]
        print("outside114 omit", drop, fmt(np.mean(others, axis=0)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
