"""Single-window integer comparison for verify.py. Uses only soundfile and the standard library."""

import array
import hashlib
import itertools
import math
from fractions import Fraction
from functools import lru_cache

import soundfile as sf

N = 192
BINS = range(24, 87)
ZOOM = 16
P = 10**36
Q = 10**24
PI = 3141592653589793238462643383279502884


def check_constants():
    # Bound pi by Machin's formula and alternating arctan series.
    def arc(x):
        return sum(
            Fraction((-1) ** j, (2 * j + 1) * x ** (2 * j + 1)) for j in range(36)
        )

    lower = 16 * arc(5) - 4 * (arc(239) + Fraction(1, 73 * 239**73))
    upper = 16 * (arc(5) + Fraction(1, 73 * 5**73)) - 4 * arc(239)
    assert PI < lower * P < upper * P < PI + 1 and upper < Fraction(22, 7)
    assert Fraction(4**49, math.factorial(49)) < Fraction(1, 10**32)


@lru_cache(None)
def root(a, b):
    # exp(+2 pi i a/b) scaled by Q. Complex error < 4 units. See integer.md.
    a = (a + b // 2) % b - b // 2
    phase = 2 * PI * a // b
    u = P
    r = [P, 0]
    for j in range(1, 49):
        u = (u * phase) // (j * P)
        r[j % 2] += u * (-1 if j % 4 >= 2 else 1)
    return r[0] // (P // Q), r[1] // (P // Q)


def mul(x, y):
    a, b = x
    c, d = y
    return a * c - b * d, a * d + b * c


def minus(x, y):
    return x[0] - y[0], x[1] - y[1]


def conj(z):
    return z[0], -z[1]


def dot(x, y):
    t = [mul(conj(a), b) for a, b in zip(x, y)]
    return sum(a for a, b in t), sum(b for a, b in t)


def sq(x):
    return x[0] ** 2 + x[1] ** 2


def up(x):
    return math.isqrt(sq(x)) + 1


def ceil(a, b):
    return -(-a // b)


def raw(path, sha, t):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, f.subtype) == (4, 16000, "PCM_24")
        f.seek(t - N // 2)
        x = array.array("i")
        x.frombytes(bytes(f.buffer_read(N, "int32")))
        assert x.itemsize == 4 and len(x) == 4 * N and all(v % 256 == 0 for v in x)
    return [[v // 256 for v in x[i::4]] for i in range(4)]


def spectrum(x):
    # Each DFT coefficient is scaled by Q², errors in the same units.
    weights = []
    for j in range(N):
        u = min(j, N - 1 - j)
        weights.append(Q if 4 * u >= N - 1 else (Q - root(2 * u, N - 1)[0]) // 2)
    Y = []
    E = []
    for trace in x:
        w = [a * b for a, b in zip(weights, trace)]
        v = []
        for k in BINS:
            c = [root((-j * k) % N, N) for j in range(N)]
            v.append(
                (
                    sum(a * z[0] for a, z in zip(w, c)),
                    sum(a * z[1] for a, z in zip(w, c)),
                )
            )
        Y.append(v)
        E.append(10 * sum(map(abs, trace)) * Q)
    return Y, E


@lru_cache(1)
def grid():
    L = N * ZOOM
    unit = [root(j, L) for j in range(L)]
    return [[unit[((k - 55) * j) % L] for k in BINS] for j in range(L)]


def cap(z):
    # z is a sequence of integer complex products. Carrier shift is exact in magnitude.
    mass = sum(map(up, z))
    curvature = sum(up(x) * (44 * (k - 55)) ** 2 for k, x in zip(BINS, z))
    peak = 0
    for phase in grid():
        a = b = 0
        for (c, d), (e, f) in zip(z, phase):
            a += c * e - d * f
            b += c * f + d * e
        peak = max(peak, a * a + b * b)
    upper = ceil(math.isqrt(peak) + 1 + 4 * mass, Q) + ceil(
        curvature, 8 * (7 * N * ZOOM) ** 2
    )
    return min(upper, mass)


def majorize(Y, E):
    G = [[0] * 4 for _ in range(4)]
    trace = []
    for i in range(4):
        for j in range(i, 4):
            z = [mul(conj(x), y) for x, y in zip(Y[i], Y[j])]
            err = sum(E[i] * (up(y) + E[j]) + E[j] * up(x) for x, y in zip(Y[i], Y[j]))
            if i == j:
                val = sum(x for x, y in z)
                trace.append(val - err)
            else:
                val = cap(z)
            G[i][j] = G[j][i] = val + err
    assert min(trace) > 0
    return G, trace


def perron(G, trace, indices):
    v = [1] * len(indices)
    for it in range(50):
        out = [sum(G[i][j] * a for j, a in zip(indices, v)) for i in indices]
        if it < 49:
            v = [1 + (Q * x) // max(out) for x in out]
    return 1 - max(Fraction(x, y) for x, y in zip(out, v)) / sum(
        trace[i] for i in indices
    )


def fit(Y, E, first, second, indices):
    # Any rational coefficient pair is allowed. Approximate a convenient
    # pair by solving a 2x2 system. Re-evaluate the residual with error bounds.
    total = 0
    for k, j in enumerate(BINS):
        a, b = [[root(-j * u[i], N * 1000) for i in indices] for u in (first, second)]
        y = [Y[i][k] for i in indices]
        c = dot(a, b)
        p = dot(a, a)
        q = dot(b, b)
        det = p[0] * q[0] - sq(c)
        assert det > 0
        z, w = dot(a, y), dot(b, y)
        r = tuple(t // det for t in minus(mul(q, z), mul(c, w)))
        s = tuple(t // det for t in minus(mul(p, w), mul(conj(c), z)))
        for x, t, h, i in zip(y, a, b, indices):
            err = up(minus(minus(x, mul(t, r)), mul(h, s))) + E[i] + 4 * (up(r) + up(s))
            total += err**2
    return total


def prove(x, a, b):
    Y, E = spectrum(x)
    G, trace = majorize(Y, E)

    def both(ix):
        return perron(G, trace, ix), Fraction(
            fit(Y, E, a, b, ix), sum(trace[i] for i in ix)
        )

    lo, hi = both(range(4))
    bad = [both(q) for q in itertools.combinations(range(4), 3)]
    return [lo, hi, min(v[0] for v in bad), min(p - q for p, q in bad)]


def ten(v, upward=False):
    return (
        ceil(v.numerator * 10**6, v.denominator)
        if upward
        else (v.numerator * 10**6) // v.denominator
    )


def run(path, spec):
    name, sha, t, a, b = spec
    assert name == path.name
    result = prove(raw(path, sha, t), a, b)
    return [name, t, *[ten(v, i == 1) for i, v in enumerate(result)]]
