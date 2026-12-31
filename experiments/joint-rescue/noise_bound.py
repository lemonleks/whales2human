"""Exact finite bounds for monotone pairs on development. See noise-bound-plan.md."""
import hashlib
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

EXPECTED = '49f7959b168f98d80a63c011b3d0cfe7ece605bd4c9807789f6431bac2b5863c'
PAIRS = list(combinations(range(9), 2))
ORIGINAL = [(0, 4), (6, 7), (0, 5), (6, 8)]
CELLS = ('N-Free', 'N-Double', 'V-Free', 'V-Double')


def eligible(bg, targets, cap, sub):
    # Every accepted target forces its closed upper rectangle into the rule.
    force = ((bg[:, None, 0] >= targets[None, :, 0]) &
             (bg[:, None, 1] >= targets[None, :, 1]))
    return (force.sum(0) <= cap) & (force[::2].sum(0) <= sub)


def staircase(bg, targets, cap=10, sub=5):
    """Maximum hits for every pair of upper limits on alarm counts."""
    good = targets[eligible(bg, targets, cap, sub)]
    xs = np.unique(good[:, 0])
    ys = np.unique(good[:, 1])[::-1]
    # At slab x, y-state 0 accepts nothing. State j accepts y >= ys[j-1].
    # As x increases, j may only increase. Keep every tied point together.
    def contribution(points):
        i = np.searchsorted(xs, points[:, 0], side='right') - 1
        j = np.searchsorted(-ys, -points[:, 1], side='left') + 1
        rows = np.zeros((len(xs), len(ys)+1), dtype=np.int32)
        keep = (i >= 0) & (j <= len(ys))
        np.add.at(rows, (i[keep], j[keep]), 1)
        return rows.cumsum(1, dtype=np.int32)

    b, w, h = map(contribution, (bg, bg[::2], targets))
    state = np.zeros((len(ys)+1, cap+1, sub+1), dtype=np.int32)
    yid = np.arange(len(ys)+1)[:, None, None]
    for full, weak, hit in zip(b, w, h):
        before = np.maximum.accumulate(state, axis=0)
        left = np.arange(cap+1)[None, :, None] - full[:, None, None]
        rest = np.arange(sub+1)[None, None, :] - weak[:, None, None]
        candidate = before[yid, left.clip(min=0), rest.clip(min=0)] + hit[:, None, None]
        state = np.where((left >= 0) & (rest >= 0), candidate, -1)
    result = state.max(0)
    assert 0 <= result.min() <= result.max() <= len(good)
    assert (np.diff(result, axis=0) >= 0).all() and (np.diff(result, axis=1) >= 0).all()
    return result, len(good)


def brute(bg, targets, cap, sub):
    # Tiny cases only. Enumerate subsets of all target rows, including ties.
    out = np.zeros((cap+1, sub+1), int)
    for mask in range(1 << len(targets)):
        chosen = [p for i, p in enumerate(targets) if (mask >> i) & 1]
        def vote(x):
            return any(x[0] >= p[0] and x[1] >= p[1] for p in chosen)
        flags = list(map(vote, bg))
        i, j = sum(flags), sum(flags[::2])
        out[i:, j:] = np.maximum(out[i:, j:], sum(map(vote, targets)))
    return out


def pool(rows):
    # Best total for each pooled limit. Row k already means cost at most k.
    best = np.zeros(1, int)
    for row in rows:
        nxt = np.full(len(best)+len(row)-1, -1, int)
        for k, value in enumerate(row):
            nxt[k:k+len(best)] = np.maximum(nxt[k:k+len(best)], best+value)
        best = nxt
    assert (np.diff(best) >= 0).all() and best[-1] == rows[:, -1].sum()
    return best


def tests():
    rng = np.random.default_rng(705)
    examples = [
        ([[1, 1], [1, 1]], [[1, 1], [1, 1], [0, 0]], 2, 1),
        ([[2, 2], [0, 0]], [[1, 1]], 1, 0),
        ([[4, 4]], [[1, 1], [3, 3]], 0, 0),
        ([[1, 4], [4, 1]], [[1, 4], [4, 1], [2, 2], [3, 3]], 1, 1),
        ([[1, 1]], [], 1, 1)]
    for _ in range(80):
        examples.append((rng.integers(0, 5, (8, 2)), rng.integers(0, 5, (6, 2)), 3, 2))
    for bg, t, cap, sub in examples:
        bg, t = np.asarray(bg), np.asarray(t).reshape(-1, 2)
        ref = brute(bg, t, cap, sub)
        for order in [[0, 1], [1, 0]]:
            got, _ = staircase(bg[:, order], t[:, order], cap, sub)
            np.testing.assert_array_equal(got, ref)
    np.testing.assert_array_equal(pool(np.array([[1, 1, 4], [2, 4, 5]])), [3, 5, 6, 8, 9])


def solve(folder):
    with np.load(folder/'dev.npz', allow_pickle=False) as data:
        s, cuts = data['s'], data['cuts']
    assert s.shape == (2, 2, 1000, 2, 4, 9) and s.dtype == np.float64
    assert hashlib.sha256(s.tobytes(order='C')).hexdigest() == EXPECTED
    assert np.isfinite(s).all() and np.isfinite(cuts).all() and cuts.shape == (13,)
    feasible = np.zeros((16, 36), int)
    curve = np.zeros((16, 36, 11), int)
    observed = np.zeros((16, 4, 2), int)
    for i, (p, a, k) in enumerate(np.ndindex(2, 2, 4)):
        bg, t = s[p, a, :, 0, k], s[p, a, ::2, 1, k]
        for j, pair in enumerate(PAIRS):
            b, x = bg[:, pair], t[:, pair]
            opt, count = staircase(b, x)
            mirror, n = staircase(b[:, ::-1], x[:, ::-1])
            assert count == n and np.array_equal(opt, mirror)
            feasible[i, j], curve[i, j] = count, opt[:, 5]
            if pair in ORIGINAL:
                q = ORIGINAL.index(pair)
                alarms = b.max(1) > cuts[9+q]
                hits = int((x.max(1) > cuts[9+q]).sum())
                full, weak = int(alarms.sum()), int(alarms[::2].sum())
                assert full <= 10 and weak <= 5 and hits <= opt[full, weak]
                observed[i, q] = (hits, full)
    np.testing.assert_array_equal(observed.sum(0), [[68, 5], [66, 4], [92, 14], [121, 38]])
    print('Cell Offset C N B H AnyPair IndividualBound')
    indices = [PAIRS.index(pair) for pair in ORIGINAL]
    for i in range(16):
        print(CELLS[i//4], i%4, *curve[i, indices, -1], curve[i, :, -1].max(),
              feasible[i].max())
    print('Rule Pooled5 Pooled38 AllCellCaps IndividualBound')
    for q, name in enumerate('CNBH*'):
        if name == '*':
            rows, upper = curve.max(1), feasible.max(1)
        else:
            rows, upper = curve[:, indices[q]], feasible[:, indices[q]]
        frontier = pool(rows)
        print(name, frontier[5], frontier[38], frontier[-1], upper.sum())
    # Small local verification arrays with counts only.
    np.savez(folder/'bound-counts.npz', feasible=feasible, curve=curve, observed=observed)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run python -IB noise_bound.py DIR with assertions enabled')
    tests()
    solve(Path(sys.argv[1]))
