"""Issue at t from z[:t]. Reset at every missing second. Outcomes are separate."""
import numpy as np


def issue(z):
    """Yield (tick, last deep start, return, max, uninterrupted shallow seconds).

    Supply one uninterrupted finite 1 Hz segment. A final t=len(z) can
    be emitted for an observer about to receive the next sample.
    """
    if not np.isfinite(z).all():
        raise ValueError("split at missing pressure before issuing")
    start = last = None
    last_wet = -1
    for i, depth in enumerate(z):
        if depth >= 10:
            if start is None:
                start, peak = i, depth
            peak = max(peak, depth)
            last_wet = i
            continue
        if start is not None:
            if start > 60 and peak >= 200:
                last = start, i, peak
            start = None
        t = i + 1
        if last is not None and t >= 300:
            age = t - last[1]
            if 60 <= age <= 2400 and age % 10 == 0:
                yield t, *last, i - last_wet


def excursions(z):
    """All runs, even the terminal one. b is first sample outside or len(z)."""
    edge = np.flatnonzero(np.diff(np.r_[False, z >= 10, False]))
    for a, b in zip(edge[::2], edge[1::2]):
        yield a, b, z[a:b].max(), z[a:min(b, a + 601)].max()


def targets(z, t):
    """Return H and D or two NaNs. Any qualifying crossing in the bin counts."""
    valid = t + 609 < len(z)
    runs = list(excursions(z))
    for threshold in (10, 200):
        at = np.array([a for a, _, _, peak in runs if a > 0 and peak >= threshold])
        yield np.where(valid, at.searchsorted(t + 10) > at.searchsorted(t), np.nan)


def old_keys(z, offset):
    """T-1577/1593 unpaired schedule, to isolate the effect of trimming."""
    last = None
    for a, b, maximum, _ in excursions(z):
        if a > 60 and b < len(z) and maximum >= 200:
            if last is not None and a > last + 60:
                yield from range(offset + last + 60, offset + min(a, last + 2400) + 1, 10)
            last = b


def crossings(z, offset):
    """Bridge. Predict at a, score only with 601 samples from a."""
    last = None
    total = n = 0
    for a, b, maximum, peak in excursions(z):
        if last is not None and a - last[0] >= 60:
            if a + 600 >= len(z):
                peak = np.nan
            deep = int(peak >= 200) if np.isfinite(peak) else np.nan
            yield offset + a, a - last[0], last[1], last[2], deep, peak, total / n
        if a > 60 and b < len(z) and maximum >= 200:
            last = b, b - a, maximum
            total += maximum
            n += 1
