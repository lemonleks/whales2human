"""T-5146. Exact finite-panel feasibility bound for shared clock selection."""
import csv
from itertools import product
from pathlib import Path
import numpy as np
import template
import bound_audit
import score

HERE = Path(__file__).resolve().parent
LIMITS = (0, 8, 16, 32, 800)


def frontier(cost):
    # Every feasible success has value one. Refusal provides the zero-cost fallback.
    finite = np.sort(cost[cost <= 2])
    return np.searchsorted(np.cumsum(finite), np.arange(2*len(cost)+1), side='right')


def take(counts, budget):
    cheap = np.minimum(counts[..., 1], budget)
    return counts[..., 0]+cheap+np.minimum(counts[..., 2], (budget-cheap)//2)


def boundary_checks():
    cases = [[[(2, 1), (0, 0), (1, 1)]],
             [[(0, 1), (1, 1), (2, 1)], [(1, 0), (0, 0), (2, 0)],
              [(2, 1), (1, 0), (2, 1)], [(1, 1), (2, 0), (2, 1)]]]
    for groups in cases:
        cap = len(groups)*2
        expected = np.zeros(cap+1, dtype=int)
        for settings in product(*[opts+[(0, 0)] for opts in groups]):
            price, hits = map(sum, zip(*settings))
            expected[price:] = np.maximum(expected[price:], hits)
        costs = np.array([min([c for c, hit in opts if hit]+[3]) for opts in groups])
        assert np.array_equal(expected, frontier(costs))
        assert np.array_equal(expected, bound_audit._frontier(groups, cap))
        assert np.array_equal(expected, take(np.bincount(costs, minlength=4), np.arange(cap+1)))


def strata_weights():
    rng = np.random.Generator(np.random.PCG64(72642331))
    w = np.zeros((10000, 400), dtype=np.int64)
    for k in (0, 1):
        ids = rng.integers(0, 200, (10000, 200))
        np.add.at(w, (np.arange(10000)[:, None], 2*ids+k), 1)
    assert np.all(w[:, ::2].sum(1) == 200) and np.all(w[:, 1::2].sum(1) == 200)
    return w


def main():
    boundary_checks()
    with np.load(HERE/'template-dev.npz', allow_pickle=False) as data:
        assert str(data['versions']) == template.versions()
        y, t, truth = (data[k] for k in ('y', 't', 'truth'))
    n = len(truth)
    assert n == 400
    old = list(csv.DictReader((HERE/'template-counts.txt').read_text(encoding='ascii').splitlines()))
    assert len(old) == 18
    orders = score.signs(t[..., 2:6, :])
    target = score.signs(truth)[None, :, None]
    right = (y[..., 2:6] == np.arange(4)) & (orders == target).all(-1)
    pairs = right[..., ::2] & right[..., 1::2]
    fourth = (y[..., 9:26:5] >= 0).reshape(3, n, 3, 2, 2)
    costs = fourth.sum(-1)
    dp = bound_audit.audit(y, t, truth)
    weights = strata_weights()
    output = ['actual,family,cost0,cost1,cost2,impossible,max0,max8,max16,max32,max800,'
              'min_errors_360,low_level8,high_level8,pct16,lo16,hi16']
    for j, actual in enumerate(template.OFFSETS):
        for q, family in enumerate(('W2', 'P5')):
            p, c = pairs[:, :, j, q], costs[:, :, j, q]
            for m, assumed in enumerate(template.OFFSETS):
                row, = [r for r in old if (int(r['actual']), int(r['template']), r['family'])
                        == (actual, assumed, family)]
                assert int(row['pairs']) == p[m].sum() and int(row['miss4']) == c[m].sum()
                for side, field in enumerate(('miss4_f', 'miss4_r')):
                    assert int(row[field]) == fourth[m, :, j, q, side].sum()
            # 3 denotes no feasible success under any of the three settings.
            price = np.where(p, c, 3).min(0)
            counts = np.bincount(price, minlength=4)
            best = frontier(price)
            assert np.array_equal(best, dp[j, q])
            assert np.array_equal(best, take(counts, np.arange(2*n+1)))
            assert np.all(best[c.sum(1)] >= p.sum(1))
            feasible = np.flatnonzero(best >= 360)
            needed = int(feasible[0]) if len(feasible) else 'NA'
            strata = [int(take(np.bincount(price[k::2], minlength=4), 8)) for k in (0, 1)]
            boot = take(weights @ (price[:, None] == np.arange(4)).astype(int), 16)
            low, high = np.percentile(100*boot/n, [2.5, 97.5])
            line = [actual, family, *counts, *(best[k] for k in LIMITS), needed, *strata,
                    100*best[16]/n, low, high]
            output.append(','.join(map(str, line)))
    score.save('bound-counts.txt', output)
    print(*output, sep='\n')


if __name__ == '__main__':
    assert __debug__
    main()
