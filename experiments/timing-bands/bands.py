"""Recount file 27 at three tolerances and test one persistent timing step."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "boat-2015"))
import check

TARGET = ("090c", 12980 + 1200)
K = sorted(range(-80, 81), key=lambda k: (abs(k), k))
RADII = (30, 15, 3)
EPS = 1e-10
LIMIT = 600.0
BANDS = ((-3, 3), (-38, -21), (21, 38))


class Fit(NamedTuple):
    hits: int
    k: int
    left: float
    right: float

    @property
    def shift(self):
        return (self.left + self.right) / 2


def offsets(boat, tag, k):
    return tag[:, None] - (1 + k / 20000) * boat


def slabs(d, radius, minimum):
    """Maximal overlapping shift intervals, given sorted tag-minus-boat times."""
    first, stop = d.searchsorted(-radius), d.searchsorted(LIMIT + radius, side="right")
    values = d[first:stop]
    n = len(values)
    # A contiguous run of m sorted offsets fits iff the two end intervals touch
    # or overlap. A larger run is impossible as soon as no length m run fits.
    m = minimum - 1
    while m < n and np.any(values[m:] - radius <= values[:n - m] + radius):
        m += 1
    if m < minimum:
        return []
    lo = values[m - 1:] - radius
    hi = values[:n - m + 1] + radius
    return [(m, max(0., lo[i]), min(LIMIT, hi[i])) for i in np.flatnonzero(lo <= hi)]


def search(boat, tag, radii=RADII, ties=False):
    """Keep first optimum per radius, or all optima for sensitivity checks."""
    fits = {ms: [] for ms in radii}
    for k in K:
        d = np.sort(offsets(boat, tag, k), axis=None)
        for ms, current in fits.items():
            minimum = current[0].hits if current else 1
            if current and not ties:
                minimum += 1
            intervals = slabs(d, ms / 1000 + EPS, minimum)
            if intervals:
                if not current or intervals[0][0] > current[0].hits:
                    current.clear()
                for count, left, right in intervals:
                    current.append(Fit(count, k, left, right))
                    if not ties:
                        break
    return fits


def pair_score(item):
    key, boat, tag = item
    return key, [search(b, tag) for b in (boat, boat[-1] - boat[::-1])]


def bounds(d):
    # Invert each residual band to a closed interval for the shift. Use the
    # same endpoints for the search and the recount, even at a fitted edge.
    for low, high in BANDS:
        yield d - (high / 1000 + EPS), d - (low / 1000 - EPS)


def labels(d, shift):
    result = np.zeros(d.shape[1], dtype=int)
    for i, (left, right) in enumerate(bounds(d), 1):
        counts = ((left <= shift) & (shift <= right)).sum(axis=0)
        if (counts > 1).any() or (counts * result).any():
            raise ValueError("multiple partners for a boat mark")
        result[counts == 1] = i
    return result


def counts(y):
    outside, core, early, late = np.bincount(y, minlength=4)
    return tuple(map(int, (core, early, late, outside)))


def step(y):
    core, early, late, _ = counts(y)
    side = 2 if early >= late else 3
    baseline = min(core, max(early, late))
    z = y[(y == 1) | (y == side)]
    changes = int(np.count_nonzero(np.diff(z)))
    # Start with all side. Advancing the cut predicts one more core.
    errors = core + np.r_[0, np.cumsum(np.where(z == 1, -1, 1))]
    best = int(min(errors.min(), len(z) - errors.max()))
    verdict = "compatible" if 10 * best <= baseline else "fails"
    if baseline < 10:
        verdict = "abstain"
    return changes, best, baseline, verdict


def breakpoints(d, fit):
    """Check each boundary and one point in each constant-label open cell."""
    points = [fit.left, fit.right]
    for pair in bounds(d):
        for a in pair:
            points.extend(a[(fit.left < a) & (a < fit.right)])
    cuts = np.unique(points)
    return np.sort(np.r_[cuts, (cuts[1:] + cuts[:-1]) / 2])


def quarters(boat):
    return np.minimum((4 * boat / boat[-1]).astype(int), 3)


def show_fit(name, boat, tag, fit):
    y = labels(offsets(boat, tag, fit.k), fit.shift)
    if counts(y)[0] != fit.hits:
        raise ValueError("core count disagrees with search")
    print(name, f"k={fit.k} shift={fit.shift:.12f}", *counts(y))
    for i in range(4):
        print("  quarter", i + 1, *counts(y[quarters(boat) == i]))
    return y


def diagnose(boat, tag, hits):
    fits = search(boat, tag, (3,), ties=True)[3]
    y = show_fit("target", boat, tag, fits[0])
    if fits[0].hits != hits:
        raise ValueError("tie scan changed maximum")
    print("changes, errors, baseline, verdict:", *step(y))
    seen = set()
    for f in fits:
        d = offsets(boat, tag, f.k)
        print(f"k={f.k} optimal shifts [{f.left:.12f}, {f.right:.12f}]")
        points = breakpoints(d, f)
        for x in points[2:-1:2]:
            print(f"  internal boundary {x:.12f}")
        for x in points:
            y = labels(d, x)
            if counts(y)[0] != hits:
                raise ValueError("nonoptimal shift")
            seen.add((*counts(y), *step(y)))
    for row in sorted(seen):
        print("  counts and step", *row)
    verdicts = {row[-1] for row in seen}
    print("across ties:", verdicts.pop() if len(verdicts) == 1 else "abstain")
    for i in range(4):
        test = quarters(boat) == i
        f = search(boat[~test], tag, (3,))[3][0]
        held = labels(offsets(boat[test], tag, f.k), f.shift)
        print(f"omit {i+1} train={f.hits}/{sum(~test)} k={f.k} shift={f.shift:.12f}",
              "held", *counts(held))


def inputs(root):
    starts, trains, flags = check.boats(root)
    train = trains[27]
    if (starts[27].date() != check.MARCH31 or flags[27] or
            not check.match.eligible(train) or len(train[1]) != 101):
        raise ValueError("file 27 changed")
    groups, _, _ = check.windows(root, range(0, 3000, 600))
    windows = {key: t[1] - key[1] for group in groups.values() for key, t in group.items()}
    if list(map(len, groups.values())) != [58, 57, 57, 57, 31] or len(windows) != 260:
        raise ValueError("different windows")
    return train[1] - train[1][0], windows


def strongest(scores, direction, ms):
    def rank(key):
        f = scores[key][direction][ms][0]
        return -f.hits, abs(f.k), f.k, f.left, key

    return min((k for k in scores if direction or k != TARGET), key=rank)


def main(root):
    boat, windows = inputs(root)
    print(len(boat), "marks in", round(boat[-1].item(), 6), "s,", len(windows), "windows")
    with ProcessPoolExecutor(max_workers=4) as pool:
        scores = dict(pool.map(pair_score, ((key, boat, v) for key, v in windows.items())))
    print("ms, target, other forward, reversed")
    for ms in RADII:
        print(ms, scores[TARGET][0][ms][0].hits,
              scores[strongest(scores, 0, ms)][0][ms][0].hits,
              scores[strongest(scores, 1, ms)][1][ms][0].hits)
    other, reverse = strongest(scores, 0, 3), strongest(scores, 1, 3)
    target = scores[TARGET][0][3][0]
    rival, back = scores[other][0][3][0], scores[reverse][1][3][0]
    print("3 ms: core, early, late, outside")
    show_fit(f"other {other}", boat, windows[other], rival)
    show_fit(f"reverse {reverse}", boat[-1] - boat[::-1], windows[reverse], back)
    if target.hits > max(rival.hits, back.hits):
        diagnose(boat, windows[TARGET], target.hits)
    else:
        print("abstain: target does not beat both controls at 3 ms")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
