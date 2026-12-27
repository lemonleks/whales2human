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


def windows(t, bands, earlier=0, catches=True):
    """The class of each window, 0 to 2, or -1. earlier: begin so many seconds before the first click. catches=False: leave out windows in which more than a tenth of all gaps is under 0.3 s"""
    edges, middle, slow = bands
    t = np.r_[t[0] - earlier, t] if earlier else t
    gap, at = np.diff(t), t[1:] - t[0]
    c = np.full(int(at[-1] // WINDOW) + 1, -1)
    for w in range(len(c)):
        g = gap[(at >= w * WINDOW) & (at < (w + 1) * WINDOW)]
        h = np.histogram(g, edges)[0]
        if h.sum() >= LEAST and (catches or np.mean(g < 0.3) <= 0.1):
            c[w] = 0 if h.argmax() < middle else 1 if h.argmax() < slow else 2
    return c


def rows(*a, **k):
    """Windows in rows of five or more, and how many such rows, for each class"""
    return decided(windows(*a, **k))[:2]
