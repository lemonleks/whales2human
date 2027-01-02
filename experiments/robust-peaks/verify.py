"""Read-only checks for one synthetic mode and for paired group contrasts.

Families always appear in W2, P5 order. A group is the resampling unit.
Reuse one index matrix across readers, directions and cells.
"""
import numpy as np

if __package__:
    from .recount import HEADER, classify
else:
    from recount import HEADER, classify


FIELDS = tuple(k for k in HEADER[3:] if k not in ('lost', 'gained'))
OUTCOMES = {'CC': 'pairs', 'CR': 'forward', 'RC': 'reverse', 'RR': 'refused'}


def _failed(c, n):
    """Apply inclusive rate thresholds by cross multiplication."""
    issued = c['issued_f'] + c['issued_r']
    unilateral = c['CR'] + c['WR'] + c['RC'] + c['RW']
    failures = {
        'pairs': 100*c['pairs'] < 90*n,
        'accuracy': issued == 0 or 100*c['right'] < 99*issued,
        'span': issued == 0 or 100*c['span_ok'] < 95*issued,
        'unilateral': 100*unilateral > 5*n,
        'direction': 100*abs(c['issued_f'] - c['issued_r']) > 2*n,
        'swap': 100*(c['swap_f'] + c['swap_r']) > 2*(2*n),
    }
    for key in ('wrong', 'background', 'edges'):
        failures[key] = 100*c[key] > n
    for key in ('miss1', 'miss2', 'miss3', 'miss4', 'miss5'):
        failures[key] = 100*c[key] > 2*(2*n)
    return sorted(key for key, failed in failures.items() if failed)


def _check_shapes(y, t, truth, readers):
    n = len(truth)
    if n == 0 or truth.shape != (n, 4, 5):
        raise ValueError('Expected truth for four forms in each group')
    if y.shape != readers + (n, 30) or t.shape != y.shape + (5,):
        raise ValueError('Expected 30 labels and 30 five-stamp rows per group and reader')
    return n


def cell(y, t, truth):
    """Return counts, per-group pair indicators and failed gates for each family."""
    n = _check_shapes(y, t, truth, ())
    results = []
    for first in (0, 2):
        counts = dict.fromkeys(FIELDS, 0)
        pairs = np.empty(n, dtype=np.int8)
        for g in range(n):
            labels = y[g].tolist()
            counts['background'] += int(labels[0] >= 0)
            counts['edges'] += int(labels[1] >= 0)
            forward = classify(first, 'f', labels, t[g], truth[g], counts)
            reverse = classify(first+1, 'r', labels, t[g], truth[g], counts)
            state = forward + reverse
            counts[state] += 1
            counts[OUTCOMES.get(state, 'wrong')] += 1
            pairs[g] = int(state == 'CC')
        results.append((counts, pairs, _failed(counts, n)))
    return results


def _signs(stamps):
    """Compare all six pairs of successive intervals, retaining ties."""
    centers = stamps.tolist()
    gaps = [centers[i+1] - centers[i] for i in range(4)]
    return tuple((left > right) - (left < right)
                 for i, left in enumerate(gaps) for right in gaps[i+1:])


def oracle(y, t, truth):
    """Return per-group feasibility with a shared or separate B/R/S choice."""
    n = _check_shapes(y, t, truth, (3,))
    results = []
    for first in (0, 2):
        common = np.empty(n, dtype=np.int8)
        separate = np.empty(n, dtype=np.int8)
        for g in range(n):
            choices = []
            for form in (first, first+1):
                slot = 2 + form
                expected = _signs(truth[g, form])
                choices.append({r for r in range(3)
                                if y[r, g, slot] == form
                                and _signs(t[r, g, slot]) == expected})
            forward, reverse = choices
            common[g] = bool(forward & reverse)
            separate[g] = bool(forward and reverse)
        results.append((common, separate))
    return results


def samples(n):
    """Draw 10,000 parity-stratified replicates, sampling all even groups first."""
    if n <= 0 or n % 2:
        raise ValueError('Expected a positive even group count')
    rng = np.random.Generator(np.random.PCG64(17562401))
    idx = np.empty((10000, n), dtype=np.int64)
    for parity in (0, 1):
        idx[:, parity::2] = 2*rng.integers(0, n//2, size=(10000, n//2)) + parity
    return idx


def _interval(observed, totals, n):
    """Interpolate at 1/40 and 39/40 before converting to percentage points."""
    ordered = np.sort(totals)

    def limit(k):
        left, fraction = divmod(k*(len(ordered)-1), 40)
        weighted = (40-fraction)*int(ordered[left])
        if fraction:
            weighted += fraction*int(ordered[left+1])
        return 100*weighted/(40*n)

    return 100*int(observed)/n, limit(1), limit(39)


def paired(a, b, idx):
    """Compare candidate a with reference b. Return lost, gained, delta, low, high."""
    if a.ndim != 1 or a.shape != b.shape or idx.ndim != 2 or idx.shape[1] != len(a):
        raise ValueError('Expected one paired indicator and one draw column per group')
    change = a.astype(np.int8) - b.astype(np.int8)
    lost = int(np.count_nonzero(change < 0))
    gained = int(np.count_nonzero(change > 0))
    totals = change[idx].sum(axis=1, dtype=np.int64)
    return lost, gained, *_interval(gained-lost, totals, len(a))


def worst(a, b, idx):
    """Take the smallest of four candidate-minus-reference contrasts in each draw."""
    n = len(a)
    if a.shape != (n, 4) or b.shape != a.shape or idx.ndim != 2 or idx.shape[1] != n:
        raise ValueError('Expected four paired indicators and one draw column per group')
    change = a.astype(np.int8) - b.astype(np.int8)
    observed = change.sum(axis=0, dtype=np.int64).min()
    totals = change[idx].sum(axis=1, dtype=np.int64).min(axis=1)
    return _interval(observed, totals, n)
