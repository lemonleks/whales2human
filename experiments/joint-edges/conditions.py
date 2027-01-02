"""Paired 202 ms scenes with weak endpoints, impulsive noise and linear drift."""
import numpy as np

import scenes


MODES = ('solo', 'weak', 'burst', 'both', 'drift', 'mixed')
KEY = {'check': 26371101, 'dev': 26371201, 'test': 26371301}
N = {'check': 4, 'dev': 80, 'test': 400}
assert len({key+j for key in KEY.values() for j in range(10)}) == 10*len(KEY)


def _rng(seed, i):
    return np.random.Generator(np.random.PCG64([seed, i]))


def _burst(noise, key, i):
    rng = _rng(key+7, i)
    times = rng.integers(512, 4060, (4, 6))
    signs = 2*rng.integers(0, 2, (4, 6))-1
    bg = 1.5*noise
    np.add.at(bg, (np.arange(4)[:, None], times), 12*signs)
    return bg


def _drift(key, i):
    signal = _rng(key+1, i)
    signal.integers(620, 681)  # Start draw in scenes.background.
    delay, freq, width, gain, phase, amp = scenes.parameters(signal, i)
    sf, sd = 2*_rng(key+9, i).integers(0, 2, 2)-1
    offsets = np.empty((5, 4), dtype=int)
    waves = np.empty((5, 4, len(scenes.U)))
    for k, u in enumerate(np.linspace(-1., 1., 5)):
        slope = delay[1]+sd*u*.25
        params = (scenes.K*slope, freq+sf*u*300., width, gain,
                  phase[k:k+1], amp[k:k+1])
        offsets[k], wave = scenes.waves(params)
        waves[k] = wave[0]
    waves[[0, 4]] *= .60
    return offsets, waves


def _windows(bg, pulse, times):
    """Apply the scenes.windows masks with one delay vector per click."""
    offsets, waves = pulse
    raw = np.empty((30, 4, 4096), dtype=np.float32)
    raw[0] = raw[1] = bg
    for row, t in zip((2, 3, 4, 5, 26, 27, 28, 29), times):
        mixed = bg.copy()
        ix = t[:, None, None]+offsets[:, :, None]+scenes.U
        assert ix.min() >= 512 and ix.max() < 4096
        mixed[scenes.K[None, :, None], ix] += waves
        raw[row] = mixed
    for t in times[0, [0, 4]]:
        raw[1, :, t-24:t+25] = raw[2, :, t-24:t+25]
    for f in range(4):
        for k, t in enumerate(times[f]):
            row = 6+5*f+k
            raw[row] = raw[2+f]
            raw[row, :, t-24:t+25] = raw[0, :, t-24:t+25]
    return raw


def _reference_pulses(signal, key, i):
    """Replay the parameter draws and evaluate each channel in sample coordinates."""
    slope = signal.uniform(.65, 1.35)
    freq = signal.uniform(2950, 3820)
    width = signal.uniform(2.6, 4.4)
    gain = signal.uniform(.78, 1.22, 4)
    scale = signal.uniform(3.4, 5.) if i % 2 else signal.uniform(1.7, 2.7)
    phases = signal.uniform(-.8, .8, 5)
    amps = scale*signal.uniform(.85, 1.15, 5)
    bits = _rng(key+9, i).integers(0, 2, 2)
    df = 150. if bits[0] else -150.
    ds = .125 if bits[1] else -.125
    pulses = {}
    for drifting in (False, True):
        for k in range(5):
            step = k-2 if drifting else 0
            for ch in range(4):
                delay = ch*(slope+step*ds)
                off = round(delay)
                z = np.arange(off-18, off+19)-delay
                angle = 2*np.pi*(freq+step*df)*z/16000+.012*z*z
                env = np.exp(-.5*(z/width)**2)
                wave = amps[k]*gain[ch]*env*np.cos(angle+phases[k])
                pulses[drifting, k, ch] = off, wave
    return pulses


def _verify(raw, noise, clocks, key, i):
    """Rebuild the clocks, spikes and all retained clicks independently of the masks."""
    signal = _rng(key+1, i)
    start = min(signal.integers(620, 681),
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

    pulses = _reference_pulses(signal, key, i)
    assert np.isfinite(raw).all()
    for mode, rows in zip(MODES, raw):
        bg = replay if mode in ('burst', 'both', 'mixed') else noise
        drifting = mode in ('drift', 'mixed')
        weak = mode in ('weak', 'both', 'drift', 'mixed')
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
                factor = .60 if weak and k in (0, 4) else 1.
                for ch in range(4):
                    offset, wave = pulses[drifting, k, ch]
                    left = times[form, k]+offset-18
                    assert 512 <= left and left+37 <= 4096
                    expected[ch, left:left+37] += factor*wave
            reference = expected.astype(np.float32)
            if not np.array_equal(rows[row], reference):
                eps = np.finfo(np.float32).eps
                np.testing.assert_allclose(rows[row], reference, rtol=eps, atol=eps,
                                           err_msg=f'{mode} row {row}')


def make(split, i):
    """Return canonical 6 x 30 windows, four shared five-pulse clocks and a permutation."""
    if split not in N or not isinstance(i, (int, np.integer)) or not 0 <= i < N[split]:
        raise ValueError('Unknown split or out-of-range background index')
    key = KEY[split]
    tag = 'conditions-'+split
    scenes.SEED[tag] = key
    base, pulse, clocks, _ = scenes.background(tag, i)
    noise = base[scenes.LAG.index(-1)]
    times = clocks[scenes.MS.index(202)]
    offsets, waves = pulse
    offsets = np.broadcast_to(offsets, (5, 4))
    weak = waves.copy()
    weak[[0, 4]] *= .60
    burst = _burst(noise, key, i)
    drift = _drift(key, i)
    paired = ((noise, (offsets, waves)), (noise, (offsets, weak)),
              (burst, (offsets, waves)), (burst, (offsets, weak)),
              (noise, drift), (burst, drift))
    raw = np.empty((len(MODES), 30, 4, 4096), dtype=np.float32)
    for m, (bg, signal) in enumerate(paired):
        raw[m] = _windows(bg, signal, times)
    _verify(raw, noise, times, key, i)
    order = _rng(key+8, i).permutation(180)
    assert np.array_equal(np.sort(order), np.arange(180))
    return raw, times[:4].copy(), order
