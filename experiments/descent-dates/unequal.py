"""Exact unequal-support audit and independent recount. See unequal-plan.md."""
import csv
import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, lcm
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

LAYOUTS = {'balanced': (4,) * 10, 'unequal': (1,) * 5 + (7,) * 5}


def propagate(sizes, fast):
    """Integer weights with daily fractions on a common denominator."""
    scale = lcm(*sizes)
    states = {(0, 0, 0, 0): 1}
    few = {0: 1}
    for size in sizes:
        gap_mass, start_mass = Counter(), Counter()
        for (gap, starts), weight in audit.day(size, fast, 'independent').items():
            gap_mass[gap] += weight
            start_mass[starts] += weight
        new, low = Counter(), Counter()
        for (wins, losses, scaled, raw), count in states.items():
            for gap, weight in gap_mass.items():
                key = (wins + (gap > 0), losses + (gap < 0),
                       scaled + gap * (scale // size), raw + gap)
                new[key] += count * weight
        for n, count in few.items():
            for starts, weight in start_mass.items():
                if n + starts < 3:
                    low[n + starts] += count * weight
        states, few = new, low
    assert sum(states.values()) == 100 ** sum(sizes)
    assert len(sizes) >= 3 and sum(sizes) >= 10
    # In these designs either pass requires at least five winning dates.
    original = sign = day_only = pair_only = 0
    for (wins, losses, scaled, raw), count in states.items():
        by_day = 10 * scaled >= scale * len(sizes)
        by_pair = 10 * raw >= sum(sizes)
        if wins == len(sizes) and by_day:
            original += count
        if audit.sign_pass(wins, losses):
            assert wins >= 5
            sign += count * by_day
            day_only += count * (by_day and not by_pair)
            pair_only += count * (by_pair and not by_day)
    return original, sign, day_only, pair_only, sum(few.values())


def binomial(n, k, tenths):
    return comb(n, k) * tenths**k * (10 - tenths)**(n - k)


@lru_cache(None)
def block(size, dates, fast):
    """Enumerate all multisets of daily gaps with their order multiplicities."""
    daily = Counter()
    for a, b in product(range(size + 1), repeat=2):
        daily[a-b] += binomial(size, a, fast) * binomial(size, b, 1)
    groups = Counter()
    for gaps in combinations_with_replacement(sorted(daily), dates):
        weight = factorial(dates)
        for gap, repeats in Counter(gaps).items():
            weight = weight // factorial(repeats) * daily[gap]**repeats
        groups[sum(g > 0 for g in gaps), gaps.count(0), sum(gaps)] += weight
    assert sum(groups.values()) == 100 ** (dates * size)
    return groups


@lru_cache(None)
def sign_tail_ok(n, wins):
    favorable = sum(sum(bits) >= wins for bits in product((0, 1), repeat=n))
    return favorable * 20 <= 2**n


def recount(sizes, fast):
    """Cross-check by grouping days. Only the two frozen layouts are used."""
    from fractions import Fraction
    total_pairs = sum(sizes)
    low = sum(binomial(total_pairs, f, fast) * binomial(total_pairs, s, 1)
              for f in range(3) for s in range(3 - f))
    blocks = Counter(sizes)
    groups = [block(m, n, fast).items() for m, n in blocks.items()]
    counts = [0, 0, 0, 0]
    for combination in product(*groups):
        wins = sum(key[0] for key, weight in combination)
        nonzero = len(sizes) - sum(key[1] for key, weight in combination)
        if not sign_tail_ok(nonzero, wins):
            assert wins < len(sizes)
            continue
        mass, raw, day_sum = 1, 0, Fraction(0)
        for size, ((_, _, gap), weight) in zip(blocks, combination):
            mass *= weight
            raw += gap
            day_sum += Fraction(gap, size)
        day_ok = day_sum / len(sizes) >= Fraction(1, 10)
        pair_ok = Fraction(raw, total_pairs) >= Fraction(1, 10)
        if day_ok:
            counts[0] += mass * (wins == len(sizes))
            counts[1] += mass
        if day_ok != pair_ok:
            counts[2 if day_ok else 3] += mass
    return (*counts, low)


def main():
    with Path(__file__).with_name('results.csv').open(encoding='utf-8') as f:
        baseline = {(int(r['dates']), r['fast_risk']): r for r in csv.DictReader(f)
                    if r['model'] == 'independent' and r['pairs_per_date'] == '4'}
    writer = csv.writer(sys.stdout, lineterminator='\n')
    fields = ['original_pass', 'sign_pass', 'inconclusive', 'original_retire', 'sign_retire']
    writer.writerow(['layout', 'dates', 'pairs', 'fast_risk', 'slow_risk', *fields,
                     'sign_day_only', 'sign_pair_only'])
    for fast in (1, 2, 3):
        for d in (10, 9):
            for label, layout in LAYOUTS.items():
                sizes = layout[:d]
                result = propagate(sizes, fast)
                assert result == recount(sizes, fast)
                old, sign, day_only, pair_only, low = result
                total = 100 ** sum(sizes)
                values = (old, sign, low, total-low-old, total-low-sign, day_only, pair_only)
                assert min(values) >= 0 and day_only <= sign and pair_only <= total-low-sign
                rates = [format(v / total, '.12g') for v in values]
                if label == 'balanced':
                    assert day_only == pair_only == 0
                    row = baseline[d, str(fast/10)]
                    assert rates[:5] == [row[k] for k in fields]
                writer.writerow([label, d, sum(sizes), fast/10, 0.1, *rates])


if __name__ == '__main__':
    main()
