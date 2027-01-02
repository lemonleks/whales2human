"""Independent scalar checks for the synthetic joint comparison.

Each call to audit or match covers one method, one mode and one family.
Contrasts use candidate minus reference, in percentage points.
"""
from operator import index

import numpy as np


JOINT = tuple(x + y for x in 'RCW' for y in 'RCW')
SIGNS = ('s12', 's13', 's14', 's23', 's24', 's34')
MISSES = ('miss1', 'miss2', 'miss3', 'miss4', 'miss5')
FIELDS = ('pairs', 'forward', 'reverse', 'wrong', 'refused', 'abstain',
          'issued_f', 'issued_r', 'right', 'span_ok', 'swap_f', 'swap_r',
          'background', 'edges') + MISSES + JOINT + SIGNS


def _forms(y, t, truth, f):
    n = len(y)
    if not n or y.shape != (n, 30) or t.shape != (n, 30, 5) or truth.shape != (n, 4, 5):
        raise ValueError('Expected 30 decisions and four true forms per group')
    if f not in (0, 1):
        raise ValueError('Expected family 0 (W2) or 1 (P5)')
    return (0, 1) if f == 0 else (2, 3)


def _order(row):
    """Return the six interval comparisons, preserving exact ties."""
    a, b, c, d, e = row.tolist()
    u, v, w, x = b-a, c-b, d-c, e-d
    return tuple(1 if diff > 0 else -1 if diff < 0 else 0
                 for diff in (u-v, u-w, u-x, v-w, v-x, w-x))


def _gates(c, n):
    calls = 2*n - c['abstain']
    single = calls - 2*(c['CC'] + c['CW'] + c['WC'] + c['WW'])
    failures = []
    if 10*c['pairs'] < 9*n:
        failures.append('pairs')
    if not calls or 100*(calls-c['right']) > calls:
        failures.append('accuracy')
    if not calls or 20*(calls-c['span_ok']) > calls:
        failures.append('span')
    if 20*single > n:
        failures.append('unilateral')
    if 50*abs(c['issued_f'] - c['issued_r']) > n:
        failures.append('direction')
    if 25*(c['swap_f'] + c['swap_r']) > n:
        failures.append('swap')
    failures.extend(k for k in ('wrong', 'background', 'edges') if 100*c[k] > n)
    failures.extend(k for k in MISSES if 25*c[k] > n)
    return sorted(failures)


def audit(y, t, truth, f):
    """Return counts, group indicators for two correct calls and failed gates."""
    forms = _forms(y, t, truth, f)
    n = len(y)
    flags = np.zeros(n, dtype=np.int8)
    c = dict.fromkeys(FIELDS, 0)
    for g in range(n):
        labels = y[g].tolist()
        c['background'] += labels[0] >= 0
        c['edges'] += labels[1] >= 0
        state = ''
        for form, swap in zip(forms, ('swap_f', 'swap_r')):
            c[swap] += labels[26+form] >= 0
            start = 6 + 5*form
            for key, label in zip(MISSES, labels[start:start+5]):
                c[key] += label >= 0
            pos = form + 2
            if labels[pos] < 0:
                state += 'R'
                continue
            actual = t[g, pos]
            target = truth[g, form]
            span = actual[-1].item() - actual[0].item()
            expected = target[-1].item() - target[0].item()
            c['span_ok'] += abs(span-expected) <= 8
            ok = labels[pos] == form
            for key, seen, wanted in zip(SIGNS, _order(actual), _order(target)):
                if seen != wanted:
                    c[key] += 1
                    ok = False
            state += 'C' if ok else 'W'
        c[state] += 1
        flags[g] = state == 'CC'

    c['pairs'], c['forward'], c['reverse'], c['refused'] = (c[k] for k in ('CC', 'CR', 'RC', 'RR'))
    c['wrong'] = sum(c[k] for k in JOINT if 'W' in k)
    c['right'] = sum(k.count('C')*c[k] for k in JOINT)
    c['abstain'] = sum(k.count('R')*c[k] for k in JOINT)
    c['issued_f'] = n - c['RR'] - c['RC'] - c['RW']
    c['issued_r'] = n - c['RR'] - c['CR'] - c['WR']
    return c, flags, _gates(c, n)


def samples(n):
    """Sample even groups first, then odd groups, retaining column parity."""
    if n < 2 or n % 2:
        raise ValueError('Expected a positive even group count')
    rng = np.random.Generator(np.random.PCG64(26371401))
    half = n // 2
    draws = rng.integers(half, size=(2, 10000, half))
    draws *= 2
    draws[1] += 1
    return draws.transpose(1, 2, 0).reshape(10000, n)


def _limits(observed, totals, n):
    ordered = sorted(map(int, totals))

    def percentile(p):
        i, r = divmod((len(ordered)-1)*p, 1000)
        value = ordered[i]*1000
        if r:
            value += r*(ordered[i+1]-ordered[i])
        return value/(10*n)

    return 100*int(observed)/n, percentile(25), percentile(975)


def _difference(a, b, idx):
    """Accumulate one signed group contrast across all draws."""
    diff = np.fromiter((int(x)-int(y) for x, y in zip(a, b)), np.int8, count=len(a))
    return diff, np.add.reduce(diff[idx], axis=1, dtype=np.int64)


def paired(a, b, idx):
    """Return losses, gains, point change and two percentile limits."""
    if a.ndim != 1 or b.shape != a.shape or idx.ndim != 2 or idx.shape[1] != len(a):
        raise ValueError('Expected paired group vectors and draws of the same width')
    diff, totals = _difference(a, b, idx)
    lost = int((diff < 0).sum())
    gained = int((diff > 0).sum())
    return lost, gained, *_limits(gained-lost, totals, len(a))


def worst(a, b, idx):
    """Find the smallest paired change across four cells anew in each draw."""
    n = len(a)
    if a.shape != (n, 4) or b.shape != a.shape or idx.ndim != 2 or idx.shape[1] != n:
        raise ValueError('Expected four paired cells per group and group-level draws')
    observed = n
    minima = np.full(len(idx), n, dtype=np.int64)
    for x, y in zip(a.T, b.T):
        diff, totals = _difference(x, y, idx)
        observed = min(observed, int(diff.sum()))
        np.minimum(minima, totals, out=minima)
    return _limits(observed, minima, n)


def match(y, t, q, truth, f, budget):
    """Apply a strict common quality threshold to omissions and targets."""
    forms = _forms(y, t, truth, f)
    budget = index(budget)
    if budget < 0 or q.shape != y.shape:
        raise ValueError('Expected a nonnegative budget and one quality per decision')
    omissions = []
    for g in range(len(y)):
        for form in forms:
            start = 6 + 5*form
            for pos in range(start, start+5):
                if y[g, pos] >= 0:
                    omissions.append(round(float(q[g, pos]), 8))
    omissions.sort(reverse=True)
    # The first excluded rank gives the cutoff for its entire tied block.
    cutoff = omissions[budget] if budget < len(omissions) else 0.0
    accepted = sum(value > cutoff for value in omissions)
    flags = np.zeros(len(y), dtype=np.int8)
    for g in range(len(y)):
        for form in forms:
            pos = 2 + form
            if y[g, pos] != form or round(float(q[g, pos]), 8) <= cutoff:
                break
            if _order(t[g, pos]) != _order(truth[g, form]):
                break
        else:
            flags[g] = 1
    return cutoff, accepted, flags
