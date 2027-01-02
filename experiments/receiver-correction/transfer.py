"""Estimate the shift once, on the first surviving pair alone."""
from typing import NamedTuple
import numpy as np


class Series(NamedTuple):
    scene: str
    key: str
    positions: tuple
    order: tuple
    d: np.ndarray  # click x width x frequency


def colour(x, center, ms):
    cuts = []
    for h in (ms * 7 // 4, ms):
        z = x[center - h:center + h]
        transform = np.fft.rfft((z - z.mean()) * np.hanning(2 * h), 4 * ms)
        db = 10 * np.log10(np.maximum(np.abs(transform[4:40]) ** 2, 1e-20))
        cuts.append(db - db.mean())
    return np.array(cuts)


def encode(ms, candidates, strict=False):
    usable = []
    unused = 0
    for scene, key, good in candidates:
        kept = [(i, o, views) for i, o, views in good
                if not strict or abs(views[0][1] - views[1][1]) <= ms // 2]
        if len(kept) < 2:
            unused += len(kept)
            continue
        d = np.array([colour(*b, ms) - colour(*a, ms) for _, _, (a, b) in kept])
        usable.append(Series(scene, key, tuple(i for i, _, _ in kept), kept[0][1], d))
    return sorted(usable, key=lambda x: x.order), unused


def score(s, anchor):
    def loss(z):
        return np.sqrt(np.mean(z ** 2, axis=-1)).mean(axis=0)
    raw = loss(s.d[1:])
    corrected = loss(s.d[1:] - anchor)
    return np.stack((raw, corrected, raw - corrected), axis=1)
