"""Single-window scalar verification of H400, L and M on synthetic input."""

from statistics import median

import independent
import peak_audit
import reader_check as audit


def _local_response(edge, neighbor):
    """Select a signed response8 in the closed one-step neighborhood."""
    # index() keeps the first maximum in frequency-major, slope-minor order.
    frequency, slope = divmod(neighbor.index(max(neighbor)), 3)
    return max(value for i, value in enumerate(edge)
               if abs(i // 3 - frequency) + abs(i % 3 - slope) <= 1)


def _adjusted(chosen, strengths, bins):
    """Use the adjacent unthresholded interior peak separately at each end."""
    values = strengths.copy()
    for edge, neighbor in ((0, 1), (4, 3)):
        t, u = chosen[edge], chosen[neighbor]
        if t == -1 or u == -1:
            continue
        response8 = _local_response(bins[t], bins[u])
        # Match J2's single ties-to-even rounding of the average.
        total = round(strengths[edge] * 10**10) + 100 * response8
        values[edge] = round(total / 200) / 10**8
    return values


def read(raw):
    """Return peaks and (label, times, quality) triples in H400, L, M order."""
    peaks = peak_audit.peaks(raw)
    groups = independent._competitors(peaks)
    if len(groups) > 1 and round(groups[0][0] - groups[1][0], 10) < .75:
        return peaks, [audit._REFUSAL] * 3
    removed = groups[0][2] if groups else ()
    available = {t: v for t, v in peaks.items() if t not in removed}
    bins = audit._bins(raw, available)

    h400, lower, local = {}, {}, {}
    for form, times, score in independent._targets(available, 4.):
        quality = min(available.get(times[0], 0.), available.get(times[-1], 0.))
        audit._record(h400, form, times, score, quality)

    for form, span, chosen in audit._assignments(available):
        strengths = [available.get(t, 0.) for t in chosen]
        relative = .4 * median(strengths)
        interior = max(4., relative)
        if sum(v < interior for v in strengths[1:4]) > 1:
            continue
        edge = max(3.5, relative)
        cuts = (edge, interior, interior, interior, edge)
        adjusted = _adjusted(chosen, strengths, bins)
        for scores, values in ((lower, strengths), (local, adjusted)):
            times = tuple(t if v >= cut else -1 for t, v, cut in zip(chosen, values, cuts))
            missing = times.count(-1)
            if missing > 1:
                continue
            total = sum(min(v, 10.) for t, v in zip(times, values) if t != -1)
            score = round(total - 3 * missing - abs(span - 3200) / 100, 10)
            audit._record(scores, form, times, score, min(values[0], values[-1]))

    return peaks, [audit._winner(scores) for scores in (h400, lower, local)]


def check_boundaries():
    """Optional integer fixtures for the local rule. No windows are read."""
    # Tie at bins 2 and 3. From 2, neither 3 (wrap) nor 4 (diagonal) is legal.
    tied = (0, 0, 1, 1, 0, 0, 0, 0, 0)
    edge = (-9, -6, -7, 12, 13, -5, 10, 11, 14)
    assert _local_response(edge, tied) == -5
    center = (0, 0, 0, 0, 1, 0, 0, 0, 0)
    assert _local_response(edge, center) == 13

    # Missing left neighbor leaves that edge raw. A weak right neighbor
    # still guides the right edge, including an exact half-unit tie.
    bins = {4: center, 5: (300000001,) * 9}
    raw = [5., 0., 6., 3., 4.]
    assert _adjusted((1, -1, 3, 4, 5), raw, bins) == [5., 0., 6., 3., 3.5]
