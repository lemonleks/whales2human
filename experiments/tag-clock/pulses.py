"""Stereo measurements and exact slope bounds. See plan.md."""

import hashlib
import struct
import wave
from array import array
from itertools import combinations
from math import cos, pi, sin, sqrt
from statistics import median

FS = 120000


def digest(path, expected):
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            sha.update(chunk)
    if sha.hexdigest() != expected:
        raise ValueError("SHA-256 mismatch for " + str(path))


def audio(path, sha):
    digest(path, sha)
    with wave.open(str(path), "rb") as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
        return f.readframes(f.getnframes())


def stitch(a, b):
    # All whole-frame overlaps of at least 1024 frames, no editing or resampling.
    choices = []
    pos = a.find(b[:4096])
    while pos >= 0:
        if pos % 4 == 0 and a[pos:] == b[: len(a) - pos]:
            choices.append(pos)
        pos = a.find(b[:4096], pos + 1)
    if len(choices) != 1:
        raise ValueError("No unique full suffix-prefix overlap")
    (k,) = choices
    return a[:k] + b, k // 4, (len(a) - k) // 4


def sinc(j):
    if not j:
        return 52000 / FS
    return (
        (sin(pi * j / 2) - sin(pi * j / 15))
        / (pi * j)
        * (0.5 + 0.5 * cos(pi * j / 120))
    )


FIR = [sinc(j) for j in range(-120, 121)]  # 4-30 kHz, Hann. Common gain divides out.


def lag(stereo, i):
    def filtered(x, r):
        z = [0] * 245 + list(x[max(0, i - 245) : i + 246]) + [0] * 245
        center = 245 + min(i, 245)
        return [
            sum(c * v for c, v in zip(FIR, z[j - 120 : j + 121]))
            for j in range(center - r, center + r + 1)
        ]

    a, b = filtered(stereo[0], 120), filtered(stereo[1], 125)
    norm = sum(u * u for u in a)
    cc = []
    for j in range(11):
        q = b[j : j + 241]
        den = sqrt(norm * sum(v * v for v in q))
        cc.append(sum(u * v for u, v in zip(a, q)) / den if den else -1.0)
    j = cc.index(max(cc))
    tau = j - 5
    if 0 < j < 10:
        l, m, r = cc[j - 1 : j + 2]
        if l + r < 2 * m:
            tau += 0.5 * (l - r) / (l + r - 2 * m)
    return tau * 1e6 / FS, cc[j]


def maxima(pcm, suppression):
    # Sum of 61 squared, stereo first differences. Keep the left edge of a plateau.
    x = array("h")
    y = array("h")
    s = array("q", [0])
    for a, b in struct.iter_unpack("<hh", pcm):
        x.append(a)
        y.append(b)
        s.append(s[-1] + ((a - x[-2]) ** 2 + (b - y[-2]) ** 2 if len(x) > 1 else 0))
    n = len(x)
    e = [s[min(n, j + 31)] - s[max(0, j - 30)] for j in range(n)]
    peaks = []
    for j in range(180, n - 180):
        if e[j] >= 2000 and e[j] > e[j - 1]:
            k = j + 1
            while k < n and e[k] == e[j]:
                k += 1
            if k < n and e[k] < e[j]:
                peaks.append(j)
    blocked = bytearray(n)
    good = []
    for j in sorted(peaks, key=e.__getitem__, reverse=True):
        if blocked[j]:
            continue
        lo, hi = max(0, j - suppression), min(n, j + suppression + 1)
        blocked[lo:hi] = b"\x01" * (hi - lo)
        if e[j] < 10 * max(1, median(e[max(61, j - 3600) : j + 3601])):
            continue
        good.append(j)
    return (x, y), sorted(good)


def leaders(pcm):
    stereo, candidates = maxima(pcm, 1200)
    good = []
    for j in candidates:
        tau, cc = lag(stereo, j)
        if cc >= 0.8 and 21 <= tau <= 29:
            good.append(j)
    return [v for i, v in enumerate(good) if i == 0 or v - good[i - 1] >= 18000]


def feasible(t, x, w):
    # x in frames, t and w in ns. Each pair gives a closed interval
    # for 3*rate in ns/frame. All comparisons use unbounded integers.
    a, b, c, d = 24750, 1, 25250, 1  # lower a/b, upper c/d
    for j, k in combinations(range(len(x)), 2):
        u, v = 3 * (t[k] - t[j]), x[k] - x[j]
        if (u - 6 * w) * b > a * v:
            a, b = u - 6 * w, v
        if (u + 6 * w) * d < c * v:
            c, d = u + 6 * w, v
        if a * d > c * b:
            return False
    return True
