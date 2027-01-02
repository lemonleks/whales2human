"""Prespecified secondary diagnostics on saved synthetic decisions.

Contrast keys give the candidate first. Interval endpoints and changes are
in percentage points. Every resample keeps each background group intact.
"""
from collections import Counter

import numpy as np

if __package__:
    from . import recount
else:
    import recount


READERS = ('H400', 'J1', 'J2', 'J3', 'L')
MODES = ('solo', 'weak', 'burst', 'both', 'drift', 'mixed')
FAMILIES = ('W2', 'P5')
CONTRASTS = ((1, 0), (2, 0), (3, 0), (4, 0), (2, 4))
DRIFT_MODES = (1, 3, 4, 5)


def _key(a, b):
    return READERS[a] + '-' + READERS[b]


def _cell(m, f):
    return MODES[m] + '/' + FAMILIES[f]


def _pairs(y, t, q, truth, modes):
    if __package__:
        from .score import tally
    else:
        from score import tally

    n = len(truth)
    assert truth.shape == (n, 4, 5) and y.shape == (5, n, 6, 30)
    assert q.shape == y.shape and t.shape == y.shape + (5,)
    result = {}
    for m in modes:
        for f in (0, 1):
            for r in range(5):
                args = (y[r, :, m], t[r, :, m], truth, f)
                counts, flags = tally(*args)
                independent, check, _ = recount.audit(*args)
                assert counts == independent and np.array_equal(flags, check)
                result[r, m, f] = np.asarray(flags, dtype=np.int8)
    return result


def _draws(n):
    """Verify the shared index draws and build a separate count representation."""
    idx = recount.samples(n)
    rng = np.random.Generator(np.random.PCG64(26371401))
    for parity in (0, 1):
        sample = rng.integers(0, n//2, (10000, n//2))
        sample *= 2
        sample += parity
        assert np.array_equal(sample, idx[:, parity::2])
    weights = np.empty((len(idx), n), dtype=np.int16)
    for i, draw in enumerate(idx):
        weights[i] = np.bincount(draw, minlength=n)
    return idx, weights


def _interval(diff, weights):
    totals = weights @ diff.astype(np.int16)
    low, high = np.percentile(totals, (2.5, 97.5))
    n = len(diff)
    return 100*int(diff.sum())/n, 100*float(low)/n, 100*float(high)/n


def _paired(a, b, draws):
    idx, weights = draws
    lost, gained, delta, low, high = recount.paired(a, b, idx)
    assert lost == np.count_nonzero(b > a) and gained == np.count_nonzero(a > b)
    assert np.allclose((delta, low, high), _interval(a-b, weights), rtol=0, atol=1e-10)
    return dict(candidate_pairs=int(a.sum()), reference_pairs=int(b.sum()),
                lost=lost, gained=gained, delta_pp=delta, lo=low, hi=high)


def _levels(y, q, f):
    """Map each attainable omission count to its strict lower threshold."""
    start = 6 + 10*f
    slots = slice(start, start+10)
    scores = q[:, slots][y[:, slots] >= 0]
    ties = Counter(round(float(x), 8) for x in scores)
    assert all(x > 0 and np.isfinite(x) for x in ties)
    levels = {}
    count = 0
    for level in sorted(ties, reverse=True):
        levels[count] = level
        count += ties[level]
    levels[count] = 0.0
    return levels


def cost(y, t, q, truth):
    """Compare at the largest shared omission count, keeping cutoffs fixed."""
    pairs = _pairs(y, t, q, truth, range(6))
    draws = _draws(len(truth))
    out = {_key(a, b): {} for a, b in CONTRASTS}
    for m in range(6):
        for f in (0, 1):
            levels = [_levels(y[r, :, m], q[r, :, m], f) for r in range(5)]
            totals = [max(row) for row in levels]
            for a, b in CONTRASTS:
                common = max(levels[a].keys() & levels[b].keys())
                # Independent rank-based descent from the smaller raw total.
                budget = min(totals[a], totals[b])
                while True:
                    checks = [recount.match(y[r, :, m], t[r, :, m], q[r, :, m],
                                            truth, f, budget) for r in (a, b)]
                    if checks[0][1] == checks[1][1]:
                        break
                    smaller = min(row[1] for row in checks)
                    assert smaller < budget
                    budget = smaller

                matched = []
                for r, (cut, accepted, check) in zip((a, b), checks):
                    assert accepted == common and cut == levels[r][common]
                    first = 2 + 2*f
                    keep = [all(round(float(score), 8) > cut for score in row)
                            for row in q[r, :, m, first:first+2]]
                    flags = pairs[r, m, f] * np.asarray(keep, dtype=np.int8)
                    assert np.array_equal(flags, check)
                    matched.append(flags)
                out[_key(a, b)][_cell(m, f)] = dict(
                    candidate_omissions=totals[a], reference_omissions=totals[b],
                    matched_omissions=common, candidate_cut=levels[a][common],
                    reference_cut=levels[b][common], **_paired(*matched, draws))
    return out


def _attribution(y, t, truth, f, gain):
    first = 2*f
    start = 6 + 5*first
    observed = t[:, 2+first:4+first, ::4].astype(np.int64)
    expected = truth[:, first:first+2, ::4].astype(np.int64)
    accurate = (np.abs(observed-expected) <= 4).all(axis=(1, 2))
    persistent = (y[:, [start, start+4, start+5, start+9]] >= 0).sum(axis=1)
    result = (int(accurate[gain].sum()), int((persistent[gain] > 0).sum()),
              int(persistent[gain].sum()), int((accurate[gain] & (persistent[gain] == 0)).sum()))

    # Scalar check on just the newly correct groups, by direction and end.
    timing = groups = calls = both = 0
    for g in np.flatnonzero(gain):
        errors = []
        hits = 0
        for form in (first, first+1):
            for end in (0, 4):
                errors.append(abs(int(t[g, 2+form, end])-int(truth[g, form, end])))
                hits += int(y[g, 6+5*form+end] >= 0)
        timing += max(errors) <= 4
        groups += hits > 0
        calls += hits
        both += max(errors) <= 4 and hits == 0
    assert result == (timing, groups, calls, both)
    return dict(timing_ok=timing, persistent_groups=groups, persistent_calls=calls,
                survived=both)


def edges(y, t, q, truth):
    """Count endpoint timing and matched-deletion outcomes among pair gains."""
    pairs = _pairs(y, t, q, truth, range(6))
    draws = _draws(len(truth))
    out = {}
    for a, b in CONTRASTS:
        cells = out[_key(a, b)] = {}
        for m in range(6):
            for f in (0, 1):
                x, z = pairs[a, m, f], pairs[b, m, f]
                row = _paired(x, z, draws)
                row.update(_attribution(y[a, :, m], t[a, :, m], truth, f, x > z))
                row['survived_minus_lost'] = row['survived'] - row['lost']
                cells[_cell(m, f)] = row
    return out


def _frequency(n):
    """Replay only the generator prefix needed for descriptive frequency counts."""
    values = []
    for i in range(n):
        signal = np.random.Generator(np.random.PCG64([26371302, i]))
        signal.integers(620, 681)
        signal.uniform(.65, 1.35)
        values.append(signal.uniform(2950, 3820))
    return np.asarray(values)


def _change(before, after, draws):
    """Paired change of contrasts, allowing up to two pairs per group."""
    idx, weights = draws
    diff = after - before
    delta, low, high = _interval(diff, weights)
    # Recount directly by sampled group IDs and interpolate the sorted ranks.
    ordered = sorted(map(int, diff[idx].sum(axis=1)))
    limits = []
    for numerator in (1, 39):
        i, r = divmod(numerator*(len(ordered)-1), 40)
        limits.append(100*((40-r)*ordered[i]+r*ordered[i+1])/(40*len(diff)))
    assert np.allclose((low, high), limits, rtol=0, atol=1e-10)
    assert delta == 100*(int(after.sum())-int(before.sum()))/len(diff)
    return dict(delta_pp=delta, lo=low, hi=high)


def drift(y, t, q, truth):
    """Report amplitude-stratified effects, drift changes and frequency counts."""
    n = len(truth)
    pairs = _pairs(y, t, q, truth, DRIFT_MODES)
    idx, weights = _draws(n)
    strata = {'all': (slice(None), (idx, weights))}
    for p, name in enumerate(('even', 'odd')):
        groups = slice(p, None, 2)
        strata[name] = (groups, (idx[:, groups]//2, weights[:, groups].copy()))

    out = {}
    for a, b in CONTRASTS:
        cells = out[_key(a, b)] = {}
        for f in (0, 1):
            for m in DRIFT_MODES:
                cells[_cell(m, f)] = {
                    name: _paired(pairs[a, m, f][s], pairs[b, m, f][s], draws)
                    for name, (s, draws) in strata.items()}
            for before, after in ((1, 4), (3, 5)):
                baseline = pairs[a, before, f] - pairs[b, before, f]
                shifted = pairs[a, after, f] - pairs[b, after, f]
                cells[MODES[before] + '_to_' + _cell(after, f)] = {
                    name: _change(baseline[s], shifted[s], draws)
                    for name, (s, draws) in strata.items()}

    freq = _frequency(n)
    bins = {'below_3385': freq < 3385, 'at_least_3385': freq >= 3385}
    out['frequency'] = {}
    for m in DRIFT_MODES:
        for f in (0, 1):
            rows = out['frequency'][_cell(m, f)] = {}
            for name, mask in bins.items():
                rows[name] = {'n': int(mask.sum())}
                for r, reader in enumerate(READERS):
                    rows[name][reader] = int(pairs[r, m, f][mask].sum())
            assert sum(row['n'] for row in rows.values()) == n
            for r, reader in enumerate(READERS):
                assert sum(row[reader] for row in rows.values()) == pairs[r, m, f].sum()
    return out
