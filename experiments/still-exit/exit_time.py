"""First sustained two-metre departure in the fixed #5159 sample."""
from collections import defaultdict, Counter
from dataclasses import dataclass
from functools import cache
import hashlib
from itertools import combinations
import math
from pathlib import Path
import re
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "still-bouts"))
import score as parent


@dataclass
class Case:
    tag: str
    line: int
    count: int
    clear: bool
    before: bool
    forecast: tuple
    path: np.ndarray


def read(folder):
    raw = (E / "still-bouts/result.txt").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa"
    cases = [r.split() for r in raw.decode().splitlines() if r.startswith("case sw") and r.split()[3] == "0"]
    tags = {r[1] for r in cases}
    assert len(cases) == 38 and len(tags) == 10
    pins = (E / "still-listener-coda/plan.md").read_text(encoding="utf8")
    paths = {}
    for name, digest in re.findall(r"`((?:S06/)?[^\s`]+\.(?:csv|mat))` \| `([a-f0-9]{64})`", pins):
        if name.endswith(".csv"):
            tag, path = "calls", folder / "S19A" / name
        else:
            path = folder / name
            tag = "sw"+parent.s06.tag_of(path)[5:]
            if tag not in tags:
                continue
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        paths[tag] = path
    deploy = {r["tag"]: r for r in parent.table(E / "behaviour-labels/deployments.csv")}
    calls = dict(enumerate(parent.table(paths.pop("calls")), 2))
    bad = {int(r["line"]) for r in parent.table(E / "s19a-rows/rows.csv")}
    assert set(paths) == tags
    for tag, path in sorted(paths.items()):
        full = parent.s06.tag_of(path)
        tr = parent.Track(path, deploy[full])
        assert tr.fs == 10
        for r in cases:
            if r[1] != tag:
                continue
            line = int(r[2])
            row = calls[line]
            n = int(float(row["nClicks"]))
            assert n >= 3 and row["Tag"] == tag and float(row["Focal"]) == 0
            duration = float(row["Duration"] or "nan")
            gaps = [float(row[f"ICI{k}"] or "nan") for k in range(1, n)]
            if line in bad or not all(math.isfinite(x) and x > 0 for x in gaps+[duration]):
                print("exclude", full, line, "suspect" if line in bad else "timing")
                continue
            t = float(row["TsTo"])+duration
            assert tr.covered(t-30, t+30) and tr.history(t) == "still"
            past = [tr.at(t-j) for j in range(30, -1, -1)]
            assert abs(past[-1]-past[0]-float(r[6])) < 1e-6
            i = math.floor(t*10)
            path_z = tr.z[i+1:i+301]-tr.z[i]
            assert len(path_z) == 300 and abs(path_z[-1]-float(r[7])) < 1e-6
            h = sum(abs(b-a) for a, b in zip(past, past[1:]))
            rate, shape = (n-1)/duration, gaps[0]/gaps[-1]
            yield Case(full, line, n, r[4] == "1", r[5] == "1",
                       (h, h*rate, h*rate*shape, h*rate/shape), path_z)


def wait(path, size):
    windows = np.lib.stride_tricks.sliding_window_view(path, size)
    hit = np.flatnonzero((windows.min(1) >= 2) | (windows.max(1) <= -2))
    return int(hit[0])+1 if len(hit) else 301


def compare(a, b, x, y):
    if x == y:
        return
    return tuple(1 if u == v else 2*int((u > v) == (x < y)) for u, v in zip(a, b))


def bounds(edges):
    # Twice the gain in correct rankings. One bit per call.
    ids = sorted({x for pair in edges for x in pair})
    links = defaultdict(list)
    for (a, b), v in edges.items():
        i, j = sorted((ids.index(a), ids.index(b)))
        links[i].append((j, v[2]-v[1]))

    @cache
    def solve(mask):
        if not mask:
            return 0, 0, 0
        i = (mask & -mask).bit_length()-1
        rest = mask ^ (1 << i)
        n, low, high = solve(rest)
        for j, d in links[i]:
            if rest & (1 << j):
                m, l, h = solve(rest ^ (1 << j))
                if m+1 > n:
                    n, low, high = m+1, l+d, h+d
                elif m+1 == n:
                    low, high = min(low, l+d), max(high, h+d)
        return n, low, high

    return solve((1 << len(ids))-1)


def fmt(v):
    return " ".join("%.6f" % a for a in v)


def panel(cases, size, name):
    times = {a.line: wait(a.path, size) for a in cases}
    if name == "full":
        for a in cases:
            k = times[a.line]
            sign = 0 if k == 301 else int(np.sign(a.path[k-1]))
            print("case", a.tag, a.line, a.count, k, sign, int(k <= 300 and abs(a.path[-1]) < 2))
    scores = defaultdict(dict)
    tied = total = 0
    for a, b in combinations(cases, 2):
        if a.tag != b.tag or a.count != b.count:
            continue
        total += 1
        v = compare(a.forecast, b.forecast, times[a.line], times[b.line])
        if v is None:
            tied += 1
            continue
        scores[a.tag][a.line, b.line] = v
        if name == "full" and v[2] != v[1]:
            print("flip", a.line, b.line, *v)
    print(name, "calls, waits, same count, tied, ranked", len(cases),
          sum(t <= 300 for t in times.values()), total, tied, total-tied)
    daily = defaultdict(list)
    limited = np.zeros(3, dtype=int)
    for tag, edges in sorted(scores.items()):
        accuracy = np.mean(list(edges.values()), axis=0)/2
        bound = bounds(edges)
        limited += bound
        daily[tag[:-1]].append(accuracy)
        print("tag", tag, len(edges), fmt(accuracy), "disjoint", *bound)
    days = {day: np.mean(v, axis=0) for day, v in daily.items()}
    if days:
        print("average", name, len(days), fmt(np.mean(list(days.values()), axis=0)), "disjoint", *limited)
    if name == "full":
        for day in days:
            others = [v for d, v in days.items() if d != day]
            print("omit", day, fmt(np.mean(others, axis=0)))
    return times, scores, days


def main(folder):
    cases = list(read(folder))
    for name, size in (("full", 10), ("single", 1), ("twenty", 20), ("clear", 10), ("before", 10)):
        panel([a for a in cases if getattr(a, name, True)], size, name)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
