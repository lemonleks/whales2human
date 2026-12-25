"""Who made this coda? The time between the pulses inside its clicks, which grows with the head of the whale.

A click of a sperm whale is a row of pulses of the same sign, always the same time apart. The cepstrum of a click has a peak there. Here it keeps its sign. The surface throws a
click back upside down, so an echo gives a dip where pulses give a peak. For a whale ten metres deep that echo comes after 2 to 3 ms too, so without the sign one is taken for the other."""

import numpy as np
from scipy import signal

SIZE, BEFORE = 416, 64  # samples of a click at 16 kHz, and how many of them lie before its peak
LONG, FINER = 1024, 8
BAND = 1500, 7400  # Hz
SHORTEST, LONGEST = 1.7, 7.5  # ms: calves to large males
QUIET = 8.0, 12.0  # ms, where no pulses are left: how high are peaks by chance?


def load_band(x, rate):
    return signal.sosfiltfilt(signal.butter(4, [1000, min(7800, 0.49 * rate)], "band", fs=rate, output="sos"), x, axis=1).astype("f4")


def cepstra(x, rate, times):
    """One row for each click: the mean over the hydrophones of the real cepstrum, up to 12.5 ms, a value for each sample. x: (hydrophones, samples), filtered"""
    f = np.fft.rfftfreq(LONG, 1 / rate)
    band = (f > BAND[0]) & (f < BAND[1])
    weight = np.zeros(len(f))
    weight[band] = np.hanning(band.sum())
    taper = signal.windows.tukey(SIZE, 0.2)
    out = []
    for t in times:
        a = int(round(t * rate)) - BEFORE
        if a < 0 or a + SIZE > x.shape[1]:
            continue
        s = np.log(abs(np.fft.rfft(x[:, a : a + SIZE] * taper, LONG)) ** 2 + 1e-14)
        s -= signal.savgol_filter(s, 151, 2, axis=1)
        out.append(np.fft.irfft(s * weight, LONG)[:, : int(0.0125 * rate)].mean(0))
    return np.array(out).reshape(-1, int(0.0125 * rate))


def finer(c):
    """Eight values where there was one. The cepstrum has no faster waves, so nothing is made up"""
    return signal.resample_poly(c, FINER, 1, axis=-1)


def lags(rate):
    return 1000 * np.arange(int(0.0125 * rate * FINER)) / rate / FINER


def pulses(c, rate):
    """The time between the pulses (ms), its height over chance, and the sign: near +1 for pulses, near -1 for an echo of the surface. c: a mean cepstrum"""
    q, c = lags(rate), finer(c)
    z = signal.hilbert(c)
    height = abs(z)
    far = height[(q > QUIET[0]) & (q < QUIET[1])]
    k = np.flatnonzero((q > SHORTEST) & (q < LONGEST))
    i = k[height[k].argmax()]
    step = max(1, int(0.11 * rate * FINER / 1000))  # half a wave of 4.5 kHz
    near = np.arange(max(i - step, 1), min(i + step + 1, len(q) - 1))
    p = near[c[near].argmax()]
    return q[p], height[i] / np.median(far), c[i] / height[i]


def voice(c, rate):
    """For the clicks of one coda: spacing (ms), height, sign, and how far the two halves of its clicks disagree (ms)"""
    if len(c) < 3:
        return np.nan, 0.0, 0.0, np.nan
    s, height, sign = pulses(c.mean(0), rate)
    return s, height, sign, max(abs(pulses(c[k::2].mean(0), rate)[0] - s) for k in (0, 1))


def alike(a, b, rate):
    """Correlation of two mean cepstra between the shortest and the longest spacing, with 0.03 ms of play"""
    q, a, b = lags(rate), finer(a), finer(b)
    k = np.flatnonzero((q > SHORTEST) & (q < LONGEST))
    a = a[k] - a[k].mean()
    best = -1.0
    for d in range(-4, 5):
        y = b[k + d] - b[k + d].mean()
        best = max(best, float(a @ y / np.sqrt((a @ a) * (y @ y))))
    return best
