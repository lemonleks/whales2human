"""Predict an earlier direct arrival from two local gaps. Assumptions in plan.md."""

import hashlib
import math
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf

RATE = 9766
DIGEST = "fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac"
LOCATORS = np.array(
    [[74779298, 74779292, 74779281, 74779277], [74779504, 74779549, 74779642, 74779691]]
)
# H, h, Z, maximum separation, c
BROAD = ((340, 360), (170, 185), (95, 102), 102, (1400, 1600))
NOMINAL = (
    (350, 350),
    (175, 175),
    (F(994987, 10000), F(994988, 10000)),
    100,
    (1500, 1500),
)


def read(path):
    assert path.stat().st_size == 463372703
    with path.open("rb") as file:
        assert hashlib.file_digest(file, "sha256").hexdigest() == DIGEST
    size = 16384
    start = 127 * 60 * RATE
    first = start + (LOCATORS.min() - start) // 15360 * 15360 - 512
    assert LOCATORS.max() < first + size - 512
    with sf.SoundFile(path) as audio:
        assert (audio.samplerate, audio.channels, audio.subtype) == (RATE, 4, "PCM_16")
        audio.seek(int(first))
        raw = audio.read(size, dtype="int16")
        center = int(LOCATORS[0, 0])
        audio.seek(center - RATE)
        pressure = audio.read(2 * RATE, dtype="int16")[:, 0].astype(np.int64)
    f = np.fft.rfftfreq(size, 1 / RATE)
    band = 2 * np.clip((f - 1650) / 300, 0, 1) * np.clip((4700 - f) / 200, 0, 1)
    spectrum = np.fft.rfft(raw.T / 32768) * band
    marks = []
    for row in LOCATORS:
        ticks = []
        for j, index in enumerate(row):
            grid = index - first + np.arange(-32, 33) / 32
            envelope = abs(np.exp(2j * np.pi * np.outer(grid, f / RATE)) @ spectrum[j])
            assert envelope[32] >= envelope[0] and envelope[32] > envelope[-1]
            peak = int(envelope.argmax())
            assert 0 < peak < 64
            ticks.append(F(int(index)) + F(peak - 32, 32))
        marks.append(ticks)
    return np.array(marks), pressure


def constructions(ticks):
    time = (ticks.astype(float) - 74779297.95859288) / RATE
    line = np.array([0.0, 25.0, 75.0, 100.0])[:, None] * [0.1, 0, math.sqrt(0.99)] + [
        0,
        0,
        175,
    ]

    def arrivals(point, epoch):
        return epoch + np.linalg.norm(line - point, axis=1) / 1500

    def check(name, signals, limit):
        error = np.max(abs(time - signals)) * 1e6
        print(name, "max error in microseconds", round(error, 4))
        assert error < limit

    r = 2142.741
    reflected = np.array(
        [
            arrivals([-0.605 * r, math.sqrt(1 - 0.605**2) * r, z], -1.438195)
            for z in (700 - 273.423, -273.423)
        ]
    )
    check("separate bottom and surface paths", reflected, 125)
    for name, a, ta, b, tb, limit in (
        (
            "independent",
            [1157.042553, -1631.334562, 174.806521],
            -1.333212001665,
            [-1154.578034, 0, 1.676092],
            -0.757086002243,
            125,
        ),
        (
            "possible reply",
            [237.582642, -5779.704859, 348.999990],
            -3.858382199898,
            [-15.881854, -751.579773, 1.000010],
            -0.493032815456,
            250,
        ),
    ):
        check(name, np.array([arrivals(a, ta), arrivals(b, tb)]), limit)
        lag = tb - ta - math.dist(a, b) / 1500
        assert tb > ta and (lag < 0 if name == "independent" else lag >= 0.001)
        print("  second emission minus first receipt in ms", round(1000 * lag, 5))


def root(x, upper):
    n = 10**9
    return F(math.isqrt(math.floor(x * n * n)) + int(upper), n)


def lead(gap, deep, error, box, step=0):
    """Outward enclosure in seconds. No time difference across receivers is used."""
    (H0, H1), (h0, h1), (Z0, Z1), length, (c0, c1) = box
    g0, g1 = gap - 2 * error, gap + 2 * error
    j0, j1 = deep - 2 * error, deep + 2 * error
    if g0 <= 0 or j0 <= g1:
        return None
    allowance = j1 * F(length * c1, 2 * H0)
    w0, w1 = (Z0 - allowance) / (j1 - g0), (Z1 + allowance) / (j0 - g1)
    if step >= 2:
        q = j1 * F(c1, 2 * H0)
        w1 = min(w1, length * root(1 + q * q, True) / (j0 - g1))
    bottom0, bottom1 = max(0, h0 - g1 * w1), min(H1, h1 - g0 * w0)
    k0, k1 = F(2 * H0, c1 * c1), F(2 * H1, c0 * c0)
    p0, p1 = w0 - g1 / (2 * k0), w1 - g0 / (2 * k1)
    a0, a1 = 2 * (1 - F(h1, H0)) * bottom0, 2 * (1 - F(h0, H1)) * bottom1
    if step:
        a0 = max(0, min(2 * (1 - F(h, H0)) * (h - g1 * w1) for h in (h0, h1)))
    if bottom0 > bottom1 or p0 <= 0 or p0 * p0 <= a1 / k0:
        return None
    return a0 / (p1 + root(p1 * p1 - a0 / k1, True)), a1 / (
        p0 + root(p0 * p0 - a1 / k0, False)
    )


def latest(b, s, deep, error, box):
    """Latest physical direct time on the clock of the shallow hydrophone."""
    (water, _), depths, _, length, (_, speed) = box
    j = deep - 2 * error
    q = (deep + 2 * error) * F(speed, 2 * water)
    m = length * root(1 + q * q, True)

    def corner(h, first):
        gap = s + error - first
        assert j > gap
        minimum = (1 - F(h, water)) * (h * (j - gap) / m - gap)
        return first - minimum

    return max(corner(h, x) for h in depths for x in (b - error, b + error))


def compare(marks, pressure, step):
    zero = int(LOCATORS[0, 0])

    def rms(tick):
        i = tick - zero + RATE
        x = pressure[i - 17 : i + 17]
        assert len(x) == 34 and min(x) > -32768 and max(x) < 32767
        return math.sqrt(int(np.sum(np.diff(x) ** 2)) / 33)

    nearby = [
        zero + sign * round(F((240 + 10 * k) * RATE, 1000))
        for k in range(40)
        for sign in (-1, 1)
    ]
    controls = sorted(map(rms, nearby))
    median = (controls[39] + controls[40]) / 2
    noise = [0, median, 2 * median, controls[75], controls[-1]]
    positive = [rms(int(i)) for i in LOCATORS[:, 0]]
    assert min(positive) > 2 * median
    print("Observed", *np.round(positive, 4), "nuisance", *np.round(noise, 4))

    def window(lo, hi):
        return range(math.floor(lo * RATE) - 1, math.ceil(hi * RATE) + 2)

    for label, box in (("broad", BROAD), ("nominal", NOMINAL)):
        for us in (125, 250, 500, 1000):
            e = F(us, 10**6)
            for tag, raw in (("refined", marks), ("integer", LOCATORS)):
                print(label, us, tag, end=" ")
                b, s, y, t = [F(int(v * 32), 32 * RATE) for v in raw[:, [0, 3]].T.flat]
                span = lead(s - b, t - y, e, box, step)
                assert (
                    lead((s + 7) - (b + 7), (t - 11) - (y - 11), e, box, step) == span
                )
                if span is None:
                    print("no geometric bound")
                    continue
                lo, hi = span
                upper = b - lo + 2 * e
                if step == 3:
                    physical = latest(b, s, t - y, e, box)
                    assert (
                        latest(b + 7, s + 7, (t - 11) - (y - 11), e, box)
                        == physical + 7
                    )
                    upper = min(upper, physical + e)
                direct = window(b - hi - 2 * e, upper)
                assert direct
                bottom = window(b - e, b + e)
                print(
                    "lead ms",
                    round(float(lo) * 1000, 4),
                    round(float(hi) * 1000, 4),
                    "centers",
                    direct[0],
                    direct[-1],
                    bottom[0],
                    bottom[-1],
                    end=" ",
                )
                if bottom[0] - direct[-1] < 34:
                    print("overlap")
                    continue
                d = max(map(rms, direct))
                level = min(map(rms, bottom))
                ratios = [
                    (d + n) / (level - n) if n < level else math.inf for n in noise
                ]
                print(
                    "levels",
                    round(d, 4),
                    round(level, 4),
                    "bounds",
                    *np.round(ratios, 5),
                    "minimum nuisance for equality",
                    round(max(0, (level - d) / 2), 4),
                )
                if step == 0 and label == "broad" and us == 125:
                    shifted = []
                    for ms in range(25, 201, 25):
                        lag = round(F(ms * RATE, 1000))
                        assert direct[-1] - lag + 34 <= direct[0]
                        assert (
                            min(abs(t - lag - c) for t in direct for c in nearby) >= 34
                        )
                        high = max(rms(t - lag) for t in direct)
                        shifted.append((high + noise[2]) / (level - noise[2]))
                    print(
                        "earlier",
                        *np.round(shifted, 5),
                        "below one",
                        sum(x < 1 for x in shifted),
                        "at most observed",
                        sum(x <= ratios[2] for x in shifted),
                    )


if __name__ == "__main__":
    refined, pressure = read(Path(sys.argv[1]))
    print("ticks", refined.astype(float).tolist())
    constructions(refined)
    for step, method in enumerate(
        (
            "original",
            "shared depth",
            "shared depth and displacement",
            "shared timestamp",
        )
    ):
        print(method)
        compare(refined, pressure, step)
