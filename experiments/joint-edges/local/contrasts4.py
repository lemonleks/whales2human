"""Paired reader contrasts for the synthetic frequency x delay experiment.

All triples give the observed change and the 2.5th and 97.5th percentiles
in percentage points. The same group draw applies to every cell and reader.
"""

import numpy as np


READERS = (('M', 'H400'), ('M', 'L'), ('L', 'H400'))
MODES = ('steady', 'freq', 'delay', 'joint')
STRATA = tuple(suffix + '/' + family
               for suffix in ('', 'Burst') for family in ('W2', 'P5'))
CONTROLS = ('miss1', 'miss2', 'miss3', 'miss4', 'miss5', 'swap', 'edges', 'background')
PER_GROUP = {'pairs': 1, 'one': 1, 'abstain': 2, 'omissions': 10,
             **{key: 2 for key in CONTROLS[:6]}, 'edges': 1, 'background': 1}
FACTORS = ('freq-steady', 'delay-steady', 'joint-steady', 'interaction')


def _weighted(groups, w):
    """Put the observed totals in row zero, followed by the bootstrap totals."""
    return np.vstack((groups.sum(axis=0), w @ groups))


def _direct(a, b, idx):
    """Check the same draws by indexing group IDs in bounded batches."""
    diff = np.subtract(a, b, dtype=np.int8)
    totals = np.empty(1 + len(idx), dtype=np.int64)
    totals[0] = int(a.sum()) - int(b.sum())
    if not np.any(diff):
        totals[1:] = 0
        return totals
    batch = max(1, 1_048_576 // len(diff))
    for start in range(0, len(idx), batch):
        end = min(start + batch, len(idx))
        totals[start+1:end+1] = diff[idx[start:end]].sum(axis=1, dtype=np.int64)
    return totals


def _interval(weighted, direct, denominator):
    """Check every draw and independently interpolate the two sorted ranks."""
    assert np.array_equal(weighted, direct)
    limits = np.percentile(weighted[1:], (2.5, 97.5))
    triple = np.r_[weighted[0], limits] * 100 / denominator
    ordered = np.sort(direct[1:])
    check = [100 * int(direct[0]) / denominator]
    for q in (1, 39):
        i, r = divmod(q * (len(ordered)-1), 40)
        value = 40 * int(ordered[i])
        if r:
            value += r * int(ordered[i+1] - ordered[i])
        check.append(100 * value / (40 * denominator))
    assert np.allclose(triple, check, rtol=0, atol=1e-9)
    return triple.tolist()


def _factors(groups, direct, w):
    """Compare pair-rate contrasts within one family and burst condition."""
    steady, freq, delay, joint = groups
    changes = np.column_stack((freq-steady, delay-steady, joint-steady,
                               joint-freq-delay+steady))
    weighted = _weighted(changes, w)
    # Form differences *after* resampling in the independent calculation.
    base, f, d, j = direct
    checks = (f-base, d-base, j-base, (j-d)-(f-base))
    return {name: _interval(weighted[:, k], checks[k], len(steady))
            for k, name in enumerate(FACTORS)}


def _contrast(candidate, reference, idx, w):
    n = idx.shape[1]
    cells, factors = {}, {}
    pair_totals = []
    direct_min = np.full(len(idx)+1, n, dtype=np.int64)
    for stratum in STRATA:
        groups, direct = [], []
        for mode in MODES:
            cell = mode + stratum
            a, b = candidate[cell], reference[cell]
            diff = np.column_stack([np.subtract(a[k], b[k], dtype=np.int64)
                                    for k in PER_GROUP])
            totals = _weighted(diff, w)
            delta = {}
            for col, (metric, count) in enumerate(PER_GROUP.items()):
                key = 'CC' if metric == 'pairs' else metric
                check = _direct(a[key], b[key], idx)
                delta[metric] = _interval(totals[:, col], check, n*count)
                if metric == 'pairs':
                    groups.append(diff[:, col])
                    direct.append(check)
                    pair_totals.append(totals[:, col].copy())
                    np.minimum(direct_min, check, out=direct_min)
            gained = int(np.count_nonzero((a['CC'] == 1) & (b['CC'] == 0)))
            lost = int(np.count_nonzero((a['CC'] == 0) & (b['CC'] == 1)))
            assert gained == np.count_nonzero(groups[-1] > 0)
            assert lost == np.count_nonzero(groups[-1] < 0)
            assert gained - lost == direct[-1][0]
            increased = [k for k in CONTROLS if a[k].sum() > b[k].sum()]
            assert increased == [k for k in CONTROLS if delta[k][0] > 0]
            cells[cell] = dict(gained=gained, lost=lost, delta_pp=delta,
                               increased=increased)
        factors['steady' + stratum] = _factors(groups, direct, w)

    # The limiting cell can change from draw to draw across all 16 cells.
    minima = np.column_stack(pair_totals).min(axis=1)
    return dict(cells=cells, minimum_pp=_interval(minima, direct_min, n),
                factors=factors)


def compare(v, idx, w):
    """Return candidate-minus-reference changes using score.tables and samples."""
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert idx.ndim == 2 and idx.shape == w.shape and min(idx.shape) > 0
    return {a + '-' + b: _contrast(v[a], v[b], idx, w) for a, b in READERS}
