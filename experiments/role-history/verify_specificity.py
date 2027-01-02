"""Rebuild paired histories with rational times and expand weighted rows."""

from collections import Counter
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import overlap
import specificity


def exact(view, train):
    own, group, last_role, recent, target = view
    b = own[0][3]
    assert b != last_role
    last = group + [r for r in group if r[3] == last_role]
    others = group + [r for r in group if r[3] != b]

    def distribution(seq):
        categories = [r[4] for r in seq]
        return [F(categories.count(y), len(seq)) for y in range(4, 9)]

    plain, latest, any_other = map(distribution, (group, last, others))
    multiple = len({r[3] for r in group if r[3] != b}) >= 2
    unequal = latest != any_other
    rich = len({r[4] for r in group}) >= 2
    i = target - 4
    changed = latest[i] != any_other[i]
    mass = 4 * F(1 + train.count(target), 5 + len(train))
    mass += sum(r[4] == target for r in own)
    bonus = 2 if recent else F(1, 2)
    mass += bonus * (own[0][4] == target)
    own_prob = mass / (4 + len(own) + bonus)
    p = 9 * own_prob + latest[i]
    gains = [math.log2(p / (9 * own_prob + q[i])) for q in (plain, any_other)]
    return (multiple, unequal, changed), rich, gains


def main(source, links):
    obs = overlap.primary(source, links)
    panel, ids = check.construct(source, links)
    scores = list(specificity.paired(obs))
    summaries = [Counter(), Counter()]
    common = 0
    for (day, views), raw, lines, result in zip(obs, panel, ids, scores, strict=True):
        assert raw[0] == day == result[0]
        assert tuple(v[0] for v in views) == lines
        flags = []
        for k, view in enumerate(views):
            train = [r[k+1][-1] for r in panel if (day == "119") != (r[0] == "119")]
            mask, rich, gains = exact(raw[k+1], train)
            assert mask == overlap.flags(view)
            np.testing.assert_allclose(gains, result[2][k], atol=1e-14, rtol=0)
            flags.append(mask[1])
            if mask[0]:
                summaries[k]["multiple"] += 1
                if not mask[1]:
                    summaries[k]["unchanged diverse" if rich else "unchanged one bin"] += 1
        assert result[1] == all(flags)
        common += int(all(flags))
    print(len(obs), "line pairs, 246 exact mask checks, 492 log ratios, common", common)
    for k, summary in enumerate(summaries):
        print("ab"[k], sorted(summary.items()))


def toy():
    # One alternative forces equality. With two, a constant category also does.
    b = 1
    roles = np.array([1, 2] * 5)
    bins = np.array([0, 4] * 5)
    assert not overlap.contrast(b, bins, roles).any()
    roles[-1] = 3
    assert not overlap.contrast(b, np.zeros(10, int), roles).any()
    # With real contrast an unobserved category still has no change.
    assert overlap.contrast(b, bins, roles).tolist() == [True, False, False, False, True]


if __name__ == "__main__":
    toy()
    main(*sys.argv[1:])
