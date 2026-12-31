"""The ear for the Perth Canyon: clicks between 1 and 2.75 kHz, and long rows of them. The finder of rows is that of T-1778 by @yesetsissenov (../oregon-pair/pair.py)"""

import pathlib
import sys

import numpy as np
from scipy import signal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "oregon-pair"))
import pair

FS = 6000
SHORT, LONG = 0.4, 1.5  # seconds from click to click in a row that counts
EVEN = 0.005  # a machine beats more evenly: its intervals change by less than half a percent from one to the next


def loud(x, low=1000, high=2750, ms=3):
    """Height of the sound in this band, in windows of 3 ms, in counts"""
    e = np.abs(signal.hilbert(signal.sosfiltfilt(signal.butter(4, (low, high), "band", fs=FS, output="sos"), x)))
    n = ms * FS // 1000
    return np.sqrt(np.convolve(e * e, np.ones(n) / n, "same"))


def clicks(x):
    """Times, heights over the noise around them (the median of each 2 s) in dB, and the noise of the recording in dB of counts. The highest peaks are kept, three for each second in the mean"""
    e = loud(x)
    n = len(x) // (FS * 2)
    middle = np.median(e[: n * FS * 2].reshape(n, -1), axis=1)
    if not (middle > 0).all():
        return np.zeros(0), np.zeros(0), 0.0
    r = e / np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * FS * 2, middle)
    k, q = signal.find_peaks(r, height=1.5, distance=int(0.03 * FS))
    h = q["peak_heights"]
    if len(k) > 3 * len(x) / FS:
        keep = np.sort(np.argsort(h)[::-1][: int(3 * len(x) / FS)])
        k, h = k[keep], h[keep]
    return k / FS, 20 * np.log10(h), 20 * np.log10(np.median(e))


def trains(x, price=8.0, most=8):
    """Click times, heights, noise, and the rows as (score, numbers of the clicks), the best first"""
    t, h, noise = clicks(x)
    return t, h, noise, [(float(s), k) for s, k in pair.chains(t, h, price=price, most=most)] if len(t) else []


def best(t, h, rows):
    """The best row that no machine makes: score, clicks, seconds from click to click, change from one interval to the next, first and last second, height of the clicks over the noise in dB"""
    for s, k in sorted(rows, key=lambda r: -r[0]):
        step, change = float(np.median(np.diff(t[k]))), pair.steady(t[k])
        if SHORT <= step <= LONG and change >= EVEN:
            return dict(score=round(s, 1), clicks=len(k), interval=round(step, 3), change=round(change, 4), start=round(float(t[k][0]), 1), end=round(float(t[k][-1]), 1), over=round(float(np.median(h[k])), 1))
    return dict(score=0, clicks=0, interval=0, change=0, start=0, end=0, over=0)
