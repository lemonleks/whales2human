"""The bands in which the method in use counts the time between clicks, and rows of five windows in them. For again.py and strips.py"""

import numpy as np
from runs import decided
from tags import LEAST, WINDOW

CENTRED = np.arange(0.35, 1.46, 0.1)  # Solsona-Berga 2022 centres its bands on 0.4, 0.5 ... 1.4 s
BANDS = {  # edges in s, the first band of midsize, the first of an adult male
    "Posdaljian 2024 and Westell 2024: centred bands, up to 0.6 and from 0.8": (CENTRED, 3, 4),
    "Solsona-Berga 2022: centred bands, below 0.6 and from 0.8": (CENTRED, 2, 4),
    "as planned: bands from 0.3 to 0.4 s and so on, up to 0.6 and from 0.8": (np.arange(3, 15) / 10, 3, 5),
}


def catches(t, by):
    """Which gaps lie within so many seconds of a catch: ten or more gaps in a row under 0.22 s, the limit of Teloni 2008 for a buzz"""
    edge = np.flatnonzero(np.diff(np.r_[False, np.diff(t) < 0.22, False].astype(int)))
    near = np.zeros(len(t) - 1, bool)
    for i, j in zip(edge[::2], edge[1::2]):
        if j - i >= 10:
            near |= (t[1:] >= t[i] - by) & (t[:-1] <= t[j] + by)
    return near


def windows(t, bands, earlier=0, away=None):
    """The class of each window, 0 to 2, or -1. earlier: begin so many seconds before the first click. away: leave out the gaps within so many seconds of a catch"""
    edges, middle, slow = bands
    t = np.r_[t[0] - earlier, t] if earlier else t
    gap, at = np.diff(t), t[1:] - t[0]
    if away is not None:
        gap = np.where(catches(t, away), 0, gap)
    c = np.full(int(at[-1] // WINDOW) + 1, -1)
    for w in range(len(c)):
        h = np.histogram(gap[(at >= w * WINDOW) & (at < (w + 1) * WINDOW)], edges)[0]
        if h.sum() >= LEAST:
            c[w] = 0 if h.argmax() < middle else 1 if h.argmax() < slow else 2
    return c


def rows(*a, **k):
    """Windows in rows of five or more, and how many such rows, for each class"""
    return decided(windows(*a, **k))[:2]
