"""Paired synthetic 202 ms scenes with controlled interchannel delays.

The first axis follows MODES. Each packet has the 30 rows of scenes.windows.
The order vector indexes the first two axes flattened in C order.
"""
import numpy as np
from scipy.signal import lfilter

import scenes


# Rival lag (ms), displacement of its fourth pulse (samples), absolute
# slope separation (samples/channel). None leaves the slopes natural.
_DESIGN = {
    'solo':     (None,   0, None),
    'natural8': (8,      0, None),
    'natural16': (4,   -16, None),
    'natural0': (4,      0, None),
    'equal16':  (4,    -16, 0.00),
    'equal0':   (4,      0, 0.00),
    'near16':   (4,    -16, 0.10),
    'near0':    (4,      0, 0.10),
    'wide16':   (4,    -16, 0.60),
    'wide0':    (4,      0, 0.60),
    'wide64':   (4,     64, 0.60),
}
MODES = tuple(_DESIGN)


def _stream(key, i, j):
    return np.random.Generator(np.random.PCG64([key + j, i]))


def _background(key, i):
    # The scene generator takes a split name. Scope this binding to one call.
    absent = object()
    previous = scenes.SEED.get('channel', absent)
    scenes.SEED['channel'] = key
    try:
        return scenes.background('channel', i)
    finally:
        if previous is absent:
            del scenes.SEED['channel']
        else:
            scenes.SEED['channel'] = previous


def _sources(key, i):
    # Replay the start and amplitude-class draws preceding the parameters.
    signal = _stream(key, i, 1)
    signal.integers(620, 681)
    target = scenes.parameters(signal, i)
    second = _stream(key, i, 4)
    second.integers(64, 129)
    rival = scenes.parameters(second, int(second.integers(2)))
    return target, rival


def make(key, i, check=False):
    """Return ordered float32 windows, four target clocks, slopes and shuffle.

    Shapes are (11, 30, 4, 4096), (4, 5), (11, 2) and (330,). Slopes
    are target then rival in samples/channel, with NaN for the absent rival.
    Set check=True to reconstruct every row independently by pulse inclusion.
    """
    base, pulse, clocks, shuffle = _background(key, i)
    noise = base[scenes.LAG.index(-1)]
    times = clocks[scenes.MS.index(202)]
    start = int(times[0, 0])
    target, rival = _sources(key, i)
    for replay, original in zip(scenes.waves(target), pulse):
        np.testing.assert_array_equal(replay, original)

    geometry = _stream(key, i, 6)
    sign = 2 * int(geometry.integers(2)) - 1
    slope = geometry.uniform(.65, .75) if sign > 0 else geometry.uniform(1.25, 1.35)
    controlled = scenes.waves((scenes.K * slope, *target[1:]))
    raw = np.empty((len(MODES), 30, 4, 4096), dtype=np.float32)
    slopes = np.empty((len(MODES), 2), dtype=np.float64)
    for m, (lag, shift, distance) in enumerate(_DESIGN.values()):
        if distance is None:
            current = pulse
            other = scenes.waves(rival)
            slopes[m] = target[0][1], rival[0][1] if lag is not None else np.nan
        else:
            second_slope = slope + sign * distance
            current = controlled
            other = scenes.waves((scenes.K * second_slope, *rival[1:]))
            slopes[m] = slope, second_slope

        bg = noise.copy()
        if lag is not None:
            centers = start + 16 * (lag + np.array([0, 41, 93, 140, 200]))
            centers[3] += shift
            scenes.add(bg, centers, other)
            if distance is None and shift == 0:
                np.testing.assert_array_equal(bg, base[scenes.LAG.index(lag)])
        raw[m] = scenes.windows(bg, current, times, check=check)

    order = shuffle.permutation(len(MODES) * 30)
    if check:
        _check(key, i, raw, times, noise, slopes, order, target, rival)
    return raw, times[:4].copy(), slopes, order


def _inject(x, centers, pulse, keep):
    """Place selected pulses by channel and slice, independently of scenes.add."""
    offsets, waves = pulse
    for p in keep:
        for ch in range(4):
            center = int(centers[p] + offsets[ch])
            assert 512 <= center - 18 and center + 19 <= x.shape[1]
            x[ch, center - 18:center + 19] += waves[p, ch]


def _check(key, i, raw, times, noise, slopes, order, target, rival):
    # Reconstruct the noise and target clocks using cumulative times for all
    # four forms and their four gap swaps. Interior jitter is shared by form.
    rng = _stream(key, i, 0)
    sd, a = rng.uniform(.85, 1.15), rng.uniform(.12, .45)
    x = lfilter([np.sqrt(1 - a * a)], [1., -a], rng.standard_normal((4, 4096)), axis=1)
    gain, freq = rng.uniform(.06, .27), rng.uniform(.1, .45)
    x += gain * np.sin(freq * np.arange(4096) + rng.uniform(-3, 3, (4, 1)))
    x *= sd
    assert x.tobytes() == noise.tobytes()

    start = min(int(_stream(key, i, 1).integers(620, 681)),
                871 - int(_stream(key, i, 3).integers(62, 248)))
    interior = np.array([[35, 80, 135], [65, 120, 165], [42, 90, 142], [58, 110, 158],
                         [35, 90, 135], [65, 110, 165], [42, 94, 142], [58, 106, 158]])
    clocks = np.full((8, 5), start, dtype=int)
    clocks[:, 1:4] += np.rint(interior * 3232 / 200).astype(int)
    clocks[:, 1:4] += _stream(key, i, 2).integers(-16, 17, size=3)
    clocks[:, 4] += 3232
    np.testing.assert_array_equal(times, clocks)
    np.testing.assert_array_equal(order, _stream(key, i, 5).permutation(330))
    np.testing.assert_array_equal(np.sort(order), np.arange(330))

    geometry = _stream(key, i, 6)
    direction = (-1, 1)[int(geometry.integers(2))]
    low, high = (1.25, 1.35) if direction < 0 else (.65, .75)
    t = geometry.uniform(low, high)
    near, wide = t + direction * .10, t + direction * .60
    expected = np.empty((11, 2))
    expected[:4] = target[0][1], rival[0][1]
    expected[0, 1] = np.nan
    expected[4:, 0] = t
    expected[4:, 1] = [t, t, near, near, wide, wide, wide]
    np.testing.assert_array_equal(slopes, expected)

    # Reference rival centers relative to the common start, in samples.
    fourth = (None, 2368, 2288, 2304, 2288, 2304, 2288, 2304, 2288, 2304, 2368)
    for m, (first, second) in enumerate(expected):
        bg = x.copy()
        if m:
            offsets = [64, 720, 1552, fourth[m], 3264]
            if m == 1:
                offsets = [128, 784, 1616, 2368, 3328]
            other = scenes.waves((np.arange(4) * second, *rival[1:]))
            _inject(bg, start + np.array(offsets), other, range(5))
        current = scenes.waves((np.arange(4) * first, *target[1:]))
        for row in range(30):
            mixed = bg.copy()
            if row == 1:
                _inject(mixed, clocks[0], current, (0, 4))
            elif 2 <= row <= 5:
                _inject(mixed, clocks[row - 2], current, range(5))
            elif 6 <= row <= 25:
                form, missing = divmod(row - 6, 5)
                keep = [p for p in range(5) if p != missing]
                _inject(mixed, clocks[form], current, keep)
            elif row >= 26:
                _inject(mixed, clocks[4 + row - 26], current, range(5))
            assert mixed.astype(np.float32).tobytes() == raw[m, row].tobytes(), (i, m, row)
