"""Paired 202 ms scenes crossing frequency drift, delay drift and bursts."""
import numpy as np

import conditions
import scenes


MODES = ('steady', 'freq', 'delay', 'joint',
         'steadyBurst', 'freqBurst', 'delayBurst', 'jointBurst')
KEY = {'check': 53731101, 'dev': 53731201, 'test': 53731301}
N = {'check': 4, 'dev': 80, 'test': 400}
assert len({key+j for key in KEY.values() for j in range(10)}) == 10*len(KEY)


def _pulses(pulse, key, i):
    """Reuse one pulse train and one pair of signs for both backgrounds."""
    offsets, waves = pulse
    steady = waves.copy()
    steady[[0, 4]] *= .60
    trains = [(np.broadcast_to(offsets, (5, 4)), steady)]
    signal = conditions._rng(key+1, i)
    signal.integers(620, 681)
    delay, freq, width, gain, phase, amp = scenes.parameters(signal, i)
    lo, hi = (3.4, 5.) if i % 2 else (1.7, 2.7)
    assert np.all((lo*.85 <= amp) & (amp <= hi*1.15))
    sf, sd = 2*conditions._rng(key+9, i).integers(0, 2, 2)-1
    for f, d in ((sf, 0), (0, sd), (sf, sd)):
        offsets = np.empty((5, 4), dtype=int)
        waves = np.empty_like(steady)
        for k, u in enumerate(np.linspace(-1., 1., 5)):
            params = (scenes.K*(delay[1]+d*u*.25), freq+f*u*300.,
                      width, gain, phase[k:k+1], amp[k:k+1])
            offsets[k], wave = scenes.waves(params)
            waves[k] = wave[0]
        waves[[0, 4]] *= .60
        trains.append((offsets, waves))
    return trains


def _reference(signal, key, i):
    """Draw parameters independently and evaluate pulses in sample coordinates."""
    slope = signal.uniform(.65, 1.35)
    freq = signal.uniform(2950, 3820)
    width = signal.uniform(2.6, 4.4)
    gain = signal.uniform(.78, 1.22, 4)
    scale = signal.uniform(3.4, 5.) if i % 2 else signal.uniform(1.7, 2.7)
    phases = signal.uniform(-.8, .8, 5)
    amps = scale*signal.uniform(.85, 1.15, 5)
    bits = conditions._rng(key+9, i).integers(0, 2, 2)
    df = 150. if bits[0] else -150.
    ds = .125 if bits[1] else -.125
    pulses = {}
    for name in ('steady', 'freq', 'delay', 'joint'):
        for k in range(5):
            hz = freq+(k-2)*df if name in ('freq', 'joint') else freq
            step = slope+(k-2)*ds if name in ('delay', 'joint') else slope
            for ch in range(4):
                delay = ch*step
                off = round(delay)
                z = np.arange(off-18, off+19)-delay
                angle = 2*np.pi*hz*z/16000+.012*z*z
                env = np.exp(-.5*(z/width)**2)
                wave = amps[k]*gain[ch]*env*np.cos(angle+phases[k])
                pulses[name, k, ch] = off, wave*.60 if k in (0, 4) else wave
    return pulses


def _verify(raw, noise, burst, clocks, key, i):
    """Replay the clocks and spikes, then directly sum each row's retained clicks."""
    signal = conditions._rng(key+1, i)
    start = min(signal.integers(620, 681),
                871-int(conditions._rng(key+3, i).integers(62, 248)))
    ticks = np.array([[0, 35, 80, 135, 200], [0, 65, 120, 165, 200],
                      [0, 42, 90, 142, 200], [0, 58, 110, 158, 200]]*2)
    ticks[4:, 2] = [90, 110, 94, 106]
    times = start+(ticks*3232+100)//200
    times[:, 1:4] += conditions._rng(key+2, i).integers(-16, 17, 3)
    assert np.array_equal(times, clocks)
    assert np.all(times[:, 4]-times[:, 0] == 3232)
    assert times.min()-24 >= 512 and times.max()+24 < 4096
    assert np.diff(times, axis=1).min() > 49

    rng = conditions._rng(key+7, i)
    indices = rng.integers(512, 4060, 24)
    bits = rng.integers(0, 2, 24)
    replay = noise*1.5
    for j, (t, bit) in enumerate(zip(indices, bits)):
        replay[j//6, t] += 12. if bit else -12.
    assert np.array_equal(burst, replay)

    pulses = _reference(signal, key, i)
    assert raw.shape == (8, 30, 4, 4096) and raw.dtype == np.float32
    assert np.isfinite(raw).all()
    for mode, rows in zip(MODES, raw):
        bg = replay if mode.endswith('Burst') else noise
        name = mode.removesuffix('Burst')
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
                for ch in range(4):
                    offset, wave = pulses[name, k, ch]
                    left = times[form, k]+offset-18
                    assert 512 <= left and left+37 <= 4096
                    expected[ch, left:left+37] += wave
            reference = expected.astype(np.float32)
            if not np.array_equal(rows[row], reference):
                eps = np.finfo(np.float32).eps
                np.testing.assert_allclose(rows[row], reference, rtol=eps, atol=eps,
                                           err_msg=f'{mode} row {row}')


def make(split, i):
    """Return eight modes of 30 windows, four shared clocks and a row permutation."""
    if split not in N or not isinstance(i, (int, np.integer)) or not 0 <= i < N[split]:
        raise ValueError('Unknown split or out-of-range background index')
    key = KEY[split]
    tag = 'panel4-'+split
    scenes.SEED[tag] = key
    base, pulse, clocks, _ = scenes.background(tag, i)
    noise = base[scenes.LAG.index(-1)]
    times = clocks[scenes.MS.index(202)]
    burst = conditions._burst(noise, key, i)
    trains = _pulses(pulse, key, i)
    raw = np.empty((len(MODES), 30, 4, 4096), dtype=np.float32)
    for b, bg in enumerate((noise, burst)):
        for m, train in enumerate(trains):
            raw[4*b+m] = conditions._windows(bg, train, times)
    _verify(raw, noise, burst, times, key, i)
    order = conditions._rng(key+8, i).permutation(240)
    assert np.array_equal(np.sort(order), np.arange(240))
    return raw, times[:4].copy(), order
