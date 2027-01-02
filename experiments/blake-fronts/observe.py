"""40-second training data. From the same extraction as the three-path case."""

import bisect
import itertools
import math
import statistics as st

import gap

FS = 16000


class Pressure:
    def time(self, f):
        return f - self.first


def choose(p, hold, aperture=6.0, level=2):
    # Independent implementation. Peak order is chronological. All assignments on
    # a held interval are evaluated with centres determined in its complement.
    active = [
        f
        for f in p.frames
        if p.at[f][3] >= level and not hold[0] * FS <= p.time(f) < hold[1] * FS
    ]
    hit = math.cos(math.radians(aperture))

    def close(f, u):
        return gap.dot(p.vec[f], u) >= hit

    groups = {}
    index = 0
    while len(active) >= 12:
        pockets = [[x for x in active if close(x, p.vec[k])] for k in active]
        q = max(pockets, key=len)
        if len(q) < 12:
            break
        seed = active[pockets.index(q)]
        u = gap.unit(tuple(sum(p.vec[k][j] for k in q) for j in range(3)))
        keep = [x for x in active if close(x, u)]
        if not keep:
            active.remove(seed)
            continue
        active = [f for f in active if f not in set(keep)]
        if len(keep) >= 12 and len({p.time(x) // (10 * FS) for x in keep}) >= 3:
            groups[index] = {
                "seed": seed,
                "centre": u,
                "members": keep,
                "test": [],
                "training": [p.time(k) for k in keep],
            }
        index += 1
    for f in p.frames:
        if p.at[f][3] < level or not hold[0] * FS <= p.time(f) < hold[1] * FS:
            continue
        options = [i for i, g in groups.items() if close(f, g["centre"])]
        if len(options) == 1:
            groups[options[0]]["test"].append(f)
    return groups


def prior(a, b):
    # All times in samples relative to the minute. Predict A from B.
    exclude = lambda x: min(0.0025, max(-0.0025, x))
    shifts = sorted(x - y for x in a for y in b if abs(x - y) <= 2 * FS)
    if not shifts:
        return None
    votes = {
        k: bisect.bisect_right(shifts, k + 480) - bisect.bisect_left(shifts, k)
        for k in sorted(set(shifts))
    }
    edge = max(votes, key=votes.get)
    best = votes[edge]
    runner = max([v for k, v in votes.items() if abs(k - edge) > 1600] + [0])
    i = j = 0
    pairs = []
    while i < len(a) and j < len(b):
        d = a[i] - b[j]
        if d < edge:
            i += 1
        elif d > edge + 480:
            j += 1
        else:
            pairs.append((b[j] - 30 * FS, d))
            i += 1
            j += 1
    if len(pairs) < 12:
        return None
    rates = [
        (g - h) / (x - y)
        for (x, g), (y, h) in itertools.combinations(pairs, 2)
        if abs(y - x) >= 5 * FS
    ]
    if not rates:
        return None
    m = exclude(st.median(rates))
    base = st.median(v - m * t for t, v in pairs)
    fit = [(t, v) for t, v in pairs if abs(v - m * t - base) <= 96]
    if len(fit) < 2:
        return None
    middle = st.mean(t for t, v in fit)
    m = exclude(
        sum((t - middle) * v for t, v in fit) / sum((t - middle) ** 2 for t, v in fit)
    )
    base = st.mean(v - t * m for t, v in fit)
    errors = [abs(v - m * t - base) for t, v in pairs]
    times = [t for (t, v), e in zip(pairs, errors) if e <= 96]
    spread = (max(times) - min(times)) / FS if times else 0
    good = (
        len(times) >= 12
        and best >= 2 * runner
        and spread >= 12
        and st.median(errors) <= 48
    )
    return {
        "peak": best,
        "rival": runner,
        "initial": len(pairs),
        "inliers": len(times),
        "span": spread,
        "median": st.median(errors) / 16,
        "slope": m * 1000,
        "offset": base / 16,
        "eligible": int(good),
    }
