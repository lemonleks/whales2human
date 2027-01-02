"""Exact in-sample limits for #2027. Run with a root containing S06 and S19A."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E), str(E / "nose-axis")]
import paired_posture as P
import frame


class Case(NamedTuple):
    tag: str
    line: int
    run: tuple
    slow: bool
    m: float
    y: float
    before_break: bool
    gap090a: bool

    @property
    def date(self):
        return self.tag[:3]


def sensors(root, tag, mode):
    a = P.sensors(root / "S06", tag)
    name = "sw15_" + tag
    if mode != "raw" and frame.read(name, False):
        d = loadmat(root / "S06" / (name + "prh10.mat"))
        fixed = frame.put_right(d, name, whole=True)
        for j, k in enumerate(("pitch", "roll"), 1):
            a[:, j] = fixed[k].astype(d[k].dtype).ravel()[:len(a)]
        if mode == "cut":
            for start, end, _ in frame.read(name, False):
                for t in (start, end):
                    i = int(np.searchsorted(np.arange(len(a))/10, t))
                    if 0 < i < len(a):
                        a[i, 1:] = np.nan
    return a


def collect(calls, data, shift, limit):
    out = []
    stays = sorted(frame.read("sw15_090a"))
    gaps = [(left[1], right[0]) for left, right in zip(stays, stays[1:])]
    breaks = {"078c": 16346, "091a": 6432}
    for x, y, offset in P.PAIRS:
        with redirect_stdout(StringIO()):
            links = P.links(calls[x], calls[y], offset, limit)
        for a, b in ((x, y), (y, x)):
            pairs = [(u, v) if a == x else (v, u) for u, v in links]
            pairs = [(u, v) for u, v in pairs if u.role == "A"]
            by_line = {u.line: u for u, v in pairs}
            log = StringIO()
            with redirect_stdout(log):
                rows = P.select(data[a], data[b], pairs, shift, b)
            for line in log.getvalue().splitlines():
                if not line.startswith("case "):
                    continue
                _, tag, i, j, tick, slow, _, _, _, past, now, future, *_ = line.split()
                r = rows[int(i), int(j)]
                m = .8*float(now) + .2*float(past)
                assert abs(abs(m-float(future))-r.errors[0]) < 1e-9
                ok = (by_line[int(i)].end + shift/10 < breaks.get(a, np.inf)
                      and int(tick)/10+5 < breaks.get(b, np.inf))
                # Filter after spacing so no rejected neighbor can enter.
                s = int(np.floor(10*by_line[int(i)].end)) + shift
                t = int(tick)
                lo, hi = (s-9, s) if a == "090a" else (t-59, t+50)
                gap = "090a" in (a, b) and any(
                    hi/10 >= start and lo/10 < end for start, end in gaps)
                out.append(Case(tag, int(i), r.run, bool(int(slow)), m, float(future), ok, gap))
    return out


def gains(rows):
    n = Counter(r.date for r in rows)
    weights = [1/(len(n)*n[r.date]) for r in rows]

    def fit(group, all_calls=False, cap=1.):
        gain = 0.
        best = 0.
        for g in sorted({group(r) for r in rows}):
            sample = [(r.m, r.y, w) for r, w in zip(rows, weights)
                      if group(r) == g and (all_calls or r.slow)]
            knots = {0., cap} | {1-y/m for m, y, _ in sample if m and 0 < 1-y/m < cap}
            value, neg = max((sum(w*(abs(m-y)-abs(m*(1-x)-y)) for m, y, w in sample),
                              -x) for x in knots)
            gain += value
            best = -neg
        return gain, best

    one = lambda r: 0
    loss20 = sum(w*(abs(r.m-r.y)-abs(.8*r.m-r.y)) for r, w in zip(rows, weights) if r.slow)
    gain, frac = fit(one)
    return (loss20, frac, gain, fit(one, cap=.2)[0], fit(one, True)[0],
            fit(lambda r: r.date)[0], fit(lambda r: r.tag)[0], fit(lambda r: r.line)[0])


def panels(root):
    calls = P.swing["markers"](root / "S19A")
    for mode in ("raw", "whole", "cut"):
        data = {t: sensors(root, t, mode) for x, y, _ in P.PAIRS for t in (x, y)}
        rows = collect(calls, data, 0, .5)
        yield mode, "all", rows
        if mode == "whole":
            kept = [r for r in rows if not r.gap090a]
            yield mode, "omit-gap090a", kept
            yield mode, "090-omit-gap090a", [r for r in kept if r.date == "090"]
        if mode == "cut":
            continue
        for date in sorted({r.date for r in rows}):
            yield mode, date, [r for r in rows if r.date == date]
            yield mode, "omit-"+date, [r for r in rows if r.date != date]
        runs = Counter(r.run for r in rows if r.run[1] is not None)
        largest = min(runs, key=lambda k: (-runs[k], k))
        yield mode, "omit-%s-%s" % largest, [r for r in rows if r.run != largest]
        yield mode, "before-break", [r for r in rows if r.before_break]
        for shift, limit in [(-5, .5), (5, .5), (0, .1)]:
            yield mode, f"{shift}/{limit}", collect(calls, data, shift, limit)


if __name__ == "__main__":
    print("mode panel n slow gain20 fraction gain capped all-calls by-date by-tag by-event")
    for mode, label, rows in panels(Path(sys.argv[1])):
        print(mode, label, len(rows), sum(r.slow for r in rows),
              *("%.6f" % v for v in gains(rows)), flush=True)
