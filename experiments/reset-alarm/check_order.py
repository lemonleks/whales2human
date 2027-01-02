"""Independent integer and rational replay of the order trials in T-5391.

No imports from the primary implementation or the parent experiments.
Compare stdout with alarm.py --audit. Keys are test, list, direction,
true label, pick shift, step magnitude and monitor error in quarters, method.
Counts are trials, order calls, wrong signs outside the guard, calls in it,
label calls and mistakes, position calls and mistakes, lost true phase pairs,
excluded labels, empty fits, mask refusals, two distinct positions, then
order, label and position losses relative to Wide (unused for test 1).
Each SHA-256 covers 1,056 five-byte records in plan order: order, label
and position each plus one, loss of truth, and number of excluded labels.
"""
# SPDX-License-Identifier: MIT
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
from math import ceil, floor, isqrt
import sys

RATE = 9766
X = (0, 25, 75, 100)
FIRST = (1800, 256)
SECOND = {'far': (2800, 288), 'near': (1820, 257), 'same': FIRST}
SIGNS = (-1, 1)
CUTS = (-F(RATE, 30), -F(1, 4), F(1, 4))
GAPS = (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536)
# Movement uses an exact integer grid finer than the 960 ticks/sample fit.
UNIT = 256 * RATE * 1024
SCALE = UNIT * 960
MARGIN = SCALE // 256 + 34 * (SCALE // 1024) + 960


@cache
def travel(site, x):
    """Enclose the signed direct delay between rational bounds."""
    radius, q512 = site
    square = 256 * (radius**2 + x**2) + radius*x*q512
    a = isqrt(square << 96)
    b = a + (a*a < (square << 96))
    return tuple((F(z, 1 << 52) - radius) * F(RATE, 1500) for z in (a, b))


@cache
def receiver(site, phase, drift, jump, cut, shift):
    marks, bits = [], []
    for x, h in zip(X, (F(0), drift, -drift, drift)):
        lo, hi = travel(site, x)
        e = shift if x == 100 else 0
        assert (lo + e >= cut) == (hi + e >= cut)
        bit = int(lo + e >= cut)
        base = phase + 34*h + jump*(bit - (cut <= 0))
        pair = [floor(base + (t+e)*(1+h/RATE) + F(1, 2)) for t in (lo, hi)]
        assert pair[0] == pair[1]
        marks.append(pair[0])
        bits.append(bit)
    return tuple(marks), tuple(bits)


@cache
def movement(phase, u, jump, cut):
    readings = []
    for n in GAPS:
        d = F(n, 256)
        v = phase + d + u*(34+d/RATE) + jump*((d >= cut) - (cut <= 0))
        assert (v*SCALE).denominator == 1
        readings.append(int(v*SCALE))
    return tuple(readings)


@cache
def boxes(sites, marks, bits):
    """Return one pair of closed before/after bins per site and suspect."""
    result = []
    for j, site in enumerate(sites):
        bins = []
        for m, x in zip(marks, X):
            lo, hi = travel(site, x)
            left, right = floor(lo*960), ceil(hi*960)
            assert floor(hi*960) == left and ceil(lo*960) == right
            w = 480 + (ceil(F(960, 1024)*(34 + F(x, 1500))) if x else 0)
            bins.append((960*m - right - w, 960*m - left + w))
        for bad in range(4):
            rows = [[], []]
            for i, (l, h) in enumerate(bins):
                pad = (3840 + int(i != 0)) if i == bad else 0
                rows[bits[i]].append((l-pad, h+pad))
            intervals = [(max(a for a, _ in group), min(b for _, b in group))
                         if group else None for group in rows]
            if all(pair is None or pair[0] <= pair[1] for pair in intervals):
                result.append((j, *intervals))
    return result


@cache
def fit(sites, marks, bits, limits):
    """Intersect the rectangular constraints and the step strip by vertices."""
    if None in marks or limits[0] > limits[1]:
        return ()
    result = []
    for j, before, after in boxes(sites, marks, bits):
        # The three boundary line families are x, y and y-x. Intersect
        # every nonparallel pair. A free phase contributes no boundary.
        x, y = before or (), after or ()
        corners = list(product(x, y))
        corners.extend((p, p+s) for p in x for s in limits)
        corners.extend((q-s, q) for q in y for s in limits)
        ok = [(p, q) for p, q in corners
              if (not x or x[0] <= p <= x[1]) and (not y or y[0] <= q <= y[1])
              and limits[0] <= q-p <= limits[1]]
        if ok:
            result.append((j, min(map(min, ok)), max(map(max, ok)), x, y))
    return tuple(result)


def contains(pieces, limits, true, p, q):
    return limits[0] <= q-p <= limits[1] and any(
        j == true and (not x or x[0] <= p <= x[1]) and (not y or y[0] <= q <= y[1])
        for j, _, _, x, y in pieces)


def classify(sites, marks, bits, values, limits):
    pieces = fit(sites, marks, bits, limits)
    if not pieces:
        return (0,)*len(values), -1, -1, 2
    labels = {row[0] for row in pieces}
    positions = {sites.index(sites[j]) for j in labels}
    left = min(row[1] for row in pieces)*UNIT - MARGIN
    right = max(row[2] for row in pieces)*UNIT + MARGIN
    calls = tuple((v > right) - (v < left) for v in values)
    label = min(labels) if len(labels) == 1 else -1
    position = min(positions) if len(positions) == 1 else -1
    return calls, label, position, 2-len(labels)


@cache
def witness(site, bits, phase, drift, jump, cut):
    """Construct the small-jump history and check the unrounded equality."""
    small = jump * F(2, 3)
    assert abs(small) == F(3, 2)
    assert abs((small+jump)/2 - jump) == abs((small+jump)/2 - small) == F(3, 8)
    majority = int(sum(bits) >= 3)
    assert sum(bits) != 2
    if bits[0] != majority:
        new_cut = 45 if majority else -45
    elif bits[3] != majority:
        new_cut = -296 if majority else 296
    else:
        new_cut = -1024 if majority else 1024
    assert (new_cut <= 0) == bits[0]
    p = phase - jump*(cut <= 0)
    p2 = p + (jump-small)*majority
    for bit, x, h in zip(bits, X, (F(0), drift, -drift, drift)):
        e = (jump-small)*(bit-majority)/(1+h/RATE)
        assert abs(e) <= 4
        # The coefficient of the unknown exact travel time is unchanged.
        # Check both sides of the enclosure for the flag and the affine value.
        for t in travel(site, x):
            assert bit == (t+e >= new_cut)
            assert p + t + h*(34+t/RATE) + jump*bit == (
                p2 + (t+e) + h*(34+(t+e)/RATE) + small*bit)
    return p2, p2+small, new_cut


def trials(test, name, ray, label, shift, mag, eta, methods, output, distinct):
    sites = tuple((r, q*ray) for r, q in (FIRST, SECOND[name]))
    site = sites[label]
    rows = {method: [0]*16 for method in methods}
    stamps = {method: sha256() for method in methods}
    for r, u, sign, cut, i in product(SIGNS, SIGNS, SIGNS, CUTS, range(-2, 2)):
        phase = F(16*i + (13 if test == 1 else 9), 64)
        drift, jump = F(r, 1024), F(sign*mag, 4)
        marks, bits = receiver(site, phase, drift, jump, cut, shift)
        values = movement(phase, F(u, 1024), jump, cut)
        p = int(phase*960) - 240*mag*sign*(cut <= 0)
        q = p + 240*mag*sign
        w = (sign*mag + eta)*240
        narrow, wide = (-1440, 1440), (-2400, 2400)
        bounds = dict(narrow=narrow, wide=wide,
                      switch=wide if abs(w) > 1680 else narrow,
                      interval=(max(-2400, w-240), min(2400, w+240)))
        # Switch only alarms beyond (1.5 + 0.25) samples. Equality defers.
        if test == 1:
            distinct[name, ray].add((marks, bits))
            a, b, alt_cut = witness(site, bits, phase, drift, jump, cut)
            assert contains(fit(sites, marks, bits, narrow), narrow, label, a*960, b*960)
        for method in methods:
            lim = bounds[method]
            for bad in range(4):
                masked = marks[:bad] + (None,) + marks[bad+1:]
                assert not fit(sites, masked, bits, lim)
            decision = classify(sites, marks, bits, values, lim)
            calls, lab, loc, excluded = decision
            if name == 'same' and lim[0] <= q-p <= lim[1]:
                assert (lab, loc) == (-1, 0)
            if method == 'wide' or test == 1:
                base, old_lab, old_loc, _ = decision
            lost = not contains(fit(sites, marks, bits, lim), lim, label, p, q)
            count = rows[method]
            for j, n in enumerate(GAPS):
                y = calls[j]
                if test == 1:
                    # Movement stays near x=0 on the side of zero,
                    # even when the reference is the singleton arrival.
                    d2 = F(values[j], SCALE) - (a, b)[alt_cut <= 0]
                    assert (d2 >= alt_cut) == (alt_cut <= 0)
                    assert ((a, b)[d2 >= alt_cut]+d2)*SCALE == values[j]
                    assert not y or d2*y > F(1, 256)
                count[0] += 1
                count[1] += abs(y)
                count[2] += y*n < -1
                count[3] += y != 0 and abs(n) <= 1
                count[13] += base[j] != 0 and y != base[j]
                stamps[method].update(bytes([y+1, lab+1, loc+1, lost, excluded]))
            flags = (lab >= 0, lab >= 0 and lab != label, loc >= 0,
                     loc >= 0 and sites[loc] != site, lost, excluded, excluded == 2,
                     4, excluded == 0 and name != 'same')
            for k, flag in enumerate(flags, 4):
                count[k] += len(GAPS)*flag
            count[14] += len(GAPS)*(old_lab >= 0 and old_lab != lab)
            count[15] += len(GAPS)*(old_loc >= 0 and old_loc != loc)
    for method, counts in rows.items():
        assert counts[0] == 1056 and counts[11] == 4224
        key = (test, name, ray, label, shift, mag, eta, method)
        output[key] = (*counts, stamps[method].hexdigest())


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    distinct, results = defaultdict(set), {}
    for name, ray, label in product(SECOND, SIGNS, (0, 1)):
        trials(1, name, ray, label, 0, 9, 0, ('narrow',), results, distinct)
        for shift, mag, eta in product((0, -4, 4), (6, 7, 9), (-1, 0, 1)):
            trials(4, name, ray, label, shift, mag, eta,
                   ('wide', 'narrow', 'interval', 'switch'), results, distinct)
    assert len(results) == 1308
    for key in sorted(distinct):
        print('unique marks and flags', *key, len(distinct[key]), file=sys.stderr)
    for key in sorted(results):
        print(*key, *results[key])


if __name__ == '__main__':
    main()
