"""Optional second fit for 16 kHz ADEON arrays. No changes to lander or its callers."""
from pathlib import Path
import sys
from types import FunctionType
from typing import NamedTuple

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "across-the-gap"))
import links
sys.path.pop(0)
from links import FS, CONE, lander


class Picks(NamedTuple):
    t: np.ndarray
    u: np.ndarray
    rows: np.ndarray

    def subset(self, keep):
        return Picks(self.t[keep], self.u[keep], self.rows[keep])


def accepted(raw, cal):
    rows, u = lander.directions(lander.usable(raw).astype("f4"), cal, 11.8)
    t = np.rint(rows[:, 0].astype(float) * FS).astype(int)
    return Picks(t, u, rows).subset(rows[:, 8] < 4.6)


def supported(t, u, first):
    """The two preceding beats must already be ordinary marks."""
    a, b = first.t.searchsorted([t-38400, t-2399])
    near = first.t[a:b][first.u[a:b] @ u >= CONE]
    if len(near) < 2:
        return False
    j = near.searchsorted(near[-1]-2400, side="right")
    if j == 0:
        return False
    recent, earlier = t-near[-1], near[-1]-near[j-1]
    return (5600 <= earlier <= 19200 and 5600 <= recent <= 19200
            and 5*abs(recent-earlier) <= earlier)


def analyse(wave, cal):
    """Return original picks, all extra fits, support mask, power and noise."""
    if wave.ndim != 2 or wave.shape[0] != 4 or wave.dtype != np.float32:
        raise ValueError("expected four float32 channels at 16 kHz")
    y = np.stack([links.band(x, lander.SOS) for x in wave])
    power = links.energy(y, 8)

    def fit(samples, picker):
        # Isolate the three kernels used by links.detect without swapping
        # globals in the shared module. Both passes use the original power.
        original = lander.detect
        kernels = dict(original.__globals__, _band=lambda x, sos: x,
                       _energy=lambda x, w: power, _pick=picker)
        run = FunctionType(original.__code__, kernels, original.__name__, original.__defaults__)
        return run(samples)

    raw, noise = fit(y, links.pick)
    first = accepted(raw, cal)
    peaks = np.rint(raw[:, 0] * FS).astype(int)
    retry = peaks[~np.isin(peaks, first.t)]
    # Prepending 24 samples shifts the segment read at the SAME peak
    # from [-24,72) to [-48,48). Candidates already passed edge checks.
    second, _ = fit(np.pad(y, ((0, 0), (24, 0))), lambda *unused: retry)
    extra = accepted(second, cal)
    guard = np.array([supported(t, u, first) for t, u in zip(extra.t, extra.u)], dtype=bool)
    return first, extra, guard, power, noise


def separated(first, guarded):
    """Keep a new mark only if neither the old set nor its peers conflict."""
    t = np.concatenate((first.t, guarded.t))
    u = np.vstack((first.u, guarded.u))
    order = t.argsort()
    t, u = t[order], u[order]
    ok = []
    for p, v in zip(guarded.t, guarded.u):
        a, b = t.searchsorted([p-2400, p+2401])
        d = abs(t[a:b]-p)
        close = (d <= 320) | (u[a:b] @ v >= CONE)
        ok.append(not np.any((d > 0) & close))
    return np.array(ok, dtype=bool)


def detect(wave, cal, *, strict=False):
    """Two disjoint sets of marks in local samples. Only the second is new."""
    first, extra, guard, _, _ = analyse(wave, cal)
    added = extra.subset(guard)
    if strict:
        added = added.subset(separated(first, added))
    return first, added
