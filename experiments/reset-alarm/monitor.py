"""Sections 2 and 3 of T-5391. All inputs are integer eighths of a sample."""
from collections import Counter
from functools import cache
from itertools import combinations, product


LIMIT = 12  # 1.5 samples
STEPS = (0,) + tuple(sign * x for x in range(10, 21, 2) for sign in (-1, 1))
MASKS = ('123', '23', '13', '12', '1', '2', '3')


def classify(parts):
    """Keep disconnected components and singleton boundary points."""
    if not parts:
        return 'defer'
    if all(-LIMIT <= a <= b <= LIMIT for a, b in parts):
        return 'clear'
    if all(b < -LIMIT or a > LIMIT for a, b in parts):
        return 'alarm'
    return 'defer'


def feasible(values, radius):
    intervals = [(v-radius, v+radius) for v in values]
    if len(values) < 2:
        return []
    if len(values) == 2:
        return intervals
    assert len(values) == 3
    return [(max(a, c), min(b, d)) for (a, b), (c, d) in combinations(intervals, 2)
            if max(a, c) <= min(b, d)]


def partition(values, radius, required, parts):
    """Recount by votes at every endpoint and open-cell midpoint in 1/16 units."""
    edges = {-2*LIMIT, 2*LIMIT}
    for v in values:
        edges.update((2*(v-radius), 2*(v+radius)))
    cuts = sorted(edges)
    points = edges | {(a+b)//2 for a, b in zip(cuts, cuts[1:])}
    represented = {x for x in points
                   if sum(abs(x-2*v) <= 2*radius for v in values) >= required}
    assert represented == {x for x in points if any(2*a <= x <= 2*b for a, b in parts)}
    seen = {abs(x) <= 2*LIMIT for x in represented}
    return 'clear' if seen == {True} else 'alarm' if seen == {False} else 'defer'


def single(w, radius):
    if w is None:
        return 'defer'
    return classify([(w-radius, w+radius)])


@cache
def decisions(values):
    """One of the original three instruments may report an arbitrary value."""
    parts = feasible(values, 2)
    vote = classify(parts)
    if len(values) < 2:
        assert vote == 'defer'
    else:
        assert vote == partition(values, 2, len(values)-1, parts)
    median = 'defer'
    if len(values) == 3:
        mid = sorted(values)[1]
        median = single(mid, 2)
        other = sum(values) - min(values) - max(values)
        assert median == partition((other,), 2, 1, [(mid-2, mid+2)])
        assert all(mid-2 <= lo <= hi <= mid+2 for lo, hi in parts)
        if parts and median != 'defer':
            assert vote == median
    return vote, median


def tally(tag, rows):
    """Each row is a constructed trial, including repeated readings."""
    counts = Counter()
    for step, decision in rows:
        counts[abs(step) > LIMIT, decision] += 1
        if abs(step) == 18:
            counts['target'] += 1
            counts['hit'] += decision == 'alarm'
    clear, fa, left = (counts[False, k] for k in ('clear', 'alarm', 'defer'))
    hit, fc, right = (counts[True, k] for k in ('alarm', 'clear', 'defer'))
    n = clear + fa + left + hit + fc + right
    text = (f'{tag:22s} {n:5} {clear:5} {fa:4} {left:4} {hit:5} {fc:4} {right:4}'
            f' {left+right:5} {counts["hit"]}/{counts["target"]}')
    return text, fa, fc, counts['target'] - counts['hit']


def trials(fault):
    for step, pivot in product(STEPS, range(3)):
        if fault == 'one':
            for x, y, bad in product((-2, 0, 2), (-2, 0, 2),
                                     (0, step, -step, step-8, step+8)):
                readings = [step+x, step+y]
                readings.insert(pivot, bad)
                yield step, readings
        else:
            readings = [fault] * 3
            readings[pivot] = step
            yield step, readings


def report():
    if not __debug__:
        raise RuntimeError('Assertions required')
    header = ('method                 total clear   FA   D0 alarm   FC   D1 defer'
              ' hits/total(|A|=2.25)')
    lines = [
        '2. One timely independent reading. Radius in eighths of a sample.',
        'clear and alarm count correct decisions only. FA and FC are false alarms and',
        'false clearances. D0 and D1 are deferrals within and beyond the bound.',
        'The point rule alarms above 1.5 in magnitude and clears otherwise.',
        header,
    ]
    assert single(None, 2) == 'defer'
    for d in (1, 2, 3, 4):
        certified, point = [], []
        for a, err in product(STEPS, (-d, 0, d)):
            w = a+err
            answer = single(w, d)
            assert answer == partition((w,), d, 1, [(w-d, w+d)])
            certified.append((a, answer))
            point.append((a, 'alarm' if abs(w) > LIMIT else 'clear'))
        text, fa, fc, missed = tally(f'interval d={d}/8', certified)
        assert fa == fc == 0 and (missed == 0) == (d < 3)
        lines += [text, tally(f'point    d={d}/8', point)[0]]
    # For |A| = 2.25 and any |error| <= d, |w| - d >= 2.25 - 2*d.
    # An alarm is guaranteed exactly when the two possible reading ranges
    # do not touch. For d >= 3/8 the same ambiguous reading remains possible.
    for sign in (-1, 1):
        w = sign*15
        assert abs(w-sign*12) == abs(w-sign*18) == 3
        assert single(w, 3) == 'defer'
        lines.append(f'd=3/8, w={w/8:g}, I=[{(w-3)/8:g},{(w+3)/8:g}]'
                     f' contains both {sign*1.5:g} and {sign*2.25:g} => defer')
    lines += [
        '',
        '3. Three instruments. Each digit names a timely report. Radius 1/4.',
        'one = one arbitrary report. two=0 and two=3 set two bad readings to 0 and',
        '3 samples respectively. Repeated inputs count each time by design.',
        header,
    ]
    # A singleton feasible set, a disconnected union, inconsistent and absent data.
    assert feasible((10, 14, 30), 2) == [(12, 12)]
    assert decisions((10, 14, 30))[0] == 'clear'
    assert feasible((7, 11, 15), 2) == [(9, 9), (13, 13)]
    assert decisions((7, 11, 15))[0] == 'defer'
    assert decisions((-16, 16))[0] == 'alarm'
    assert decisions((-16, 0, 16))[0] == decisions(())[0] == 'defer'
    paired = []
    for fault, label in (('one', 'one'), (0, 'two=0'), (24, 'two=3')):
        for mask in MASKS:
            vote, median = [], []
            for a, all_values in trials(fault):
                values = tuple(all_values[int(i)-1] for i in mask)
                x, y = decisions(values)
                vote.append((a, x))
                median.append((a, y))
            for method, data in (('union', vote), ('median', median)):
                text, fa, fc, missed = tally(f'{label} {mask} {method}', data)
                lines.append(text)
                if fault == 'one':
                    assert fa == fc == 0 and (len(mask) < 3 or missed == 0)
                elif mask == '123':
                    assert (fa, fc) == ((0, 24) if fault == 0 else (15, 0))
            if fault == 'one':
                pairs = Counter((x != 'defer', y != 'defer')
                                for (_, x), (_, y) in zip(vote, median, strict=True))
                assert pairs[False, True] == 0 and len(vote) == 1755
                paired.append(f'{mask:3s} {pairs[True, True]:5} {pairs[True, False]:10}'
                              f' {pairs[False, True]:11} {pairs[False, False]:7}')
    lines += ['', 'One arbitrary report. Matched decisive calls per 1755 trials.',
              'IDs  both union-only median-only neither', *paired]
    return '\n'.join(lines)


if __name__ == '__main__':
    print(report())
