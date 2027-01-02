"""Paired peak rules with exact integer comparisons on complete past blocks. MIT."""
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peaks import directional, first

READERS = ("mean", "median", "fixed")
DEN = 16*128


def history(x, start, stop):
    """For each search block return 2048 times the specified power."""
    if start % 64 or stop % 64 or start < 1024:
        raise ValueError("Require aligned search and sixteen prior blocks")
    prev = x[..., start-1024:stop-64].astype(np.int64)
    energy = (prev*prev).reshape(len(x), 2, -1, 64).sum((1, 3))
    prior = sliding_window_view(energy, 16, axis=1)
    center = np.partition(prior, (7, 8), axis=2)[:, :, 7:9]
    return {"mean": prior.sum(2), "median": center.sum(2)*8,
            "fixed": np.full(prior.shape[:2], DEN*9)}


def read(x, start, stop):
    strengths = directional(x, start, stop)
    limits = history(x, start, stop)
    score = DEN*strengths.astype(np.int64).reshape(len(x), -1, 64)**2
    return {name: first((score > 25*v[..., None]).reshape(len(x), -1), start)
            for name, v in limits.items()}


if __name__ == "__main__":
    # Current block excluded. A new constant level arrives in the next history.
    x = np.ones((1, 2, 1280), dtype=int)*3
    x[..., 1024:1088] = 9
    p = history(x, 1024, 1152)
    assert p["mean"].tolist() == [[9*DEN, 9*DEN+128*(81-9)]]
    assert p["median"].tolist() == [[9*DEN, 9*DEN]]
    assert np.array_equal(p["fixed"], p["median"])
