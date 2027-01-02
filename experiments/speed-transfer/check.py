"""Check every constant interval by integer crossings and sorted medians."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

UNIT = 10**7  # exact subdivisions of a pressure tick
SECOND = 10*UNIT


def sweep(times, signs, radius):
    # Start at the lower edge. Positive ticks advance at a crossing.
    # Negative ticks retreat just after it. Preserve the exact boundary.
    edges = {0, -radius, radius}
    for t, direction in zip(times, signs):
        start = -radius + ((radius-direction*t) % UNIT)
        edges.update(range(start, radius+1, UNIT))
    ordered = sorted(edges)
    samples = np.empty(len(edges)*2-1, dtype=np.int64)
    samples[::2] = 2*np.array(ordered)
    samples[1::2] = samples[:-1:2]//2 + samples[2::2]//2
    return samples, (2*np.array(times)+samples[:, None]*np.array(signs))//(2*UNIT)


def velocity(z, k):
    def middle(t):
        return sorted(z[t-4:t+1])[2]
    return (middle(k)-middle(k-50))/5


def matrix(rows, depths, radius):
    times = [int(r.issue*UNIT) for r in rows]
    assert all(v == r.issue*UNIT for v, r in zip(times, rows))
    shifts, ticks = sweep(times, [r.sign for r in rows], radius*UNIT)
    start = np.ones_like(ticks, dtype=bool)
    costs = np.empty((*ticks.shape, 7))
    for j, r in enumerate(rows):
        if j and r.recipient == rows[j-1].recipient:
            start[:, j] = ticks[:, j]-ticks[:, j-1] >= 50
        group = [x for x in rows if x.recipient == r.recipient]
        rotated = group[group.index(r)-1].short
        z, i = depths[r.tag], r.caller_tick
        c = (velocity(z, i)-velocity(z, i-50))/4
        data = depths[r.recipient]
        for k in np.unique(ticks[:, j]):
            current = velocity(data, k)
            own = (current-velocity(data, k-50))/4
            future = velocity(data, k+50)
            share = (own+c)/2
            corrections = (own, share if r.short else own, share,
                           own if r.short else share, share if rotated else own, 0)
            loss = [abs((future-current)-p) for p in corrections]
            error = own-(future-current)
            slope = np.sign(error)*(c-own) if error else abs(c-own)
            costs[ticks[:, j] == k, j] = loss + [slope if r.short else 0]
    ids = np.cumsum(start)-1
    size = np.bincount(ids)[ids].reshape(start.shape)
    means = (costs/size[:, :, None]).sum(axis=1)/start.sum(axis=1)[:, None]
    first = (costs*start[:, :, None]).sum(axis=1)/start.sum(axis=1)[:, None]
    count = 0
    for n, (s, avg, head, values, bursts) in enumerate(score.panel(rows, depths, radius)):
        assert s*2*UNIT == int(shifts[n]) and bursts == start[n].sum()
        assert np.max(abs(values-costs[n])) < 1e-12
        assert np.max(abs(avg-means[n])) < 1e-12 and np.max(abs(head-first[n])) < 1e-12
        count += 1
    assert count == len(shifts)
    return shifts/(2*SECOND), means[:, [1]]-means[:, [0, 2, 3, 4, 5]]


def main(table, folder):
    s, ticks = sweep([20*UNIT]*2, [1, -1], UNIT)
    zero = list(s).index(0)
    assert ticks[zero-1:zero+2].tolist() == [[19, 20], [20, 20], [20, 19]]
    calls, depths = score.read(table, folder)
    panels = []
    for pair in score.cfg.PAIRS:
        rows, _ = score.select(pair, calls, depths)
        if not rows:
            continue
        shift, diff = matrix(rows, depths, int(pair[-1]*10))
        best = diff.max(axis=1).argmin()
        print(pair[0], "verified", len(shift), "joint best", shift[best], score.fmt(diff[best]))
        # Even indices are singleton edges, odd ones open intervals.
        wins = np.flatnonzero(diff[:, 0] < 0)
        def inner(i):
            return i if i%2 == 0 else i-int(np.sign(shift[i]))
        nearest = min(wins, key=lambda i: (abs(shift[inner(i)]), i%2))
        edge = inner(nearest)
        print("nearest edge", shift[edge], "attained", bool(diff[edge, 0] < 0),
              "example", shift[nearest], f"{diff[nearest, 0]:.9f}")
        panels.append((shift, diff))
    (x, a), (y, b) = panels
    best = float("inf")
    for i, left in enumerate(a):
        worst = (left+b).max(axis=1)/2
        j = worst.argmin()
        if worst[j] < best:
            best = worst[j]
            result = x[i], y[j], score.fmt((left+b[j])/2)
    print("joint best", *result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
