"""Fitted alternatives for 1378. Requires numpy and scipy.
Run python3 -IB examples.py /data/1378.wav /data/sw15_061bprh10.mat /data/s19a.csv
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as A
from check import FS, F


def unit(x):
    return x / np.linalg.norm(x)


def hull(x, f):
    y, z = A.estimate(x, f, A.taps())[0], A.estimate(x, f, None)[0]
    return min(y, z), max(y, z)


def residual(ell, h):
    return max(ell - h[1], h[0] - ell, 0.0)


class Tag:
    def __init__(self, file):
        m = loadmat(file, variable_names=["A", "M", "p", "fs"])
        assert m["fs"].item() == 10
        self.n = {}
        self.d = {}
        self.t0 = 7155.1178
        self.tick = int(self.t0 * 10)
        for i in range(-32, 50):
            j = i + self.tick
            gravity = -unit(m["A"][j - 5 : j + 6].astype(float).mean(0))
            magnetic = m["M"][j - 5 : j + 6].astype(float).mean(0)
            north = unit(magnetic - gravity * (gravity @ magnetic))
            east = np.cross(north, gravity)
            self.n[i] = np.array([north[1], east[1], gravity[1]])
            self.d[i] = float(m["p"].reshape(-1)[j])

    def at(self, t):
        w = t * 10 + 0.178
        k = math.floor(w)
        p = w - k
        return np.array([0.0, 0.0, (1 - p) * self.d[k] + p * self.d[k + 1]]), unit(
            (1 - p) * self.n[k] + p * self.n[k + 1]
        )

    def motion(self):
        depth = [abs(self.d[j + 1] - self.d[j]) * 10 for j in range(-31, 49)]
        delta = max(np.linalg.norm(self.n[j + 1] - self.n[j]) for j in range(-31, 49))
        rate = delta * 10 / math.sqrt(1 - delta**2 / 4)
        return max(depth), rate, max(depth) + 0.025 * rate

    def support(self, x=0.004):
        thickness = 0.0
        change = 0.0
        across = 0.0
        for a, b in zip(F[::2], F[1::2]):
            low = a / FS - x - 1 - 1 / FS
            hi = b / FS + x + 1 + 1 / FS
            gap = (b - a) / FS + 2 * x
            ia = math.floor(low * 10 + 0.178)
            ib = math.ceil(hi * 10 + 0.178)
            ids = range(ia, ib + 1)
            sep = max(np.linalg.norm(self.n[i] - self.n[i + 1]) for i in list(ids)[:-1])
            rate = 10 * sep / math.sqrt(1 - sep * sep / 4)
            change = max(change, rate * gap)
            thickness = max(
                thickness,
                max(abs(self.n[j][2]) for j in ids) / math.sqrt(1 - sep * sep / 4),
            )
            across = max(
                across,
                max(
                    np.linalg.norm(self.n[i] - self.n[j])
                    for i in ids
                    for j in ids
                    if abs(i - j) <= 1
                ),
            )
        return thickness, change, across


class Travel:
    def __init__(self, tag, source, b=0.045, c=1500.0, bias=0.0):
        self.tag, self.b, self.c, self.bias = tag, b, c, bias
        self.Q = (np.array(source), np.array(source) * [1.0, 1.0, -1.0])

    def g(self, r, t, s):
        x, u = self.tag.at(t)
        return t - np.linalg.norm(self.Q[r] - (x + s * u * self.b / 2)) / self.c

    def emission(self, r, t):
        lag = brentq(
            lambda s: self.g(r, t + s / 2, 1) - self.g(r, t - s / 2, -1),
            -0.0001,
            0.0001,
            xtol=1e-15,
        )
        u = self.g(r, t - lag / 2, -1)
        assert abs(self.g(r, t + lag / 2, 1) - u) < 1e-13
        return u, lag * 1e6 + self.bias

    def arrivals(self, r, u):
        y = [
            brentq(lambda t, s=s: self.g(r, t, s) - u, u, u + 1.6, xtol=1e-14)
            for s in (-1, 1)
        ]
        assert all(abs(self.g(r, t, s) - u) < 1e-13 for t, s in zip(y, (-1, 1)))
        return sum(y) / 2, (y[1] - y[0]) * 1e6 + self.bias

    def measure(self, x):
        observations = []
        for j, t in enumerate(F):
            r = j % 2
            m = t / FS
            u, lag = self.emission(r, m)
            y, v = self.arrivals(r, u)
            assert abs(y - m) < 1e-12 and abs(v - lag) < 1e-6
            alt, ell = self.arrivals(1 - r, u)
            h = hull(x, t)
            observations.append((t, r, u, lag, h[0], h[1], residual(lag, h), alt, ell))
        return observations


def scene(tag, radius=260.0, angle=69.0, depth=256.0, b=0.045, bias=0.0):
    v = math.radians(angle)
    return Travel(
        tag, [-radius * math.cos(v), -radius * math.sin(v), depth], b, 1500.0, bias
    )


SHIFTS = [0] + [s * x for x in range(30, 101) for s in (-1, 1)]


class Power:
    def __init__(self, x):
        self.x = x
        v = np.asarray(x, dtype=np.int64).T
        delta = np.diff(v, axis=0, prepend=v[:1])
        self.power = np.convolve(
            np.sum(delta * delta, axis=1), np.ones(61, dtype=np.int64), "same"
        )
        self.pks = np.flatnonzero(
            (self.power > np.roll(self.power, 1))
            & (self.power >= np.roll(self.power, -1))
            & (self.power >= 2000)
        )
        self.v = v
        self.fir = np.column_stack([np.convolve(z, A.taps(), "same") for z in v.T])
        self.dif = delta.astype(float)

    def lag(self, t):
        out = []
        for x, r in ((self.fir, 120), (self.dif, 60)):
            a = x[t - r : t + r + 1, 0]
            m = x[np.arange(t - r, t + r + 1)[None, :] + np.arange(-5, 6)[:, None], 1]
            sizes = (m * m).sum(axis=1) * (a @ a)
            if np.min(sizes) <= 0:
                return (), ()
            cc = (m @ a) / np.sqrt(sizes)
            j = int(np.argmax(cc))
            if j in (0, 10) or (cc == cc[j]).sum() != 1:
                return (), ()
            u, j0, v = cc[j - 1 : j + 2]
            s = (j - 5 + 0.5 * (u - v) / (u + v - 2 * j0)) * 25 / 3
            out.append((s, cc[j]))
        return tuple(sorted(j[0] for j in out)), tuple(j[1] for j in out)

    def db(self, t):
        v = self.power[t]
        base = max(1, np.median(self.power[t - 3600 : t + 3601]))
        return 10 * math.log10(max(1, v) / base)

    def usable(self, t, z):
        if self.power[t] < 2000 or np.max(np.abs(self.v[t - 180 : t + 181])) >= 32767:
            return 0, 0
        if self.db(t) < 10:
            return 0, 0
        h, c = self.lag(t)
        if not h or min(c) < 0.8:
            return 0, 0
        return 1, int(residual(z, h) <= 4)

    def window(self, w, z, r):
        i = math.ceil(w - r)
        j = math.floor(w + r)
        if i < 3600 or j + 3600 >= len(self.power):
            return None
        t = i + int(np.argmax(self.power[i : j + 1]))
        good, hit = self.usable(t, z)
        ii, jj = np.searchsorted(self.pks, [i, j + 1])
        anyhit = any(self.usable(int(a), z)[1] for a in self.pks[ii:jj])
        return t, good, hit, int(anyhit)


def variable(tag, x):
    def h(t):
        return np.array([tag.at(v)[0][2] for v in np.atleast_1d(t)]).reshape(
            np.shape(t)
        )

    times = np.array(F) / FS
    delays = np.array([sum(hull(x, f)) * 0.5e-6 for f in F])
    speed = 1400
    distance = 1000.0

    side = np.array([-1.0, 1.0])
    phones = times[:, None] + delays[:, None] * side / 2

    def packet(i, z):
        def emission(b):
            loc = distance + side * b / 2
            return phones[i] - np.hypot(loc, h(phones[i]) - z) / speed

        b = brentq(lambda b: np.diff(emission(b))[0], 0.0, 0.05, xtol=1e-14)
        return b, emission(b).mean()

    z = brentq(lambda z: packet(6, z)[1] - packet(7, -z)[1], 50.0, 190.0, xtol=1e-12)
    width, emits = np.asarray([packet(i, z if i < 7 else -z) for i in range(8)]).T
    assert (
        np.max(width) < 0.05 and min(width) > 0 and abs(emits[-1] - emits[-2]) < 1e-12
    )
    assert min(np.diff(emits[:7])) > 0
    emits[-1] = emits[-2]
    plateau = 0.0001
    knots = np.column_stack([times - plateau, times + plateau]).flatten()
    sizes = np.repeat(width, 2)
    max_phone = math.hypot(
        tag.motion()[0], max(abs(np.diff(sizes) / np.diff(knots))) / 2
    )
    assert max_phone <= 15 and tag.motion()[0] <= 10

    for i in range(8):

        def check(t, s, i=i):
            x = distance + s * np.interp(t, knots, sizes) / 2
            return t - emits[i] - np.hypot(x, h(t) - (z if i < 7 else -z)) / speed

        roots = [
            brentq(
                lambda t, s=s: check(t, s),
                times[i] - 0.002,
                times[i] + 0.002,
                xtol=1e-14,
            )
            for s in side
        ]
        assert max(abs(phones[i] - roots)) < 1e-12

    print(
        "Variable spacing: depth (m), last two spacings (mm) and phone speed cap (m/s)"
    )
    print(*(f"{v:.6f}" for v in (z, 1000 * width[-2], 1000 * width[-1], max_phone)))


def signals(x, marks):
    p = Power(x)
    assert np.array_equal(p.power[31:-30], A.energies(x)[31:-30])
    for f in F:
        assert p.window(f, sum(hull(x, f)) / 2, 0) == (f, 1, 1, 1)
    print("radius available strongest any moved_max_strongest moved_max_any")
    for r in (120, 300, 600, 1200, 2400):
        blocks = []
        for f, role, *_, t, z in marks:
            cases = [p.window(t * FS + 120 * q, z, r) for q in SHIFTS]
            if None in cases:
                assert f == 206869 and t * FS > len(p.power)
            else:
                blocks.append(cases)
        assert len(blocks) == 7
        scores = np.array(blocks)[:, :, 2:].sum(axis=0)
        print(r, len(blocks), *scores[0], *scores[1:].max(axis=0))
        assert not scores[0].any() and scores.max() <= 1


def main(wav, mat, table):
    A.verify(mat, "sw15_061bprh10.mat")
    A.verify(table, "s19a.csv")
    x = A.pcm(wav)
    with open(table, encoding="utf-8-sig", newline="") as stream:
        row = list(csv.DictReader(stream))[165]
    assert row["Tag"] == "sw061b" and row["REC"].endswith("_7071")
    tag = Tag(mat)
    assert abs(float(row["TsTo"]) - 0.5 - tag.t0) < 1e-8
    start, end = F[0] / FS - 1.009 - 1 / FS, F[-1] / FS + 1.009 + 1 / FS
    depths = [tag.at(t)[0][2] for t in (start, end)]
    depths.extend(d for j, d in tag.d.items() if start <= (j - 0.178) / 10 <= end)
    assert 240.025 < min(depths) <= max(depths) < 274.975
    mid, rate, phone = tag.motion()
    vertical, change, tick = tag.support()
    assert mid <= 10 and phone <= 15 and vertical < 0.182 and change < 0.020
    assert 0.045 * rate * (F[-1] - F[0]) / FS < 0.0075
    print("Interpolated depth min/max (m), speed bounds (m/s) midpoint and phone")
    print(*(f"{v:.6f}" for v in (min(depths), max(depths), mid, phone)))
    print("Proxy |vertical|, close-pair change bound and one-tick change")
    print(*(f"{v:.6f}" for v in (vertical, change, tick)))
    marks = scene(tag).measure(x)
    spread = max(row[6] for row in marks)
    spacing = min(np.diff(sorted(row[2] for row in marks))) * 1000
    assert spread < 1.05 and spacing > 164.71
    print(
        f"Eight emissions: maximum lag error {spread:.6f} us, minimum interval {spacing:.6f} ms"
    )
    signals(x, marks)
    variable(tag, x)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
