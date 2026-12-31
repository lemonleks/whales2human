"""T-2695: a fixed, separated schedule under serially linked histories."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, prod, sin, tau

T = (240, 480, 720, 960)
OUTSIDE = (960,)
HALF = F(1, 2)
GRID = 12, 24, 48, 96, 192, 384


def depth(s):
    return 30 - sin(tau * ((s - 30) % 120) / 120)


def prior(t, calls):
    assert 120 <= t - 120 and t + 30 <= 990
    if any(t - 61 < s <= t for s in calls):
        return None
    if any(t - 31 < s < t for s in OUTSIDE) or (t in OUTSIDE) != (t == T[-1]):
        return None
    starts = [s for s in calls if t - 120 <= s < t]
    up = [s for s in range(30, t, 120) if s >= t - 120]
    if not starts or not up:
        return None
    return (depth(t), (depth(t) - depth(t - 10)) / 10,
            t - max(up), t - max(starts), sum(s < t - 60 for s in starts))


def status(calls):
    last = []
    for t, step in zip(reversed(T), ('cue', 'control', 'shift', 'shift-control'), strict=True):
        h = prior(t, calls)
        if h is None:
            return step
        if last:
            reference = last[-1] if step == 'shift-control' else last[0]
            if any(abs(x - y) > tol for x, y, tol in zip(h, reference, (5, .10, 60, 10, 0))):
                return step
        last.append(h)
    return 'matched'


def race(t, calls):
    def wait(s, events):
        return min((r - s for r in events if s < r <= s + 30), default=31)
    a, b = wait(t, calls), wait(t - 240, calls)
    rival = min(wait(t, OUTSIDE), wait(t - 240, OUTSIDE))
    stop = min(30, a, b, rival)
    return int(a == stop < rival), int(b == stop < rival), stop


def record(h, o):
    return tuple(t + delta for t, x, y in zip(T, h, o, strict=True)
                 for delta, present in [(-105, x), (15, y)] if present)


def bit(v, prob):
    return prob if v else 1 - prob


def law(p, rho):
    stages, calls_law, observed_rates = Counter(), Counter(), Counter()
    matched = refills = 0
    for bits in product((0, 1), repeat=8):
        h, o = bits[::2], bits[1::2]
        weight = HALF ** 4 * bit(o[-1], p)
        for i in range(3):
            weight *= bit(h[i + 1], HALF + rho * (o[i] - HALF))
        calls = record(h, o)
        result = status(calls)
        stages[result] += weight
        assert (result == 'matched') == all(h)
        if result != 'matched':
            continue
        matched += 1
        masked = tuple(s for s in calls if all(not (t < s <= t + 30) for t in T))
        for change in product((0, 1), repeat=4):
            filled = masked + tuple(t + 15 for t, keep in zip(T, change) if keep)
            assert status(filled) == result
            refills += 1
        counts = []
        for j, t in enumerate((T[3], T[1])):
            a, b, duration = race(t, calls)
            counts.extend((a, b))
            observed_rates[2 * j] += weight * a / duration
            observed_rates[2 * j + 1] += weight * b / duration
        calls_law[tuple(counts)] += weight

    m = stages['matched']
    assert sum(stages.values()) == 1 and m == F(1, 16)
    assert (matched, refills) == (16, 256)
    # Given H_2...H_4 all present, Bayes' rule acts on three separate bits.
    q = HALF + rho / 2
    cond = {o: w / m for o, w in calls_law.items()}
    assert cond == {o: prod(bit(v, r) for v, r in zip(o, (p, q, q, q)))
                    for o in product((0, 1), repeat=4)}
    a, b, c, d = [observed_rates[i] / m for i in range(4)]
    assert (a, b, c, d) == (p / 15, q / 15, q / 15, q / 15)
    print('rho', rho, 'cue', p, 'failed cue/control/shift/shift-control then kept',
          *(stages[k] for k in ('cue', 'control', 'shift', 'shift-control', 'matched')))
    print('  matched histories', matched, 'joint refills preserving selection', refills)
    print('  rates cue/control/shift/shift-control', a, b, c, d,
          'RR', a / b, 'D', a-b, 'S', c-d, 'D-S', a-b-c+d)
    return q, cond


@lru_cache(None)
def cutoff(k):
    # Smallest x for which Pr[Bin(2k,1/2) - k >= x] <= 1/40.
    upper, total = 0, 2 ** (2 * k)
    for x in range(k, -1, -1):
        mass = comb(2 * k, k + x)
        if 40 * (upper + mass) > total:
            assert 40 * upper <= total
            return x + 1
        upper += mass
    raise AssertionError


@lru_cache(None)
def counts(n, p):
    h = 4 * p
    assert h.denominator == 1
    h = int(h)
    return tuple(comb(n, k) * h ** k * (4 - h) ** (n - k) for k in range(n+1))


@lru_cache(None)
def differences(n, p, q, untrimmed=False):
    # Counts use denominator 4**n per arm. Skip all-zero arms, without renormalizing.
    y = [0] * (2*n + 1)
    for i, a in enumerate(counts(n, p)):
        if i or untrimmed:
            for j, b in enumerate(counts(n, q)):
                if j or untrimmed:
                    y[n + i - j] += a * b
    return tuple(y)


def probabilities(n, p, q):
    x, y = differences(n, p, q), differences(n, q, q)
    cx, cz = cutoff(n), cutoff(2*n)
    up = down = 0
    for i, w in enumerate(x):
        if i-n >= cx:
            up += w * sum(y[:i-cz+1]) if i >= cz else 0
        if n-i >= cx:
            down += w * sum(y[i+cz:])
    den = 4 ** (4*n)
    empty = den - sum(x)*sum(y)
    assert 0 <= up + down + empty <= den
    return F(up, den), F(down, den), F(empty, den)


def verify(cond, p, q):
    joint = Counter()
    up = down = empty = F(0)
    for a, b in product(cond, repeat=2):
        w = cond[a] * cond[b]
        i, j, k, l = [u + v for u, v in zip(a, b)]
        if min(i, j, k, l) == 0:
            empty += w
            continue
        x, y = i-j, k-l
        joint[x, y] += w
        if x >= cutoff(2) and x-y >= cutoff(4):
            up += w
        if -x >= cutoff(2) and y-x >= cutoff(4):
            down += w
    for i, a in enumerate(differences(2, p, q)):
        for j, b in enumerate(differences(2, q, q)):
            assert joint[i-2,j-2] == F(a * b, 4 ** 8)
    assert (up, down, empty) == probabilities(2, p, q)


def display(x):
    value = f'{float(x):.9g}'
    if value == '1' and x < 1:
        return f'1-{float(1-x):.9g}'
    return value


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for n in GRID:
        # Full null marginal laws before zero-arm abstention.
        for k in (n, 2*n):
            mass = differences(k, HALF, HALF, True)
            assert mass == tuple(comb(2*k, i) * 4**k for i in range(2*k+1))
            c = cutoff(k)
            assert sum(mass[c+k:])*40 <= sum(mass) < sum(mass[c+k-1:])*40
    for rho, p in product((F(0), HALF, -HALF), (HALF, F(3, 4))):
        q, cond = law(p, rho)
        verify(cond, p, q)
        print('  matched expected_candidates X_cut X-Y_cut support opposite zero_arm')
        passed = []
        for n in GRID:
            up, down, empty = probabilities(n, p, q)
            print(' ', n, 16*n, cutoff(n), cutoff(2*n),
                  *(display(x) for x in (up, down, empty)))
            if p == HALF:
                if up > F(1,20) or down > F(1,20):
                    print('  false-direction limit exceeded', n, 'support' if up > down else 'opposite')
            elif up >= F(4,5):
                passed.append(n)
        if p > HALF:
            print('  first grid N reaching 80%', min(passed, default='none'))


if __name__ == '__main__':
    main()
