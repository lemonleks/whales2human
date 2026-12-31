"""Paired synthetic choice panels. Only shuffled windows go to readers."""

import numpy as np

import panels
import scenes
import signals


KEY = {'check': 96284101, 'dev': 96284201, 'test': 96284301}
N = {'check': 4, 'dev': 100, 'test': 240}
EXTRA = ('natural16', 'equal16', 'near16', 'wide16', 'wide0', 'wide64')
MODES = panels.NAMES + EXTRA
assert len({key + j for key in KEY.values() for j in range(9)}) == 9 * len(KEY)
panels.KEY.update(KEY)
panels.N.update(N)


def _check_burst(key, i, noise, burst, rows, pulse, clocks):
    # Replay every addition in draw order, including repeated spike times.
    rng = np.random.Generator(np.random.PCG64([key + 7, i]))
    times = rng.integers(512, 4060, (4, 6))
    signs = rng.integers(0, 2, (4, 6))
    replay = noise * 1.5
    for ch in range(4):
        for t, positive in zip(times[ch], signs[ch]):
            replay[ch, t] += 12.0 if positive else -12.0
    assert replay.tobytes() == burst.tobytes()
    assert rows[0].tobytes() == replay.astype(np.float32).tobytes()
    panels._check(rows, replay, pulse, clocks)


def make(split, i):
    """Return canonical windows, complete target clocks, slopes and a shuffle.

    Shapes are (18, 30, 4, 4096), (18, 4, 5), (18, 2) and (540,).
    Slopes are target then rival in samples/channel, with NaN for no rival.
    Apply the permutation to the first two axes flattened in C order.
    """
    if split not in N or not isinstance(i, (int, np.integer)) or not 0 <= i < N[split]:
        raise ValueError('Unknown split or out-of-range background index')
    key = KEY[split]
    check = split == 'check'
    original, targets, _ = panels.make(split, i)
    channel, times, gradients, _ = signals.make(key, i, check=check)

    # The two generators must agree on every row of their shared scenes.
    for name, equivalent in (('solo202', 'solo'), ('lag4-202', 'natural0'),
                             ('lag8-202', 'natural8')):
        m = MODES.index(name)
        j = signals.MODES.index(equivalent)
        assert np.array_equal(original[m].view(np.uint32), channel[j].view(np.uint32))
        np.testing.assert_array_equal(targets[m], times)

    raw = np.empty((len(MODES), 30, 4, 4096), dtype=np.float32)
    truth = np.empty((len(MODES), 4, 5), dtype=np.int64)
    slopes = np.empty((len(MODES), 2), dtype=np.float64)
    n = len(panels.NAMES)
    raw[:n] = original
    truth[:n] = targets
    slopes[:n] = gradients[signals.MODES.index('solo')]
    slopes[3:6] = gradients[signals.MODES.index('natural0')]
    slopes[6:9] = gradients[signals.MODES.index('natural8')]
    for m, name in enumerate(EXTRA, n):
        j = signals.MODES.index(name)
        raw[m] = channel[j]
        truth[m] = times
        slopes[m] = gradients[j]

    # Geometry uses stream 6. The inherited burst also used 6, so replace
    # its entire packet using stream 7 and the original float64 background.
    base, pulse, clocks, _ = signals._background(key, i)
    noise = base[scenes.LAG.index(-1)]
    clock = clocks[scenes.MS.index(202)]
    burst = panels._burst(noise, key + 1, i)
    b = MODES.index('burst202')
    raw[b] = scenes.windows(burst, pulse, clock, check=check)
    shuffle = np.random.Generator(np.random.PCG64([key + 8, i]))
    order = shuffle.permutation(len(MODES) * 30)

    if check:
        # Both generators have independently rebuilt the source rows.
        # Check the final selection byte for byte, including the new burst.
        assert not np.array_equal(raw[b, 0], original[b, 0])
        _check_burst(key, i, noise, burst, raw[b], pulse, clock)
        for m, name in enumerate(MODES):
            if m == b:
                continue
            src = (original[panels.NAMES.index(name)] if name in panels.NAMES
                   else channel[signals.MODES.index(name)])
            assert np.array_equal(raw[m].view(np.uint32), src.view(np.uint32)), name
        assert np.isfinite(raw).all()
        assert np.all(truth[9:] == times)
        assert np.all(truth[b] == clock[:4])
        np.testing.assert_array_equal(np.sort(order), np.arange(540))
    return raw, truth, slopes, order
