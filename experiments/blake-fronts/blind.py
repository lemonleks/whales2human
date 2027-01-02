"""Separate phases. No opposite timing, samples or labels enter local_scan()."""

import copy
import itertools
import math

import gap
import numpy as np
import observe as obs
import waves as w
from scipy import signal
from waves import norm2

FS = w.FS


def angle(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, gap.dot(u, v)))))


def raw(xs, station, start):
    p = obs.Pressure.__new__(obs.Pressure)
    p.s = station
    p.first = start
    p.raw = xs
    p.at = {r[0]: r for r in xs}
    p.frames = sorted(p.at)
    p.vec = {t: gap.unit(p.at[t][4:7]) for t in p.frames}
    return p


def outside(p, hold):
    train = copy.copy(p)
    train.frames = [
        f
        for f in p.frames
        if p.time(f) + 96 <= hold[0] * FS or p.time(f) - 96 >= hold[1] * FS
    ]
    groups = obs.choose(train, hold)
    assert not any(g["test"] for g in groups.values())
    return groups


def fit_groups(A, B):
    fits = {}
    for i, j in itertools.product(A, B):
        q = obs.prior(A[i]["training"], B[j]["training"])
        if q is not None and q["eligible"]:
            fits[i, j] = q
    assoc = [
        (i, j, m)
        for (i, j), m in fits.items()
        if not any(
            n["inliers"] >= m["inliers"] and ((i == u) ^ (j == v))
            for (u, v), n in fits.items()
        )
    ]
    return assoc


def centre(g, k):
    return g[k]["centre"]


def sep(g, i, j):
    return angle(centre(g, i), centre(g, j))


def eligible(A, B, assoc):
    return sum(
        sep(A, i, k) >= 15 and sep(B, j, l) >= 15
        for (i, j, _), (k, l, _) in itertools.combinations(assoc, 2)
    )


def triggers(p, lo, hi):
    return [
        f
        for f in p.frames
        if lo * FS + 96 <= p.time(f) <= hi * FS - 96 and not p.at[f][2]
    ]


def held(p, groups, lo, hi):
    q = {i: [] for i in groups}
    for f in triggers(p, lo, hi):
        if p.at[f][3] < 2:
            continue
        poss = [k for k in groups if angle(centre(groups, k), p.vec[f]) <= 6]
        if len(poss) == 1:
            q[poss[0]].append(f)
    return q


class Local(w.Model):
    def __init__(self, p, groups, n):
        self.n = n
        self.window = signal.windows.tukey(n, 0.5)
        self.use = (np.fft.rfftfreq(n, 1 / FS) >= 2000) & (
            np.fft.rfftfreq(n, 1 / FS) <= 7200
        )
        self.H = {}
        self.index = {}
        for i, g in groups.items():
            waves = np.stack([self.wave(p, f) for f in g["members"]], axis=-1)
            u, _s, _v = np.linalg.svd(
                waves / np.sqrt(norm2(waves, axis=(0, 1))), full_matrices=False
            )
            self.H[i] = u[:, :, 0]
        for ncomp in (1, 2):
            for q in itertools.combinations(groups, ncomp):
                self.index[q] = w.Design(np.stack([self.H[i] for i in q], axis=2))


def local_scan(m, p, groups, lo, hi):
    # All local direction groups, including those without a fitted clock.
    frames = triggers(p, lo, hi)
    hits = []
    for start in range(0, len(frames), 128):
        ff = frames[start : start + 128]
        waves = [m.wave(p, f) for f in ff]
        loss = m.loss(waves)
        singles = [k for k in m.index if len(k) == 1]
        pairs = [k for k in m.index if len(k) == 2]
        for j, (f, x) in enumerate(zip(ff, waves)):
            best = min(loss[g][j, 1] for g in singles)
            pair = min(pairs, key=lambda q: loss[q][j, 1])
            z = loss[pair][j]
            margin = min((loss[g][j, 2:] - z[2:]).min() for g in singles)
            if z[1] >= best / 2 or margin <= 0:
                continue
            u, v = m.get(x, pair).T
            marks = [m.locate(c, f)[0] for c in (u, v)]
            field = sep(groups, *pair)
            waveforms = m.inverse(np.column_stack([u, v]))
            frac = norm2(u) / (norm2(u) + norm2(v))
            band = waveforms[m.n // 2 - 32 : m.n // 2 + 33, :]
            concentrated = min(norm2(band, 0) / norm2(waveforms, 0))
            strict = bool(
                z[0] <= 0.05
                and z[1] <= 0.25
                and 0.1 <= frac <= 0.9
                and concentrated >= 0.5
                and abs(marks[0] - marks[1]) <= 32
                and field >= 15
            )
            hits.append(
                {
                    "peak": f,
                    "kind": p.at[f][3],
                    "db": p.at[f][1],
                    "single": best,
                    "fit": z[0],
                    "held": z[1],
                    "gain": margin,
                    "angle": field,
                    "g1": pair[0],
                    "g2": pair[1],
                    "t1": marks[0],
                    "t2": marks[1],
                    "frac": frac,
                    "compact": concentrated,
                    "strict": int(strict),
                }
            )
    return len(frames), hits


def linkage(assoc, s):
    if s == "A":
        return {i: (j, m) for i, j, m in assoc}
    return {j: (i, m) for i, j, m in assoc}


def predicted(p, t, fit):
    m = fit["slope"] / 1000
    x = p.time(t)
    offset = fit["offset"] * 16 - m * 30 * FS
    if p.s == "A":
        return (x - offset) / (1 + m), 1 + m
    return (1 + m) * x + offset, 1.0


def link(p, hit, q, hgroups, others, assoc):
    pairs = linkage(assoc, p.s)
    i, j = hit["g1"], hit["g2"]
    if i not in pairs or j not in pairs:
        return
    g, h = pairs[i][0], pairs[j][0]
    if sep(hgroups, g, h) < 15:
        return
    out = []
    for k, t in [(i, hit["t1"]), (j, hit["t2"])]:
        b, fit = pairs[k]
        pred, rate = predicted(p, t, fit)
        options = sorted((abs((q.time(f) - pred) * rate), f) for f in others[b])
        if options:
            d, f = options[0]
        else:
            d, f = math.inf, -1
        count = sum(d1 <= 128 for d1, f1 in options)
        out.append(
            [b, pred + q.first, rate, f, d / 16, count, int(count == 1 and d <= 32)]
        )
    return out


def bounds(p, q, groups, hit, a, b):
    if not (a[-1] and b[-1] and abs(a[3] - b[3]) >= 192):
        return [0, 0.0, 0.0, 0.0]
    dt0 = (hit["t2"] - hit["t1"]) / 16
    dt1 = (b[3] - a[3]) / 16
    v = gap.bounds(
        [dt0, dt1],
        [
            (centre(groups, hit["g1"]), centre(groups, hit["g2"])),
            (q.vec[a[3]], q.vec[b[3]]),
        ],
    )
    return [1, dt1, v["distance"], v["speed"]]


def wrap(p, q, groups, opp, assoc, lo, hi, n, m=None):
    if m is None:
        m = Local(p, groups, n)
    count, hits = local_scan(m, p, groups, lo, hi)
    available = held(q, opp, lo, hi)
    for hit in hits:
        options = link(p, hit, q, opp, available, assoc)
        if options:
            hit["candidate"] = 1
            hit["out"] = options[0] + options[1] + bounds(p, q, groups, hit, *options)
        else:
            hit["candidate"] = 0
            hit["out"] = ["-"] * 14 + [0, 0.0, 0.0, 0.0]
    return count, hits, available


BASE = (
    "peak kind db single fit held gain angle g1 g2 t1 t2 frac compact strict candidate"
)
LINK = "a1 pred1 factor1 p1 error1 neighbours1 ok1 a2 pred2 factor2 p2 error2 neighbours2 ok2 verified gap_other distance velocity"


def entry(hit):
    return [hit[k] for k in BASE.split()] + hit["out"]


def summary(count, hits):
    return [
        count,
        len(hits),
        sum(t["strict"] for t in hits),
        sum(h["candidate"] for h in hits),
        sum(t["strict"] * t["candidate"] for t in hits),
        sum(h["out"][-4] for h in hits),
        sum(t["strict"] * t["out"][-4] for t in hits),
    ]


COUNT = "peaks two strict eligible both verified all_gates"
