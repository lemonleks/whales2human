"""The ear for NOAA's reference stations: clicks between 1,000 and 1,900 Hz in sound of 5,000 samples a second, and long rows of them that neither a clock nor a minke whale makes

The finder of clicks and rows is that of ../perth-canyon/ear.py (T-5097), whose rows come from T-1778 by @yesetsissenov. New are `clock`, `thump` and `height`.
"""

import pathlib
import sys

import numpy as np

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / "perth-canyon"))  # at the end: read.py and season.py have the same names there
# isort: split
import ear

FS, BAND = 5000, (1000, 1900)
ear.FS, ear.loud.__defaults__ = FS, (*BAND, 3)
SCORE, CLICKS = 15, 10  # what a row needs to be a mark
NEAR, APART, KEEP = 0.004, 0.06, 0.8  # seconds round a beat, seconds between two ways of one pulse, and the share of the clicks that a clock must explain
SWELL, THUMP, NONE = 6, -4, -40.0  # dB: the low sound must swell so much with the clicks, and may be so much weaker than they are, to be a thump. What stands for no swell


def clock(t):
    """The largest share of the clicks that stand within 4 ms of the beat of one clock, or of a second beat up to 60 ms beside it: a machine whose pulse comes by two ways, now the one and now the other louder"""
    t = np.asarray(t) - t[0]
    most = 0.0
    for step in (float(np.median(np.diff(t))), float(np.median(t[2:] - t[:-2])) / 2):  # two steps together forget which way came first
        for part in (1, 2, 3):  # the row may skip pulses of a faster clock
            middle = step / part
            if middle < 0.15:
                break
            for beat in np.arange(0.97 * middle, 1.03 * middle, NEAR * middle / max(t[-1], 1) / 2):  # from one try to the next the last click moves by 2 ms
                f = np.sort(t % beat)
                f = np.r_[f, f[f < APART + 2 * NEAR] + beat]
                n = np.searchsorted(f, f + 2 * NEAR, "right") - np.arange(len(f))  # clicks in the 8 ms after each
                i = int(np.argmax(n))
                rest = np.r_[f[:i], f[i + n[i] :]]
                rest = rest[np.abs(rest - f[i]) <= APART]
                second = int((np.searchsorted(rest, rest + 2 * NEAR, "right") - np.arange(len(rest))).max()) if len(rest) else 0
                most = max(most, min((n[i] + second) / len(t), 1.0))
                if most >= KEEP:
                    return most
    return most


def thump(x, t):
    """The sound between 80 and 300 Hz that comes with the clicks against the clicks themselves, in dB, if it swells with them. The pulses of a minke whale have most of their sound there (Risch and others 2013). A sperm whale nearby has some, too, but 10 to 25 dB less than its clicks"""
    n, side = int(0.03 * FS), int(0.2 * FS)
    at, folds = np.round(np.asarray(t) * FS).astype(int), []
    for band in ((80, 300), BAND):
        y = ear.signal.sosfiltfilt(ear.signal.butter(4, band, "band", fs=FS, output="sos"), x)
        e = np.convolve(y * y, np.ones(n) / n, "same")
        folds.append(np.mean([e[i - side : i + side : 25] for i in at if side <= i < len(e) - side], axis=0))  # 0.2 s before and after, the mean of all clicks
    low, high = folds
    return round(10 * float(np.log10(np.ptp(low) / np.ptp(high))), 1) if 10 * np.log10(low.max() / low.min()) >= SWELL else NONE


def height(x, t):
    """The middle height of the clicks as they arrive, in dB of counts, whatever the noise around them"""
    return round(20 * float(np.log10(np.median(ear.loud(x)[np.round(np.asarray(t) * FS).astype(int)]))), 1)


def mark(b):
    return b["score"] >= SCORE and b["clicks"] >= CLICKS


def hear(x):
    """The best row of clicks in a piece of sound, the noise in dB of counts, the number of clicks, whether a clock beats in any long row, and for a marked piece the thump under its row and the height of its clicks. And the times of the row"""
    t, h, noise, rows = ear.trains(x)
    beats = False
    for s, k in rows:
        if s >= SCORE and len(k) >= CLICKS and ear.SHORT <= np.median(np.diff(t[k])) <= ear.LONG:
            beats |= ear.pair.steady(t[k]) < ear.EVEN or clock(t[k]) >= KEEP
    b, row = ear.best(t, h, rows) | dict(noise=round(float(noise), 2), found=len(t), clock=int(beats), thump=NONE, level=0.0), np.zeros(0)
    if mark(b):
        row = t[next(k for s, k in sorted(rows, key=lambda r: -r[0]) if ear.best(t, h, [(s, k)])["score"])]
        b |= dict(thump=thump(x, row), level=height(x, row))
    return b, row
