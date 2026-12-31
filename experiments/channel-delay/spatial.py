"""Spatial and local search variants of B. Input is a shuffled batch of four-channel windows."""
import numpy as np
from scipy.ndimage import maximum_filter1d

import d3

W = np.pi*17/40
C = np.arange(4)
U = np.arange(-7, 8)
T = np.arange(-116, 117)
Q = np.exp(-U**2/24.5-1j*(W*U+.012*U**2))
A = np.exp(-1j*W*(np.array([.70, .85, 1., 1.15, 1.30])[:, None]-1)*(C-1.5))


def phasors(raw, times):
    """Output axes are window, time, channel."""
    z = times[:, :, None, None]+C[:, None]+U
    v = raw[np.arange(len(raw))[:, None, None, None], C[:, None], z]
    return np.einsum('wtcu,u->wtc', v, Q)


def estimate(raw, rival):
    t = rival[:, [0, 1, 2, 4]]
    assert ((t > 0).sum(1) >= 3).all()
    offset = np.where(t > 0, t-[0, 656, 1488, 3200], np.nan)
    center = 2240+np.rint(np.nanmedian(offset, axis=1)).astype(int)
    z = phasors(raw, np.maximum(t, 7))*(t > 0)[:, :, None]
    cross = (z[:, :, 1:]*z[:, :, :-1].conj()).sum((1, 2))
    delay = np.clip(1.-np.angle(cross)/W, .65, 1.35)
    return center, np.where(cross != 0, delay, np.nan)


def scan(raw, center, delay):
    """The two banks differ only by a rank-one projection and its normalization."""
    v = phasors(raw, center[:, None]+T)
    scale = np.linalg.norm(d3.P)*np.sqrt((raw[:, :, :512].astype(float)**2).mean((1, 2)))
    b = np.exp(-1j*W*(delay[:, None]-1)*(C-1.5))[:, None]
    bank = np.broadcast_to(A, (len(raw), *A.shape))
    residual = bank-b*(bank*b.conj()).sum(2, keepdims=True)/4
    for p in (bank, residual):
        norm = np.linalg.norm(p, axis=2)
        assert (norm.max(1) >= .25).all() and (scale > 0).all()
        coef = np.einsum('wbc,wtc->wbt', p.conj(), v).real
        coef /= np.maximum(norm, .25)[:, :, None]*scale[:, None, None]
        coef[norm < .25] = -np.inf
        response = coef.max(1)
        left = maximum_filter1d(response, 20, axis=1, origin=9)[:, 19:-21]
        right = maximum_filter1d(response, 20, axis=1, origin=-10)[:, 21:-19]
        mid = response[:, 20:-20]
        keep = (mid > 2.5) & (mid > left) & (mid > right)
        yield np.round(np.where(keep, mid, 0.), 10)


def decide(available, veto, assigned):
    best, second, form, t = d3.best_two(d3.options(available), 4.25)
    valid = np.isfinite(best) & ~veto
    gap = np.zeros(len(best))
    gap[valid] = np.round(best[valid]-second[valid], 10)
    keep = valid & (gap >= .75) & (form < 4)
    t[~keep] = -1
    slot = np.where(keep & (t < 0).any(1), (t < 0).argmax(1)+1, 0)
    label = np.where(keep, np.where(slot == 0, form, -2), -1)
    assert not ((t[:, :, None] == assigned[:, None]) & (t[:, :, None] > 0)).any()
    assert ((t > 0).sum(1) == np.where(label >= 0, 5, np.where(label == -2, 4, 0))).all()
    assert (np.diff(np.sort(np.where(t > 0, t, d3.LENGTH), 1), axis=1)[keep] > 0).all()
    return label, t, slot, gap


def read(raw):
    peak = d3.strengths(raw)
    sets, points = d3.competitors(peak)
    rival = sets[:, 1].copy()
    present = np.isfinite(points[:, 1])
    veto = np.isfinite(points[:, 2])
    veto[veto] = np.round(points[veto, 1]-points[veto, 2], 10) < .75
    peak[np.arange(len(peak))[:, None], rival] = 0.
    baseline = decide(peak, veto, rival)
    delay = np.full(len(peak), np.nan)
    ix = np.flatnonzero(present & ~veto)
    if len(ix):
        center, delay[ix] = estimate(raw[ix], rival[ix])
        center = center[np.isfinite(delay[ix])]
        ix = np.flatnonzero(np.isfinite(delay))
    if not len(ix):
        return [baseline]*3, delay
    assert ((rival[ix, 3] == 0) | (abs(rival[ix, 3]-center) <= 96)).all()
    rival[ix, 3] = 0  # Old fourth peak has no assignment after replacement.
    where = (ix[:, None], center[:, None]+T[20:-20])
    peak[where] = 0.
    blocked = maximum_filter1d(peak, 41, axis=1)[where] > 0
    out = [baseline]
    for fresh in scan(raw[ix], center, delay[ix]):
        peak[where] = np.where(blocked, 0., fresh)
        out.append(decide(peak, veto, rival))
    return out, delay
