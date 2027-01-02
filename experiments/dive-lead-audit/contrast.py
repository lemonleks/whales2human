"""Date effects are exact rational numbers. The event, tag and date are distinct."""
from fractions import Fraction
from statistics import mean


def groups(rows):
    return {d: [r for r in rows if r.anchor.date == d] for d in sorted({r.anchor.date for r in rows})}


def correct(rows, rule, lag):
    return sum(getattr(r, rule)[lag] == r.away for r in rows)


def paired(rows, rule='speed'):
    by_day = groups(rows)
    return {d: Fraction(correct(g, rule, 0) - correct(g, rule, 30), len(g))
            for d, g in by_day.items()}


def totals(rows, rule):
    return (len(rows), sum(r.away for r in rows), sum(r.fast == r.away for r in rows),
            correct(rows, rule, 0), correct(rows, rule, 30))


def describe(rows, rule='speed'):
    print(rule, 'date | n | away | sound | current | earlier | loss')
    grouped = groups(rows)
    for d, g in grouped.items():
        print(d, *totals(g, rule), paired(g, rule)[d])
    print('pooled', *totals(rows, rule))
    for i, label in enumerate(('away', 'tempo', 'current', 'earlier'), start=1):
        fraction = mean(Fraction(totals(g, rule)[i], len(g)) for g in grouped.values())
        print('date mean', label, f'{float(fraction):.6f}')
        if label == 'away':
            print('date mean return', f'{float(1 - fraction):.6f}')
    print('date loss', mean(paired(rows, rule).values()))
    for lag in (0, 30):
        misses = [r.anchor.row for r in rows if getattr(r, rule)[lag] != r.away]
        print('lag', lag, 'misses', sorted(misses))
    print('tempo misses', sorted(r.anchor.row for r in rows if r.fast != r.away))
