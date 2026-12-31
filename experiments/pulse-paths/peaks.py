"""T-5046. Measure withheld Top windows and test the flat surface bound."""
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, floor, sqrt

import numpy as np
from scipy.signal import hilbert

from tracks import angle, separation

EDGE = .385
DEPTH = (10.2, 19.1)
# q (samples), depth and position allowance (m), rotation, lag allowance (samples)
BUDGET = ((1, 2, .02, 10), (2, 5, .05, 20))


def margin(r, depth, samples, w, budget):
    """Lower bound on required lag change minus observed allowance in us."""
    q, extra, rotation, error = budget
    h = depth + extra
    if r <= h:
        return -float("inf")
    ideal = (EDGE / sqrt(2) * max(0, samples - error) * 10 / h
             * sqrt(1 - (h / r)**2))
    cost = (EDGE**2 / (r - EDGE) + rotation * EDGE) * 1e6 / 1450
    return ideal - cost - 10 * (w + 2 * q)


def changes(a, b):
    """Worst absolute lag difference across all eligible alternatives."""
    if a.bounds is None or b.bounds is None:
        return None
    return int(abs(a.bounds - b.bounds[:, ::-1]).max())


@dataclass
class Arrival:
    time: int
    height: float
    bounds: object
    status: str


def maxima(x, lo, hi):
    k = np.arange(ceil(lo), floor(hi) + 1)
    return k[(x[k] >= x[k-1]) & (x[k] > x[k+1])]


class Click:
    """All arrays but time are local to a click. None is written to Git."""

    def __init__(self, y, envelope, mark, fixed=False):
        t = mark if fixed else mark - 40 + np.argmax(envelope[mark-40:mark+41])
        self.t = int(t)
        self.n = 1600
        sl = slice(t - self.n, t + 3000)
        self.env = envelope[sl].copy()
        self.y = [a[sl].copy() for a in y]
        self.noise = np.median(self.env[self.n-1500:self.n-500])
        self.height = self.env[self.n]
        self.anchor = self.arrival(self.n) if self.height >= 8 * self.noise else None
        x = np.maximum(self.env[self.n-100:self.n+2000] - self.noise, 0)
        ac = np.correlate(x, x, mode="full")[len(x)-1:len(x)+901]
        self.curve = ac / ac[0] if ac[0] else np.zeros_like(ac)

    def arrival(self, i):
        status, bounds = angle(self.y, i, full=True)
        return Arrival(int(self.t + i - self.n), self.env[i], bounds, status)

    def height_at(self, lag):
        return self.env[self.n + ceil(lag - 12):self.n + floor(lag + 12) + 1].max()

    def contrast(self, tau):
        if self.height == 0:
            return None
        def ratio(k):
            return min(1, self.height_at(k * tau) / self.height)
        def c(k):
            return ratio(k) - .5 * (ratio(k - .5) + ratio(k + .5))
        return np.array([c(2), .5 * (c(1) + c(3))])

    @lru_cache(maxsize=2000)
    def peak(self, lag):
        m = maxima(self.env, self.n + lag - 12, self.n + lag + 12)
        if not len(m):
            return None
        i = m[np.argmax(self.env[m])]
        if self.env[i] < max(4 * self.noise, .10 * self.height):
            return None
        return self.arrival(i)


def training(clicks):
    curve = np.mean([c.curve for c in clicks], axis=0)
    m = maxima(curve, 400, 900)
    if not len(m):
        return None
    i = int(m[np.argmax(curve[m])])
    return i if curve[i] >= .10 else None


def outcomes(click, lag, phase):
    """A local status for each window including missing angles and alternatives."""
    tau = lag / 2
    windows = [(k + phase / 2) * tau for k in range(1, 5)]
    peaks = [click.anchor] + [click.peak(x) for x in windows]
    states = []
    for p in peaks:
        if p is None:
            states.append("absent")
        elif p.bounds is None:
            states.append(p.status)
        elif peaks[0] is None or peaks[0].bounds is None:
            states.append("no_anchor")
        elif p is not peaks[0] and changes(peaks[0], p) > 2:
            states.append("change")
        else:
            states.append("ok")
    ok = [s == "ok" for s in states]
    long = ok[2] and ok[4]
    missing = long and max(click.height_at(windows[k]) for k in (0, 2)) < (
        .5 * min(peaks[2].height, peaks[4].height))
    diag = ok[1] and ok[2]
    short = diag and ok[3] and changes(peaks[2], peaks[3]) <= 2
    return peaks, states, (long, missing, diag, short)


def geometry(peaks, i, j, nav, depths=DEPTH):
    ds = separation(nav, peaks[0][i].time, peaks[1][i].time)
    ws = [changes(p[i], p[j]) for p in peaks]
    margins = []
    for budget in BUDGET:
        r = ds / 2 - budget[1]
        margins.append(min(margin(r, h, p[j].time - p[i].time, w, budget)
                           for h, p, w in zip(depths, peaks, ws)))
    return ws, margins


def passed(values):
    return [v > .001 for v in values]  # more than 1e-9 seconds


def visible(pair, lag, phase, nav, depths=DEPTH):
    peaks, states, tests = zip(*(outcomes(c, lag, phase) for c in pair))
    long, missing, diag, short = map(all, zip(*tests))
    flags = [long, missing, diag, short]
    early = passed(geometry(peaks, 0, 1, nav, depths)[1]) if diag else [False] * 2
    late = passed(geometry(peaks, 2, 3, nav, depths)[1]) if short else [False] * 2
    flags.extend(early)
    flags.extend(x and y for x, y in zip(early, late))
    return flags, states


def second(pair, lag, phase, nav=None):
    """For the repeat study, test each receiver even if its partner fails."""
    peaks = []
    local = []
    for c in pair:
        p = c.peak((1 + phase / 4) * lag)
        peaks.append([c.anchor, p])
        w = None if c.anchor is None or p is None else changes(c.anchor, p)
        local.append(w is not None and w <= 2)
    if all(local) and nav is not None:
        return local, geometry(peaks, 0, 1, nav)
    return local, None


def make_clicks(y, tracks):
    if not tracks:
        return {}
    env = np.abs(hilbert(y[0]))
    return {t: Click(y, env, t) for tr in tracks for t in tr}
