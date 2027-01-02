"""T-5391. Replay the synthetic clock tests. See plan.md and README.md."""
# SPDX-License-Identifier: MIT
import argparse
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha1, sha256
from itertools import product
from math import acos, degrees
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'clock-jump-order'
PINS = {'midpoint.py': 'f47ebc35fe8e228d2c8a73e3259389cfb3666b22',
        'triples.py': 'b462410b2e47ede3682e2bfe6714fa58737af121'}
for name, expected in PINS.items():
    source = (PARENT / name).read_bytes().replace(b'\r\n', b'\n')
    # The pinned midpoint blob uses LF except for its final CRLF.
    # Reconstruct that layout even on a checkout with converted endings.
    if name == 'midpoint.py' and source.endswith(b'\n'):
        source = source[:-1] + b'\r\n'
    blob = b'blob %d\0' % len(source) + source
    if sha1(blob).hexdigest() != expected:
        raise RuntimeError(f'Check the pinned input {name}')
sys.path[:0] = [str(HERE), str(PARENT)]
import midpoint as m
import monitor
from triples import E, RATE, LINE, schedules

NARROW = (-1440, 1440)
WIDE = (-2400, 2400)
GAPS = (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536)
FIELDS = ('N order sign_error guard_error label label_error position position_error '
          'lost_truth excluded empty masked dual lost_order lost_label lost_position')
GUARD = m.SEG_GUARD


def methods(w):
    """Limits in clock ticks, for a reading w in samples."""
    if w is None:
        return {'wide': WIDE, 'interval': WIDE}
    wt = w * 960
    assert wt.denominator == 1
    lo, hi = int(wt)-240, int(wt)+240
    alarm = lo > NARROW[1] or hi < NARROW[0]
    return {'wide': WIDE, 'narrow': NARROW, 'switch': WIDE if alarm else NARROW,
            'interval': (max(WIDE[0], lo), min(WIDE[1], hi))}


@cache
def fit(marks, sites, bits, limits):
    if len(marks) != 4 or None in marks or limits[0] > limits[1]:
        return ()
    # The earlier log_fit wrapper accepts only limits within NARROW.
    # Use its projection kernel directly for the wider and signed bounds.
    cells = m.phase_pairs(marks, sites, bits, limits)
    if limits == NARROW:
        assert cells == m.log_fit(marks, sites, bits, 'trust')
    return cells


@cache
def choices(marks, sites, bits, limits):
    cells = fit(marks, sites, bits, limits)
    for i in range(4):
        assert not fit(marks[:i]+(None,)+marks[i+1:], sites, bits, limits)
    labels = {q[0] for q in cells}
    positions = {sites[j] for j in labels}
    lab = next(iter(labels)) if len(labels) == 1 else -1
    pos = sites.index(next(iter(positions))) if len(positions) == 1 else -1
    low = min((min(q[1], q[3]) for q in cells), default=None)
    high = max((max(q[2], q[4]) for q in cells), default=None)
    return cells, lab, pos, 2-len(labels), len(positions) == 2, low, high


@cache
def movement(p, a, cut, u):
    result = []
    for n in GAPS:
        d = n*E
        v = p+d+u*(34+d/RATE)+a*(d >= cut)
        # Compare integer projection endpoints to v +/- the exact guard.
        # Floor and ceiling retain equality at either integer boundary.
        plus, minus = 960*v+GUARD, 960*v-GUARD
        result.append((n, v, plus.numerator//plus.denominator,
                       -(-minus.numerator//minus.denominator)))
    return result


@cache
def admissible_phase(site, marks, bits, p, a, r):
    """An identical pre-rounding observation at a smaller step."""
    total = sum(bits)
    assert total in (0, 1, 3, 4)
    majority = int(total > 2)
    if total in (0, 4):
        cut = -1024 if majority else 1024
    elif bits[0] != majority:
        cut = 45 if majority else -45
    else:
        cut = -296
    b = a*F(2, 3)
    v0 = p+(a-b)*majority
    s2 = v0+b*(cut <= 0)
    assert abs(b) == F(3, 2) and b*a > 0
    common = (a+b)/2
    assert abs(common) == F(15, 8) and abs(common-a) == abs(common-b) == F(3, 8)
    assert monitor.single(int(8*common), 3) == 'defer'
    changed = 0
    for bit, x, h, mark in zip(bits, LINE, (0, r, -r, r), marks):
        slope = 1+h/RATE
        shift = (bit-majority)*(a-b)/slope
        changed += shift != 0
        assert abs(shift) <= 4 and m.reached(*site, x, cut-shift) == bit
        # The same direct travel coefficient multiplies t in both histories.
        origin = v0+b*bit+34*h+slope*shift
        assert origin == p+a*bit+34*h
        assert m.reached(*site, x, (mark-F(1, 2)-origin)/slope)
        assert not m.reached(*site, x, (mark+F(1, 2)-origin)/slope)
    assert changed <= 1
    return s2, cut, b, v0


def tally(cells, lab, pos, excluded, dual, low, high, truth, readings,
          reference, digest, witness):
    true, actual, p0, p1, limits = truth
    kept = limits[0] <= p1-p0 <= limits[1] and any(
        k == true and l <= p0 <= h and a <= p1 <= b for k, l, h, a, b in cells)
    n = len(readings)
    calls, wrong, guard, lost = 0, 0, 0, 0
    orders = []
    for i, (gap, v, upper_floor, lower_ceil) in enumerate(readings):
        order = 0 if not cells else int(lower_ceil > high)-int(upper_floor < low)
        orders.append(order)
        if order:
            calls += 1
            guard += abs(gap) <= 1
            wrong += abs(gap) > 1 and gap*order < 0
        if reference is not None:
            old = reference[0][i]
            lost += old != 0 and order != old
        if witness is not None:
            s2, cut, b, _ = witness
            d2 = v-s2
            assert abs(d2) < 45 and s2+d2+b*((d2 >= cut)-(0 >= cut)) == v
            assert not order or d2*order > E
        digest.update(bytes((order+1, lab+1, pos+1, int(not kept), excluded)))
    drop_l = reference is not None and reference[1] >= 0 and lab != reference[1]
    drop_p = reference is not None and reference[2] >= 0 and pos != reference[2]
    stats = (n, calls, wrong, guard, n*(lab >= 0), n*(lab >= 0 and lab != true),
             n*(pos >= 0), n*(pos >= 0 and pos != actual), n*(not kept),
             n*excluded, n*(not cells), 4*n, n*dual, lost, n*drop_l, n*drop_p)
    return (orders, lab, pos), stats


def controls():
    assert methods(None)['interval'] == WIDE
    assert methods(F(7, 4))['switch'] == NARROW  # touching from outside
    assert methods(F(-2))['switch'] == WIDE
    assert not fit((0, 0, 0, 0), m.BEACONS['same'], (1,)*4, methods(F(3))['interval'])
    # Exercise exact guard ties on both sides of a single zero endpoint.
    assert GUARD == 960*(F(1, 256)+(34+F(1, 256*RATE))/1024)
    for ticks in (-GUARD, GUARD):
        assert not (ticks+GUARD < 0 or ticks-GUARD > 0)


def grid():
    totals = defaultdict(lambda: [0]*16)
    signed = defaultdict(lambda: [0]*16)
    hashes = defaultdict(sha256)
    observations = defaultdict(set)
    examples = {}
    for test, name, ray, true in product((1, 4), m.BEACONS, (-1, 1), (0, 1)):
        sites = tuple((R, ray*q) for R, q in m.BEACONS[name])
        site = sites[true]
        for pick, mag in ([(0, 9)] if test == 1 else product((-4, 0, 4), (6, 7, 9))):
            for kind, r, u, a, cut in schedules(-1, 1024, F(mag, 4), 64):
                if kind != 'reset':
                    continue
                for i in range(-2, 2):
                    s = F(16*i+(13 if test == 1 else 9), 64)
                    p = s-a*(cut <= 0)
                    p0, p1 = int(960*p), int(960*(p+a))
                    assert p0 == 960*p and p1 == 960*(p+a)
                    marks = m.segment_readings(site, s, r, a, cut, pick, 3)
                    bits = m.pick_bits(site, cut, 3, pick)
                    readings = movement(p, a, cut, u)
                    witness = None
                    if test == 1:
                        observations[name, ray].add((marks, bits))
                        witness = admissible_phase(site, marks, bits, p, a, r)
                        _, _, b, v0 = witness
                        assert any(j == true and l <= 960*v0 <= h and lo <= 960*(v0+b) <= hi
                                   for j, l, h, lo, hi in fit(marks, sites, bits, NARROW))
                    for eta in ((0,) if test == 1 else (-1, 0, 1)):
                        limits = {'narrow': NARROW} if test == 1 else methods(a+F(eta, 4))
                        wide = None
                        for method, bounds in limits.items():
                            key = (test, name, ray, true, pick, mag, eta, method)
                            trial = choices(marks, sites, bits, bounds)
                            answer, stats = tally(*trial, (true, sites.index(site), p0, p1, bounds),
                                                  readings, wide, hashes[key], witness)
                            if method == 'wide':
                                wide = answer
                            if method in ('wide', 'interval') and name == 'same':
                                assert answer[1:] == (-1, 0)
                            row = totals[key]
                            sub = signed[key+(1 if a > 0 else -1,)]
                            for j, value in enumerate(stats):
                                row[j] += value
                                sub[j] += value
                            if stats[2] or stats[3]:
                                for y, (gap, v, _, _) in zip(answer[0], readings):
                                    if y and y*gap <= 1:
                                        examples.setdefault((test, method, mag, abs(gap) <= 1),
                                                            (key, r, u, a, cut, s, gap, marks, bits, v, y))
    assert len(totals) == 12+3*3*3*4*12
    assert all(x[0] == 1056 and x[11] == 4224 for x in totals.values())
    assert all(x[0] == 528 for x in signed.values())
    return totals, signed, hashes, observations, examples


def audit(rows, hashes):
    for key in sorted(rows):
        yield ' '.join(map(str, (*key, *rows[key], hashes[key].hexdigest())))


def span(name):
    first, second = m.BEACONS[name]
    return degrees(abs(acos(first[1])-acos(second[1])))


def rates(row):
    """Refusals and exact error fractions, conditional on a decision."""
    for calls, errors in ((row[1], row[2]+row[3]), (row[4], row[5]), (row[6], row[7])):
        yield row[0]-calls
        yield f'{errors}/{calls}' if calls else 'NA'


def details(rows, by_sign):
    key_names = 'test sites ray true pick mag4 eta4 method'
    if by_sign:
        key_names += ' reset_sign'
    extra = 'angle_deg order_refuse order_rate label_refuse label_rate pos_refuse pos_rate'
    print('\t'.join((key_names+' '+FIELDS+' '+extra).split()))
    for key, row in sorted(rows.items()):
        width = span(key[1]) if row[12] else 0
        print(*key, *row, f'{width:.8f}', *rates(row), sep='\t')


def combine(rows):
    return [sum(col) for col in zip(*rows, strict=True)]


def show(tag, pairs):
    x = combine(row for _, row in pairs)
    width = max((span(key[1]) for key, row in pairs if row[12]), default=0)
    print(tag, *x, f'{width:.8f}', *rates(x))


def summary(rows, signed, hashes, obs, examples):
    print('1. Identical alternate readings at 1.5 for all 2.25 inputs.')
    previous = [(k, v) for k, v in rows.items() if k[0] == 1]
    stress = combine(row for _, row in previous)
    assert (stress[0], stress[1], stress[2]+stress[3], stress[10]) == (12672, 5782, 835, 0)
    print('Each signed site list has 2112 trials. Distinct tuples of marks and bits')
    for key, values in sorted(obs.items()):
        print(*key, len(values))
    print('group', FIELDS, 'angle_deg order_refuse order_rate label_refuse label_rate pos_refuse pos_rate')
    show('stress', previous)
    print('Matched inputs', stress[0], 'admissible order errors 0. No forced separation.')
    print()
    print(monitor.report())
    print()
    print('4. New phases. Fractions count errors among calls. NA means no calls.')
    print('group', FIELDS, 'angle_deg order_refuse order_rate label_refuse label_rate pos_refuse pos_rate')
    for method in ('narrow', 'wide', 'switch', 'interval'):
        pairs = [(k, v) for k, v in rows.items() if k[0] == 4 and k[7] == method]
        assert len(pairs) == 324
        show(method, pairs)
        for site in m.BEACONS:
            show(method+'/'+site, [(k, v) for k, v in pairs if k[1] == site])
        for mag in (6, 7, 9):
            show(f'{method}/{mag/4:g}', [(k, v) for k, v in pairs if k[5] == mag])
        for sign in (-1, 1):
            show(f'{method}/sign{sign:+d}', [(k, v) for k, v in signed.items()
                                            if k[0] == 4 and k[7:] == (method, sign)])
    print()
    print('Floors by cell. Each all-sign cell has N=1056, each signed cell N=528.')
    print('method sign list cells min_order min_label min_position below10_order '
          'below50_label below50_position zero_label')
    for method in ('wide', 'interval'):
        for sign in (0, -1, 1):
            data = signed if sign else rows
            for site in m.BEACONS:
                cells = [v for k, v in data.items() if k[0] == 4 and k[7] == method
                         and k[1] == site and (not sign or k[8] == sign)]
                assert len(cells) == 108
                minima = [min(v[j] for v in cells) for j in (1, 4, 6)]
                failures = [sum(v[j]*d < v[0] for v in cells)
                            for j, d in ((1, 10), (4, 2), (6, 2))]
                if site == 'same':
                    failures[1] = 'NA'
                print(method, sign or 'both', site, len(cells), *minima, *failures,
                      sum(not v[4] for v in cells))
    print()
    print('First order counterexample per test, method, magnitude and error class')
    print('test sites ray true pick mag4 eta4 method r u A cut phase gap256 marks flags movement order')
    for key, (cell, r, u, a, cut, s, gap, marks, bits, v, y) in sorted(examples.items()):
        print(*cell, r, u, a, cut, s, gap, marks, bits, v, y)
    raw = ('\n'.join(audit(rows, hashes))+'\n').encode('ascii')
    print('SHA-256 of --audit with LF endings', sha256(raw).hexdigest())


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument('--audit', action='store_true', help='compare to check_order.py')
    flags.add_argument('--cells', action='store_true', help='full table by planned stratum')
    flags.add_argument('--signed', action='store_true', help='split each cell by reset sign')
    args = parser.parse_args()
    controls()
    rows, signed, hashes, obs, examples = grid()
    if args.audit:
        print('\n'.join(audit(rows, hashes)))
    elif args.cells or args.signed:
        details(signed if args.signed else rows, args.signed)
    else:
        summary(rows, signed, hashes, obs, examples)


if __name__ == '__main__':
    main()
