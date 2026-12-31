"""Exact synthetic counterexample. See sign-null-plan.md."""
from fractions import Fraction
from itertools import product
from math import comb

DATES = 10
PAIRS = 4
CASES = (
    ('symmetric zero mean', Fraction(1, 2), 1),
    ('asymmetric zero mean', Fraction(4, 5), 4),
    ('asymmetric negative mean', Fraction(3, 4), 4),
)


def binomial_count(probability, negative_starts):
    original = sign = inconclusive = Fraction(0)
    for wins in range(DATES + 1):
        losses = DATES - wins
        mass = comb(DATES, wins) * probability**wins * (1 - probability)**losses
        if DATES < 3 or DATES * PAIRS < 10 or wins + losses * negative_starts < 3:
            inconclusive += mass
            continue
        if 10 * (wins - losses * negative_starts) < DATES * PAIRS:
            continue
        if wins == DATES:
            original += mass
        if 20 * sum(comb(DATES, k) for k in range(wins, DATES + 1)) <= 2**DATES:
            sign += mass
    return original, sign, inconclusive


def exhaustive_count(probability, negative_starts):
    """Enumerate day vectors directly from two patterns of paired starts."""
    positive = ((1, 0), (0, 0), (0, 0), (0, 0))
    negative = ((0, 1),) * negative_starts + ((0, 0),) * (PAIRS - negative_starts)
    positive_effect = Fraction(sum(a - b for a, b in positive), len(positive))
    negative_effect = Fraction(sum(a - b for a, b in negative), len(negative))
    signed_sums = [sum(flips) for flips in product((-1, 1), repeat=DATES)]
    yes_original = yes_sign = all_mass = inconclusive = Fraction(0)
    for days in product((positive, negative), repeat=DATES):
        daily = tuple(positive_effect if pairs == positive else negative_effect for pairs in days)
        mass = Fraction(1)
        for effect in daily:
            mass *= probability if effect > 0 else 1 - probability
        all_mass += mass
        starts = sum(a + b for pairs in days for a, b in pairs)
        if len(days) < 3 or sum(map(len, days)) < 10 or starts < 3:
            inconclusive += mass
            continue
        mean = sum(daily) / len(days)
        if mean < Fraction(1, 10):
            continue
        if all(effect > 0 for effect in daily):
            yes_original += mass
        signed_total = sum(1 if effect > 0 else -1 for effect in daily)
        probability_tail = Fraction(sum(x >= signed_total for x in signed_sums), len(signed_sums))
        if probability_tail <= Fraction(1, 20):
            yes_sign += mass
    assert all_mass == 1
    return yes_original, yes_sign, inconclusive


def main():
    for label, p, negative_starts in CASES:
        mean = (p - (1 - p) * negative_starts) / PAIRS
        original, sign, inconclusive = binomial_count(p, negative_starts)
        assert exhaustive_count(p, negative_starts) == (original, sign, inconclusive)
        print(label, f'day effect mean {mean}', f'positive day probability {p}')
        for rule, passed in (('original', original), ('sign', sign)):
            retired = 1 - passed - inconclusive
            assert min(passed, inconclusive, retired) >= 0
            print(f'  {rule}: pass {passed} ({float(passed):.6%}), '
                  f'inconclusive {inconclusive}, retire {retired}')


if __name__ == '__main__':
    main()
