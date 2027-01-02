"""T-1774: common cap on total travel from one minute start to the next."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extrema as ex


def terms(row):
    for j, sign in ((row.high, 1), (row.low, -1)):
        yield j, sign
        yield j - 3, -sign


def direct(rows, tracks, lengths, switched):
    """Regrade each three-minute path before averaging, without coefficients."""
    sums = Counter()
    counts = Counter()
    for r in rows:
        z = tracks[r.tag].z
        for start, sign in terms(r):
            distance = 0
            for i in range(start, start + 3):
                short, extra, _ = lengths[r.tag, i]
                distance += short + (extra if (r.tag, i) in switched else 0)
            sums[r.group] += sign * (distance - abs(z[start+3] - z[start])) / 2
        counts[r.group] += 1
    return sum(sums[g] / counts[g] for g in counts) / len(counts)


def panel(label, rows, tracks, lengths, strict):
    counts = Counter(r.group for r in rows)
    weights = Counter()
    for r in rows:
        for start, sign in terms(r):
            for i in range(start, start + 3):
                weights[r.tag, i] += Fraction(sign, 2 * len(counts) * counts[r.group])
    floor = max(lengths[k][0] for k in weights)
    base = direct(rows, tracks, lengths, set())
    assert abs(base) > 1e-9
    options = {}
    for k, weight in weights.items():
        short, extra, inside = lengths[k]
        if weight and extra and (inside or not strict):
            options[k] = short + extra
    for cap in sorted({floor} | {v for v in options.values() if v > floor}):
        bounds = []
        for direction in (-1, 1):
            chosen = {k for k, cost in options.items()
                      if cost <= cap and weights[k] * direction > 0}
            value = base + sum(float(weights[k]) * lengths[k][1] for k in chosen)
            assert abs(value - direct(rows, tracks, lengths, chosen)) < 1e-9
            bounds.append(value)
            if direction * base < 0:
                witness = chosen
        if cap == floor:
            low, high = bounds
        if bounds[0] <= 1e-9 and bounds[1] >= -1e-9:
            adverse = bounds[0 if base > 0 else 1]
            result = f'{cap:.3f} {adverse:.3f} {len(witness)}'
            if label == 'shared':
                print('shared longer rows', sorted(i for _, i in witness))
            break
    else:
        result = 'none'
    print(label, len(rows), len(weights), f'{floor:.3f} {base:.3f} {low:.3f} {high:.3f}', result)


def enumerate_shared(r, tracks, lengths):
    # Independent of terms and weights: current, shared, final periods.
    assert (r.high, r.low) == (304, 307)
    z = tracks[r.tag].z
    choices = []
    for i in range(301, 310):
        s, delta, _ = lengths[r.tag, i]
        choices.append((s, s + delta))
    cases = []
    for path in product(*choices):
        a, b, c = [(sum(path[j:j+3]) - abs(z[304+j] - z[301+j])) / 2
                   for j in (0, 3, 6)]
        cases.append((max(path), 2*b - a - c))
    floor = min(cost for cost, _ in cases)
    first = min(cost for cost, score in cases if score <= 1e-9)
    print('199c enumeration', len(cases), 'floor minimum, first crossing',
          f'{min(score for cost, score in cases if cost <= floor):.3f} {first:.3f}')


def main(clicks, archive):
    tracks = ex.tr.load(clicks, archive)
    rows = list(ex.matches(tracks))
    before = [r for r in rows if r.before]
    assert (len(rows), len(before)) == (30, 27)
    lengths = ex.travel(archive, tracks, rows)
    shared, = [r for r in rows if r.tag == 'sw05_199c']
    enumerate_shared(shared, tracks, lengths)
    panels = [('all', rows), ('before', before), ('shared', [shared]),
              ('without_shared', [r for r in rows if r != shared])]
    for group in sorted({r.group for r in rows}):
        panels.append(('omit_' + group, [r for r in rows if r.group != group]))
    for strict in (False, True):
        print('interior only', strict)
        print('panel pairs minutes C short low high first_cap adverse switches')
        for label, sample in panels:
            panel(label, sample, tracks, lengths, strict)


if __name__ == '__main__':
    main(*sys.argv[1:])
