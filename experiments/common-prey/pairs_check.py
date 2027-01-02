"""Reconstruct direction rows via XDR. Rescore using exact grouped losses."""

from collections import Counter
from fractions import Fraction
from statistics import mean

import field_check


def reconstruct(folder, d):
    raw = field_check.sample(folder, with_starts=True)
    by_direction = {}
    for (group, a, b), rows in raw.items():
        direction = a + "/" + b
        observed = d[(d.group == group) & (d.pair == direction)]
        events = {(int(r.utc), r.history // 2, r.history % 2, int(r.dz <= 100),
                   r.cue, r.target) for r in observed.itertuples()}
        assert len(observed) == len(events) == len(rows) and events == set(rows)
        by_direction[group, direction] = Counter(row[1:] for row in rows)
    assert sum(c.total() for c in by_direction.values()) == len(d)
    return by_direction


def exact(raw, directions, threshold):
    """Use one mean per direction. Each represented block has exactly two."""
    pairs = {}
    for (i, name), c in raw.items():
        if name in directions:
            a, b = name.split("/")
            assert b + "/" + a in directions
            cells = Counter()
            for (prev, now, near, cue, target), n in c.items():
                state = (prev, now, near) if threshold else (prev, now)
                cells[state, cue, target] += n
            pairs[i, name] = cells
    blocks = Counter(i for i, name in pairs)
    assert len(pairs) == len(directions) and set(blocks.values()) == {2}
    base, split, gains = [], [], Counter()
    rows = fallback = 0
    for (held, _), cells in pairs.items():
        train = Counter()
        for (i, direction), other in pairs.items():
            if i != held:
                train.update(other)
        a = b = 0
        for (state, cue, target), n in cells.items():
            hit = [train[state, x, 1] for x in (0, 1)]
            size = [hit[x] + train[state, x, 0] for x in (0, 1)]
            u = Fraction(sum(hit) + 1, sum(size) + 2)
            v = Fraction(hit[cue] + 1, size[cue] + 2)
            if min(size) < 5:
                fallback += n
                v = u
            a += n * (target - u)**2
            b += n * (target - v)**2
            rows += n
        base.append(a / cells.total())
        split.append(b / cells.total())
        gains[held] += base[-1] - split[-1]
    u, v = mean(base), mean(split)
    return (rows, len(blocks), len(pairs), fallback,
            sum(g > 0 for g in gains.values()), float(u), float(v), float(u-v))
