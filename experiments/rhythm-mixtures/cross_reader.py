"""Separate D2 implementation. Input is a batch of four-channel windows and G,H,L.

Uses the measurement conventions from P2 transfer/independent.py, with a
joint free-span endpoint search and a length-dependent component graph.
No scene generator, primary reader, labels, or timing metadata are imported.
"""
from functools import lru_cache

import numpy as np
from scipy.ndimage import correlate1d, maximum_filter1d
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components


N = 4080
SPAN_MIN, SPAN_MAX = 3072, 3328
LAST = 4050
STARTS = np.arange(620, 851)
END_MIN = int(STARTS[0]) + SPAN_MIN
SHIFTS = np.arange(-20, 21)
ORIGINAL = 16*np.cumsum([[35, 45, 55], [65, 55, 45],
                         [42, 48, 52], [58, 52, 48]], axis=1)
OMEGA = np.pi*17/40
U = np.arange(-7, 8)
TEMPLATE = np.exp(-U**2/24.5)*np.cos(OMEGA*U + .012*U**2)
ROT = np.exp(1j*OMEGA*np.outer([0, -.15, .15, -.30, .30], np.arange(4)-1.5))
MIXER = np.hstack((ROT.real/2, ROT.imag/(4*np.sin(OMEGA))))


@lru_cache(maxsize=SPAN_MAX-SPAN_MIN+1)
def _graph(span):
    """Cache only the compact graph action, never a dense projector."""
    assert SPAN_MIN <= span <= SPAN_MAX
    offsets = np.rint(ORIGINAL*span/3200).astype(np.int64)
    centers = np.r_[0, offsets.ravel(), span]
    assert np.diff(np.sort(centers)).min() > 40
    src, dst = [np.add.outer(side.ravel(), np.arange(584, 907)).ravel()
                for side in (offsets[::2], offsets[1::2])]
    graph = csr_matrix((np.ones(src.size), (src, dst)), shape=(N, N))
    count, group = connected_components(graph, directed=False)
    assert np.array_equal(group[src], group[dst])
    sizes = np.bincount(group, minlength=count)
    order = np.argsort(group, kind='stable')
    boundaries = sizes.cumsum()-sizes
    normalizer = np.sqrt(correlate1d(1/sizes[group], TEMPLATE**2))
    return offsets, group, sizes, order, boundaries, normalizer


def _project(x, spans):
    offsets = np.empty((len(x), 4, 3), dtype=np.int64)
    result = np.empty_like(x)
    norms = np.empty_like(x)
    for i, length in enumerate(spans):
        d, group, bins, order, boundaries, scale = _graph(int(length))
        means = np.add.reduceat(x[i, order], boundaries)/bins
        result[i] = means[group]
        norms[i] = scale
        offsets[i] = d
    return correlate1d(result, TEMPLATE, axis=1)/norms, offsets


def _choose(first, last, rms):
    """Exact max over beam, first center and span, in that priority order.

    last[..., 0] is the response at 620 + 3072. For start 620+i, permissible
    endings are indices i through i+256, truncated at the last available one.
    A centered max at i+128 scans precisely that interval.
    """
    half = (SPAN_MAX-SPAN_MIN)//2
    envelope = maximum_filter1d(last, 2*half+1, axis=2, mode='constant',
                                cval=-np.inf)[:, :, half:half+len(STARTS)]
    assert envelope.shape == first.shape
    merit = (first+envelope)/rms[:, :, None]
    a = merit.reshape(len(first), -1)
    assert np.isfinite(a).all()
    win = a.argmax(axis=1)
    row = np.arange(len(a))
    beam, start_index = np.divmod(win, len(STARTS))
    tie = (a == a[row, win, None]).sum(axis=1) > 1
    # Check every allowed length for the winning start. Taking the maximum
    # after addition also preserves ties due to floating-point rounding.
    ix = start_index[:, None]+np.arange(2*half+1)
    values = last[row[:, None], beam[:, None], ix.clip(max=last.shape[2]-1)]
    full = ((first[row, beam, start_index, None]+values) /
            rms[row, beam, None])
    full[ix >= last.shape[2]] = -np.inf
    lag = full.argmax(axis=1)
    assert np.array_equal(full[row, lag], a[row, win])
    tie |= (full == full[row, lag, None]).sum(axis=1) > 1
    return beam, SPAN_MIN+lag, tie


def _beam(raw):
    """Form the eight terms of the alignment transformation once."""
    n = len(raw)
    data = np.asarray(raw, dtype=np.float64)
    basis = np.empty((n, 8, N))
    for k in range(4):
        x = data[:, k]
        basis[:, k] = x[:, k:k+N]
        basis[:, k+4] = x[:, k+1:k+1+N]
        if k:
            basis[:, k+4] -= x[:, k-1:k-1+N]
        else:
            basis[:, k+4, 1:] -= x[:, :N-1]
    prefix = MIXER @ basis[:, :, :512]
    rms = np.linalg.norm(prefix, axis=2)/np.sqrt(512.)
    assert np.all(rms > 0) and np.isfinite(rms).all()

    def endpoints(lo, hi):
        y = MIXER @ basis[:, :, lo-7:hi+8]
        return correlate1d(y, TEMPLATE, axis=2)[:, :, 7:-7]

    beam, span, tie = _choose(endpoints(620, 850), endpoints(END_MIN, LAST), rms)
    waveform = np.einsum('ij,ijk->ik', MIXER[beam], basis)
    return waveform, rms[np.arange(n), beam], beam, span, tie


def _count(response, first, span, offsets, norm, limit, chosen):
    """Integral peak counts in disjoint windows equal injective map counts."""
    valid = response[:, 7:-7]
    local = maximum_filter1d(valid, 33, axis=1, mode='nearest')
    peaks = (valid == local) & (valid/norm[:, None] > limit[:, None])
    integral = peaks.cumsum(axis=1, dtype=np.int64)
    mid = np.column_stack((first, first[:, None]+offsets.reshape(len(first), 12),
                           first+span))-7
    assert mid.min() >= 21 and mid.max()+20 < valid.shape[1]
    rows = np.arange(len(first))[:, None]
    sizes = integral[rows, mid+20]-integral[rows, mid-21]
    per_form = sizes[:, 1:-1].reshape(-1, 4, 3).prod(axis=2)
    count = sizes[:, 0]*sizes[:, -1]*per_form.sum(axis=1)
    agrees = peaks[rows, chosen-7].all(axis=1)
    return count, agrees


def read(raw, cuts):
    """Estimate duration and return both the variable-span A and the D2 result."""
    assert raw.ndim == 3 and raw.shape[1:] == (4, 4096) and len(raw)
    gate_limit, high, low = cuts
    assert 0 < low < high
    n = len(raw)
    row = np.arange(n)
    signal, rms, beam, span, tie = _beam(raw)
    response = correlate1d(signal, TEMPLATE, axis=1)
    ends = STARTS + span[:, None]
    edge = response[:, STARTS]+response[row[:, None], np.minimum(ends, LAST)]
    edge[ends > LAST] = -np.inf
    ix = np.sort(np.argsort(-edge, axis=1, kind='stable')[:, :3], axis=1)
    starts = STARTS[ix]
    assert (starts+span[:, None] <= LAST).all()
    folded, offsets = _project(signal, span)
    centers = starts[:, :, None, None, None]+offsets[:, None, :, :, None]+SHIFTS
    batch = row[:, None, None, None, None]
    maxima = folded[batch, centers[:, :, ::2]].max(axis=-1)
    score = maxima.sum(axis=-1).max(axis=(1, 2))/rms
    assert np.isfinite(score).all()
    gate = score > gate_limit

    scan = response[batch, centers]
    by_form = scan.max(axis=-1)
    best = by_form.max(axis=2)
    objective = best.sum(axis=-1)+edge[row[:, None], ix]
    winner = objective.argmax(axis=1)
    first = starts[row, winner]
    votes = by_form[row, winner]
    forms = votes.argmax(axis=1)
    unanimous = np.ptp(forms, axis=1) == 0
    amplitudes = best[row, winner]
    norm = rms*np.linalg.norm(TEMPLATE)
    weakest = amplitudes.min(axis=1)
    floor = np.clip((amplitudes.sum(axis=1)-weakest)/(4*norm), low, high)
    accepted = gate & unanimous & (weakest/norm > floor)
    label = np.full((n, 2), -1, dtype=np.int64)
    label[accepted, 0] = forms[accepted, 0]
    times = np.full((n, 5), -1, dtype=np.int64)
    num = np.zeros(n, dtype=np.int64)
    use = np.flatnonzero(accepted)
    if len(use):
        origin = winner[use]
        form = forms[use, 0]
        traces = scan[use, origin, form]
        chosen = first[use, None]+offsets[use, form]+traces.argmax(axis=2)-20
        times[use] = np.column_stack((first[use], chosen, first[use]+span[use]))
        counts, agrees = _count(response[use], first[use], span[use], offsets[use],
                                 norm[use], floor[use], chosen)
        num[use] = counts
        ts = (objective[use] == objective[use, origin, None]).sum(axis=1) != 1
        tf = ((votes[use] == amplitudes[use, None, :]).sum(axis=1) != 1).any(axis=1)
        tp = ((traces == amplitudes[use, :, None]).sum(axis=2) != 1).any(axis=1)
        keep = (counts == 1) & agrees & ~(tie[use] | ts | tf | tp)
        label[use[keep], 1] = form[keep]
    return dict(span=span, beam=beam, tie=tie, gate=gate, label=label,
                time=times, num=num)
