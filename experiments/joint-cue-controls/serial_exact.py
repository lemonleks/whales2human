"""Post hoc. Exact tails of additional controls in the m=24 example.

I and C were planned as 1,000-draw checks. Full enumeration and the
two intermediate controls are exploratory. These are individual gates,
without S, R or any other part of T-264's rule.

In the serial no-copy generator the two k subsequences share one phase
per role. Given v, the 14 relative phases of u are independent uniform
on 0..11. This is also the law of a uniform even rotation per role (I).
The two diagnostics each drop one restriction. C drops both. This
calculation applies only to the specified balanced designs.

Let x=32*(cue CV-1/4)=4*r*k+u and y=4*r*k+v. Each date has 48 rows,
mean zero and mean square 17 after any of these transformations. For
T=sum(x*y) per date, the held-date slope is sum(other T)/(289*17).
Collecting terms, the mean gain is rank() divided by
7*48*289**2*17*32**2 < 10**12. The 1e-12 tie rule is integer equality.
"""
from collections import Counter
from itertools import product
from math import comb, prod

import numpy as np


def rank(s, z):
    """s = sum of date cross products T, z = sum of T squared."""
    return 338*s*s - 626*z


def scores(roll, together):
    # Circular distance j mismatches 2j positions in one 12-row class.
    # Under shuffling, j positives traded for negatives also mismatch 2j.
    # Each mismatch lowers T from its maximum 816 by 2 per affected class.
    counts = [1, 2, 2, 2, 2, 2, 1] if roll else [comb(6, j)**2 for j in range(7)]
    daily = Counter()
    groups = 2 if together else 4
    for js in product(range(7), repeat=groups):
        daily[816 - (8 if together else 4)*sum(js)] += prod(counts[j] for j in js)
    states = {(0, 0): 1}
    for _ in range(7):
        nxt = Counter()
        for (s, z), w in states.items():
            for t, a in daily.items():
                nxt[s+t, z+t*t] += w*a
        states = nxt
    out = Counter()
    for (s, z), w in states.items():
        out[rank(s, z)] += w
    assert sum(out.values()) == (12 if roll else comb(12, 6))**(7*groups)
    return out


def passing(dist):
    # Closed upper tail <= 1/420. Include the full mass of each tie.
    total, cumulative, good = sum(dist.values()), 0, set()
    for g in sorted(dist, reverse=True):
        cumulative += dist[g]
        if cumulative*420 > total:
            break
        good.add(g)
    return good


def original_world(i):
    rng = np.random.default_rng(341226+i)
    u, v = rng.integers(12, size=(2, 7, 2))
    h = abs(u-v)
    t = 816-8*np.minimum(h, 12-h).sum(axis=1)
    return int(rank(t.sum(), (t*t).sum()))


if __name__ == '__main__':
    serial = scores(True, True)
    observed = [original_world(i) for i in range(500)]
    print('Control: exact serial null rate, passes in 500 serial null worlds, full copy')
    for name, roll, together in [('I', True, True), ('Separate rolls', True, False),
                                  ('Paired shuffle', False, True), ('C', False, False)]:
        dist = serial if name == 'I' else scores(roll, together)
        assert serial.keys() <= dist.keys() and max(dist) == max(serial)
        good = passing(dist)
        rate = sum(serial[g] for g in good) / sum(serial.values())
        print(name, f'{rate:.10f}', sum(g in good for g in observed), max(serial) in good)
        if name == 'C':  # Also C's exact size with ordinary independent cells.
            print('C on ordinary null', f'{sum(dist[g] for g in good)/sum(dist.values()):.10f}')
