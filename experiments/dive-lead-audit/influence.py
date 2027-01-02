"""Exact whole-date sensitivity and one-date deletion under the frozen tolerance."""
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrast


def flip(effects):
    values = tuple(effects)
    target = sum(values)
    tail = sum(sum(a * b for a, b in zip(signs, values)) >= target
               for signs in product((-1, 1), repeat=len(values)))
    return tail, 2 ** len(values)


def evaluate(rows, rule='speed', verbose=False):
    effects = contrast.paired(rows, rule)
    if len(effects) < 5 or len({r.away for r in rows}) < 2:
        return 'insufficient'
    observed = mean(effects.values())
    deleted = {d: mean(a for day, a in effects.items() if day != d) for d in effects}
    pool = [observed, *deleted.values()]
    if verbose:
        print('exact date flip tail, total', *flip(effects.values()))
        for omitted, loss in deleted.items():
            print('without', omitted, loss, f'{float(loss):+.6f}')
    if min(pool) > Fraction(1, 20):
        return 'degraded'
    return 'preserved' if max(pool) <= Fraction(1, 20) else 'unresolved'


if __name__ == '__main__':
    from votes import paths, panel
    data = Path(sys.argv[1])
    cohort = paths(data, panel.inventory(data))[0][0]
    contrast.describe(cohort)
    print(evaluate(cohort, verbose=True))
