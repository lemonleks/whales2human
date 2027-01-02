"""Synthetic T-5119 follow-up. Run with assertions. See residuals-plan.md."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import acos, degrees
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import midpoint as m

NEAR = m.BEACONS["near"]
RHO, J = m.SEG_RHO, m.SEG_J
SIGN = (0, 1, -1, 1)


def residual_set():
    site, other = NEAR
    keys = {(marks, v, m.pick_bits(other, *t[4:]))
            for _, marks, readings, t in m.twin_grid(other, True) for _, v in readings}
    counts = defaultdict(Counter)
    groups = defaultdict(list)
    for arm, r, u, step, cut in m.schedules(-1, 1024, J, 64):
        if arm != 'reset':
            continue
        for i in range(-2, 2):
            s = F(16*i+3, 64)
            key = s, r, step, cut
            marks = m.observed(*site, s, 34, r, step, cut, 4, 3)
            bits = m.pick_bits(site, cut, 3, 4)
            alt = m.logged_witness(other, marks, bits)
            p = s-step*(cut <= 0)
            readings = [(n, 960*(p+n*m.E+u*(34+n*m.E/m.RATE)+step*(n*m.E >= cut)))
                        for n in (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536)]
            (orders, k, pos), stats, _ = m.log_score(
                marks, NEAR, bits, 'trust', (-1440, 1440), 0, int(960*p),
                int(960*(p+step)), readings, 0)
            assert not any(stats[i] for i in (2, 4, 6, 7, 9))
            for (n, tick), order in zip(readings, orders):
                v = tick/960
                assert (marks, v, bits) not in keys
                if alt:
                    z, a, c = alt
                    assert k is None and pos is None
                    assert z+(v-z)+a*((v-z >= c)-(0 >= c)) == v
                tag = 'K' if alt else 'called' if k is not None else 'residual'
                counts[tag].update(N=1, D=abs(order), S=int(k is not None),
                                   P=int(pos is not None))
                groups[key].append((tag, marks, bits, v, order))
    assert len(groups) == 48
    assert all(len(g) == 22 and len({row[:3] for row in g}) == 1 for g in groups.values())
    assert [counts[t]['N'] for t in ('K', 'called', 'residual')] == [638, 352, 66]
    assert sum(row['D'] for row in counts.values()) == 436
    for tag, c in sorted(counts.items()):
        print('GROUP', tag, c['N'], c['D'], c['S'], c['P'])
    vectors = set()
    for k, rows in sorted(groups.items()):
        tag, marks, bits, _, _ = rows[0]
        if tag == 'residual':
            vectors.add((marks, bits))
            print('RESIDUAL', *k, marks, bits, sum(abs(row[4]) for row in rows))
    print('VECTORS', len(vectors))
    return groups


@cache
def delay_box(site, x, scale=10**9):
    if not x:
        return F(0), F(0)
    lo, hi = -700*scale, 700*scale
    while hi-lo > 1:
        j = (lo+hi)//2
        if m.reached(*site, x, F(j, scale)):
            lo = j
        else:
            hi = j
    assert m.reached(*site, x, F(lo, scale))
    assert not m.reached(*site, x, F(hi, scale))
    return F(lo, scale), F(hi, scale)


@cache
def rate_box(site, marks, bits, bad, mode, scale=10**9):
    # Necessary conditions only. Relax cut, movement and upper rounding edges.
    # Lower and upper bounds on the phase at flag b are affine in r.
    # For separate rates allow channel-wise extrema. Propagation remains
    # monotone for any admissible rate, including during a displaced pick.
    low, high = [], []
    for i, (x, k, b) in enumerate(zip(m.LINE, marks, bits)):
        l, h = delay_box(site, x, scale)
        pad = 4 if i == bad else 0
        l, h = l-pad, h+pad
        for target, t, side in ((low, h, -1), (high, l, 1)):
            c = k+F(side, 2)-t
            elapsed = 34+t/m.RATE
            slope = -SIGN[i]*elapsed if mode == 'coupled' else F(0)
            if i and mode == 'separate':
                c += side*RHO*elapsed
            target.append((b, c, slope))
    left, right = -RHO, RHO
    for b, c, g in low:
        for d, f, h in high:
            # Different groups may be separated by at most J.
            a, y = g-h, f-c+J*(b != d)
            if a > 0:
                right = min(right, y/a)
            elif a < 0:
                left = max(left, y/a)
            elif y < 0:
                return None
    return (left, right) if left <= right else None


def forward(site, marks, bits, rates, phase, step, cut, shifts, scale):
    assert rates[0] == 0 and max(map(abs, rates)) <= RHO and abs(step) <= J
    assert sum(bool(e) for e in shifts) <= 1 and max(map(abs, shifts)) <= 4
    margins = []
    for x, k, b, r, e in zip(m.LINE, marks, bits, rates, shifts):
        assert m.reached(*site, x, cut-e) == b
        origin = phase+step*(b-int(cut <= 0))+34*r
        slope = 1+r/m.RATE
        lower = (k-F(1, 2)-origin)/slope-e
        assert m.reached(*site, x, lower)
        assert not m.reached(*site, x, lower+1/slope)
        l, h = delay_box(site, x, scale)
        margins.append(min(origin+slope*(l+e)-k+F(1, 2),
                           k+F(1, 2)-origin-slope*(h+e)))
    return min(margins)


def continuous(groups):
    totals = Counter()
    for (s, r, a, c), rows in groups.items():
        tag, marks, bits = rows[0][:3]
        rates = tuple(z*r for z in SIGN)
        forward(NEAR[0], marks, bits, rates, s, a, c, (0, 0, 0, 4), 10**9)
        for mode in ('coupled', 'separate'):
            box = rate_box(NEAR[0], marks, bits, 3, mode)
            assert box and box[0] <= r <= box[1]
        far = m.BEACONS['far'][1]
        assert not any(rate_box(far, marks, bits, j, 'separate') for j in range(4))
        if tag == 'K':
            assert any(rate_box(NEAR[1], marks, bits, j, 'zero') for j in range(4))
        if tag != 'residual':
            continue
        assert marks == (0, 80, 250, 341) and bits == (0, 1, 1, 1)
        for scale in (10**6, 10**9):
            for mode in ('zero', 'coupled', 'separate'):
                possible = [j for j in range(4)
                            if rate_box(NEAR[1], marks, bits, j, mode, scale)]
                assert possible == ([3] if mode == 'separate' else [])
            # Constructive interior witness found after identifying the residual.
            z = F(-499, 1000)
            margin = forward(NEAR[1], marks, bits, (0, -RHO, 0, 0),
                             z, -J, 45, (0, 0, 0, 3), scale)
            assert margin > 0
        for _, _, _, v, order in rows:
            # Movement drift zero. Both the movement and reference precede 45.
            gap = v-z
            assert abs(gap) < 16 and gap < 45 and v == z+gap
            assert not order or gap*order > m.E
            totals.update(N=1, D=abs(order))
    print('CONTINUOUS', totals['N'], totals['D'], 'inner margin >', '%.8f' % (float(margin)-1e-8))


@cache
def fit(marks, sites, bits, rule):
    if None in marks:
        return ()
    if rule == 'hidden':
        # Only the existence of the log is known. No use of its content.
        return tuple(p for tags in product((0, 1), repeat=4)
                     for p in m.phase_pairs(marks, sites, tags, (-1440, 1440)))
    return m.log_fit(marks, sites, bits, 'trust' if rule == 'log' else 'base')


def evaluate(sites, true, marks, bits, rule, p, q, readings):
    flags = bits if rule == 'log' else ()
    cells = fit(marks, sites, flags, rule)
    masks = 0
    for j in range(4):
        assert not fit(marks[:j]+(None,)+marks[j+1:], sites, flags, rule)
        masks += len(readings)
    guard = m.SEG_GUARD
    if rule == 'base':
        p = q = (p+q)//2
        guard += 720
    kept = abs(q-p) <= 1440 and any(k == true and l <= p <= h and a <= q <= b
                                   for k, l, h, a, b in cells)
    pieces = [(k, min(l, a), max(h, b)) for k, l, h, a, b in cells]
    _, label, pos = m.beacon_decision(pieces, sites, None, guard)
    order = [0]*len(readings)
    if cells:
        left = min(c[1] for c in pieces)-guard
        right = max(c[2] for c in pieces)+guard
        order = [int(v > right)-int(v < left) for n, v in readings]
    n = len(order)
    mistakes = sum(bool(y) and y*g <= 1 for y, (g, _) in zip(order, readings))
    excluded = 2-len({c[0] for c in cells})
    counts = (n, sum(map(abs, order)), mistakes, n*(label is not None),
              n*(label not in (None, true)), n*(pos is not None),
              n*(pos not in (None, sites[true])), n*(not kept),
              n*excluded, n*(not cells), masks)
    return (order, label, pos), counts, excluded


def grid(test):
    rows = defaultdict(lambda: [0]*12)
    rules = ('base', 'hidden', 'log') if test == 3 else ('log',)
    losses = defaultdict(lambda: [0]*3)
    for name, pair in m.BEACONS.items():
        width = degrees(abs(acos(pair[0][1])-acos(pair[1][1])))
        for sign, true in product((-1, 1), (0, 1)):
            sites = tuple((R, sign*q) for R, q in pair)
            data = m.log_grid(sites[true], 2) if test == 3 else stress(sites[true])
            for pick, marks, bits, _, p, q, readings in data:
                earlier = {}
                for rule in rules:
                    calls, stats, excluded = evaluate(sites, true, marks, bits, rule, p, q, readings)
                    if test == 3 or pick in ('direct', 'early3', 'late3'):
                        assert not any(stats[i] for i in (2, 4, 6, 7, 9))
                        if name == 'same':
                            assert calls[1] is None and calls[2] == sites[true]
                    row = rows[name, sign, true, pick, rule]
                    for j, x in enumerate(stats):
                        row[j] += x
                    if excluded == 0:
                        row[-1] = max(row[-1], width)
                    for old, prev in earlier.items():
                        miss = losses[old, rule]
                        miss[0] += sum(bool(a) and a != b for a, b in zip(prev[0], calls[0]))
                        for j in (1, 2):
                            miss[j] += stats[0]*(prev[j] is not None and prev[j] != calls[j])
                    earlier[rule] = calls
    assert len(rows) == (324 if test == 3 else 72)
    for key, row in sorted(rows.items()):
        assert row[0] == 1056 and row[10] == 4224
        print('GRID', test, *key, *row)
    for key, row in sorted(losses.items()):
        print('LOST_CALLS', *key, *row)


@cache
def stress_marks(site, s, r, a, cut, shifts):
    # Share phase, clock rates and cut. Evaluate each pick at its own offset.
    marks = tuple(m.segment_readings(site, s, r, a, cut, e, j)[j]
                  for j, e in enumerate(shifts))
    bits = tuple(int(m.reached(*site, x, cut-e)) for x, e in zip(m.LINE, shifts))
    return marks, bits


def stress(site):
    shifts = {'direct': (0, 0, 0, 0), 'late3': (0, 0, 0, 4),
              'early3': (0, 0, 0, -4), 'echo8': (0, 0, 0, 8),
              'double': (0, 0, 4, 4), 'step': (0, 0, 0, 0)}
    for arm, r, u, step, cut in m.schedules(-1, 1024, J, 64):
        if arm != 'reset':
            continue
        for i in range(-2, 2):
            s = F(16*i+13, 64)
            for pick, delta in shifts.items():
                a = step*F(3, 2) if pick == 'step' else step
                marks, bits = stress_marks(site, s, r, a, cut, delta)
                p = s-a*(cut <= 0)
                readings = [(n, 960*(p+n*m.E+u*(34+n*m.E/m.RATE)+a*(n*m.E >= cut)))
                            for n in (0, -1, 1, -64, 64, -384, 384, -896, 896, -1536, 1536)]
                yield pick, marks, bits, None, int(960*p), int(960*(p+a)), readings


if __name__ == "__main__":
    continuous(residual_set())
    grid(3)
    grid(4)
