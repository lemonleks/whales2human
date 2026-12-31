"""D2 timing controls built on the independent reader from T-5118.

Supply locks in samples, one per window, from a separate free read of that
window's original mixture. The caller handles ambiguous donor estimates.
The current waveform always determines the beam and endpoint-search ties.
"""
import numpy as np
from scipy.ndimage import correlate1d

from cross_reader import (LAST, SHIFTS, SPAN_MAX, SPAN_MIN, STARTS, TEMPLATE,
                          _beam, _count, _project)


def _samples(values, n, low, high):
    a = np.asarray(values)
    assert a.shape == (n,) and np.issubdtype(a.dtype, np.integer)
    assert ((a >= low) & (a <= high)).all()
    return a.astype(np.int64, copy=False)


def read(raw, cuts, lock_start=None, lock_span=None):
    """Return both D2 stages, the selected start and timing ambiguity."""
    assert raw.ndim == 3 and raw.shape[1:] == (4, 4096) and len(raw)
    gate_limit, high, low = cuts
    assert 0 < low < high
    n = len(raw)
    row = np.arange(n)
    signal, rms, beam, span, tie = _beam(raw)
    if lock_span is not None:
        span = _samples(lock_span, n, SPAN_MIN, SPAN_MAX)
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

    # Only the final origin is constrained. Screening above always uses
    # the three best endpoint candidates at the currently used span.
    if lock_start is None:
        scan = response[batch, centers]
        by_form = scan.max(axis=-1)
        objective = by_form.max(axis=2).sum(axis=-1)+edge[row[:, None], ix]
        winner = objective.argmax(axis=1)
        first = starts[row, winner]
        ambiguous = tie | ((objective == objective[row, winner, None]).sum(axis=1) > 1)
        votes = by_form[row, winner]
        traces_by_form = scan[row, winner]
    else:
        first = _samples(lock_start, n, STARTS[0], STARTS[-1])
        mid = first[:, None, None]+offsets
        traces_by_form = response[row[:, None, None, None], mid[..., None]+SHIFTS]
        votes = traces_by_form.max(axis=-1)
        ambiguous = tie.copy()

    forms = votes.argmax(axis=1)
    unanimous = np.ptp(forms, axis=1) == 0
    amplitudes = votes.max(axis=1)
    norm = rms*np.linalg.norm(TEMPLATE)
    weakest = amplitudes.min(axis=1)
    floor = np.clip((amplitudes.sum(axis=1)-weakest)/(4*norm), low, high)
    possible = first+span <= LAST
    accepted = possible & gate & unanimous & (weakest/norm > floor)
    label = np.full((n, 2), -1, dtype=np.int64)
    label[accepted, 0] = forms[accepted, 0]
    times = np.full((n, 5), -1, dtype=np.int64)
    num = np.zeros(n, dtype=np.int64)
    use = np.flatnonzero(accepted)
    if len(use):
        form = forms[use, 0]
        traces = traces_by_form[use, form]
        chosen = first[use, None]+offsets[use, form]+traces.argmax(axis=2)-20
        times[use] = np.column_stack((first[use], chosen, first[use]+span[use]))
        counts, agrees = _count(response[use], first[use], span[use], offsets[use],
                                norm[use], floor[use], chosen)
        num[use] = counts
        tf = ((votes[use] == amplitudes[use, None, :]).sum(axis=1) != 1).any(axis=1)
        tp = ((traces == amplitudes[use, :, None]).sum(axis=2) != 1).any(axis=1)
        keep = (counts == 1) & agrees & ~(ambiguous[use] | tf | tp)
        label[use[keep], 1] = form[keep]
    return dict(span=span, beam=beam, tie=tie, gate=gate, label=label,
                time=times, num=num, start=first, ambiguous=ambiguous)
