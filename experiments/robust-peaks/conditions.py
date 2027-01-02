"""Paired 202 ms scenes with endpoint attenuation and impulsive noise."""
import numpy as np

import scenes


MODES = ('solo', 'weak', 'burst', 'both')
KEY = {'check': 17562101, 'dev': 17562201, 'test': 17562301}
N = {'check': 4, 'dev': 120, 'test': 400}
assert len({key+j for key in KEY.values() for j in range(9)}) == 9*len(KEY)


def _rng(seed, i):
    return np.random.Generator(np.random.PCG64([seed, i]))


def _burst(noise, key, i):
    rng = _rng(key+7, i)
    times = rng.integers(512, 4060, (4, 6))
    signs = 2*rng.integers(0, 2, (4, 6))-1
    bg = 1.5*noise
    np.add.at(bg, (np.arange(4)[:, None], times), 12*signs)
    return bg


def _verify(raw, noise, pulse, clocks, key, i):
    """Replay the clocks and spikes, then mix only the pulses present in each row."""
    start = min(_rng(key+1, i).integers(620, 681),
                871-int(_rng(key+3, i).integers(62, 248)))
    jitter = _rng(key+2, i).integers(-16, 17, 3)
    # Cumulative times before stretching. The swap moves only the middle pulse.
    ticks = np.array([[0, 35, 80, 135, 200], [0, 65, 120, 165, 200],
                      [0, 42, 90, 142, 200], [0, 58, 110, 158, 200]]*2)
    ticks[4:, 2] = [90, 110, 94, 106]
    times = start+(ticks*3232+100)//200
    times[:, 1:4] += jitter
    assert np.array_equal(times, clocks)
    assert np.all(times[:, 4]-times[:, 0] == 3232)
    assert times.min()-24 >= 512 and times.max()+24 < 4096
    assert np.diff(times, axis=1).min() > 49

    rng = _rng(key+7, i)
    indices = rng.integers(512, 4060, 24)
    bits = rng.integers(0, 2, 24)
    replay = noise*1.5
    for j, (t, bit) in enumerate(zip(indices, bits)):
        replay[j//6, t] += 12. if bit else -12.

    offsets, waves = pulse
    assert np.isfinite(raw).all()
    for mode, rows in zip(MODES, raw):
        bg = replay if mode in ('burst', 'both') else noise
        assert np.all(rows[:, :, :512] == rows[0, :, :512])
        for row in range(30):
            keep = range(5)
            if row < 2:
                form, keep = 0, (() if row == 0 else (0, 4))
            elif row < 6:
                form = row-2
            elif row < 26:
                form, missing = divmod(row-6, 5)
                keep = [k for k in range(5) if k != missing]
                t = times[form, missing]
                assert np.array_equal(rows[row, :, t-24:t+25], rows[0, :, t-24:t+25])
            else:
                form = row-22
                for k in (0, 1, 3, 4):
                    t = times[form, k]
                    assert np.array_equal(rows[row, :, t-24:t+25], rows[form-2, :, t-24:t+25])
            expected = bg.copy()
            for k in keep:
                factor = .60 if mode in ('weak', 'both') and k in (0, 4) else 1.
                for ch, offset in enumerate(offsets):
                    left = times[form, k]+offset-18
                    assert 512 <= left and left+37 <= 4096
                    expected[ch, left:left+37] += factor*waves[k, ch]
            assert rows[row].tobytes() == expected.astype(np.float32).tobytes(), (mode, row)


def make(split, i):
    """Return canonical 4 x 30 windows, four shared five-pulse clocks and a permutation."""
    if split not in N or not isinstance(i, (int, np.integer)) or not 0 <= i < N[split]:
        raise ValueError('Unknown split or out-of-range background index')
    key = KEY[split]
    tag = 'conditions-'+split
    scenes.SEED[tag] = key
    base, pulse, clocks, _ = scenes.background(tag, i)
    noise = base[scenes.LAG.index(-1)]
    times = clocks[scenes.MS.index(202)]
    offsets, waves = pulse
    weak = waves.copy()
    weak[[0, 4]] *= .60
    burst = _burst(noise, key, i)
    raw = np.empty((4, 30, 4, 4096), dtype=np.float32)
    for m, (bg, signal) in enumerate(((noise, pulse), (noise, (offsets, weak)),
                                      (burst, pulse), (burst, (offsets, weak)))):
        raw[m] = scenes.windows(bg, signal, times)
    _verify(raw, noise, pulse, times, key, i)
    order = _rng(key+8, i).permutation(120)
    assert np.array_equal(np.sort(order), np.arange(120))
    return raw, times[:4].copy(), order
