"""Paired synthetic mixtures for the D2 and D3 comparison.

A background is the unit of splitting. The caller must pass only shuffled
waveforms to readers. Keep the permutation and target clocks for scoring.
"""
import numpy as np

import scenes


N = {'check': 8, 'cal': 100, 'dev': 120, 'test': 400}
KEY = {'check': 11620311, 'cal': 21620311, 'dev': 31620311, 'test': 41620311}
NAMES = ('solo198', 'solo200', 'solo202',
         'lag4-198', 'lag4-200', 'lag4-202',
         'lag8-198', 'lag8-200', 'lag8-202',
         'weak202', 'burst202', 'echo202')
DELAY = 96
assert len({k+j for k in KEY.values() for j in range(7)}) == 7*len(KEY)


def _burst(noise, key, i):
    rng = np.random.Generator(np.random.PCG64([key+6, i]))
    times = rng.integers(512, 4060, (4, 6))
    signs = 2*rng.integers(0, 2, (4, 6))-1
    out = 1.5*noise
    # Coincident spikes add algebraically, including cancellation.
    np.add.at(out, (np.arange(4)[:, None], times), 12*signs)
    return out


def _echo(noise, pulse, clocks):
    # Construct only the target in float64. Remove omitted pulses before
    # making the delayed copy and round just once after mixing with noise.
    direct = np.zeros((30, 4, 4096), dtype=np.float64)
    for row, clock in zip((2, 3, 4, 5, 26, 27, 28, 29), clocks):
        scenes.add(direct[row], clock, pulse)
    for t in clocks[0, [0, 4]]:
        direct[1, :, t-24:t+25] = direct[2, :, t-24:t+25]
    for f, clock in enumerate(clocks[:4]):
        for k, t in enumerate(clock):
            row = 6+5*f+k
            direct[row] = direct[2+f]
            direct[row, :, t-24:t+25] = 0.
    mixed = noise+direct
    mixed[:, :, DELAY:] += 0.55*direct[:, :, :-DELAY]
    return mixed.astype(np.float32)


def _check(rows, bg, pulse, clocks, weak=False, echo=False):
    """Rebuild each row by injecting present pulses only, channel by channel."""
    offsets, waves = pulse
    assert np.array_equal(rows[0], bg.astype(np.float32))
    assert np.all(rows[:, :, :512] == rows[0, :, :512])
    for row in range(1, 30):
        if row == 1:
            form, keep = 0, (0, 4)
        elif row < 6:
            form, keep = row-2, range(5)
        elif row < 26:
            form, missing = divmod(row-6, 5)
            keep = [k for k in range(5) if k != missing]
            t = clocks[form, missing]
            for shift in ((0, 96) if echo else (0,)):
                band = slice(t+shift-24, t+shift+25)
                assert np.array_equal(rows[row, :, band], rows[0, :, band])
        else:
            form, keep = row-22, range(5)
        expected = bg.copy()
        for k in keep:
            amplitude = 0.60 if weak and k in (0, 4) else 1.
            for ch, offset in enumerate(offsets):
                left = clocks[form, k]+offset-18
                assert 512 <= left and left+37 <= 4096
                wave = waves[k, ch]*amplitude
                expected[ch, left:left+37] += wave
                if echo:
                    pos = left+96
                    width = max(0, min(37, 4096-pos))
                    expected[ch, pos:pos+width] += wave[:width]*0.55
        assert np.array_equal(rows[row], expected.astype(np.float32)), row


def make(split, i):
    """Return canonical 12 x 30 windows, four complete clocks per mode, and shuffle."""
    if split not in N or not isinstance(i, (int, np.integer)) or not 0 <= i < N[split]:
        raise ValueError('Unknown split or out-of-range background index')
    tag = 'mixtures-'+split
    scenes.SEED[tag] = KEY[split]
    base, pulse, clocks, shuffle = scenes.background(tag, i)
    check = split == 'check'
    raw = np.empty((len(NAMES), 30, 4, 4096), dtype=np.float32)
    truth = np.empty((len(NAMES), 4, 5), dtype=np.int64)
    assert scenes.MS == (198, 200, 202)
    noise = base[scenes.LAG.index(-1)]
    for j, lag in enumerate((-1, 4, 8)):
        bg = base[scenes.LAG.index(lag)]
        for d, clock in enumerate(clocks):
            m = 3*j+d
            raw[m] = scenes.windows(bg, pulse, clock, check)
            truth[m] = clock[:4]
            if check:
                _check(raw[m], bg, pulse, clock)

    clock = clocks[2]
    off, wave = pulse
    weak = wave.copy()
    weak[[0, 4]] *= 0.60
    burst = _burst(noise, KEY[split], i)
    raw[9] = scenes.windows(noise, (off, weak), clock, check)
    raw[10] = scenes.windows(burst, pulse, clock, check)
    raw[11] = _echo(noise, pulse, clock)
    truth[9:] = clock[:4]
    order = shuffle.permutation(360)
    if check:
        _check(raw[9], noise, pulse, clock, weak=True)
        _check(raw[10], burst, pulse, clock)
        _check(raw[11], noise, pulse, clock, echo=True)
        assert np.array_equal(raw[11, 0], raw[2, 0])
        assert np.array_equal(np.sort(order), np.arange(360))
        assert np.isfinite(raw).all()
        assert np.all(clocks[:, :, 0] == clocks[0, 0, 0])
        assert 620 <= clocks[0, 0, 0] <= 680
        assert np.all(np.diff(clocks, axis=-1) > 96+48)
        assert np.array_equal(clocks[:, :4, 3:], clocks[:, 4:, 3:])
        lengths = np.array([198, 200, 202]*3+[202]*3)
        assert np.all(truth[:, :, 4]-truth[:, :, 0] == 16*lengths[:, None])
        assert np.array_equal(truth[:3], truth[3:6])
        assert np.array_equal(truth[:3], truth[6:9])
        assert np.all(truth[9:] == truth[2])
    return raw, truth, order
