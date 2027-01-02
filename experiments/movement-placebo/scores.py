"""Only the earlier cue is available for prediction. The lead is a placebo."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from cohort import YEAR, M, select


def counts(cell, outcome, training, size):
    total = np.bincount(cell[training], minlength=size)
    yes = np.bincount(cell[training & outcome], minlength=size)
    return total, (yes + 1) / (total + 2)


def predict(now, past, lead, outcome, train, test):
    assert not (train & test).any() and train.any() and test.any()
    _, means = counts(now, outcome, train, 18)
    base = means[now[test]]
    pred, back = [base], []
    for split in (past, lead):
        ids = now * 2 + split
        n, prob = counts(ids, outcome, train, 36)
        fallback = n[ids[test]] < 5
        pred.append(np.where(fallback, base, prob[ids[test]]))
        back.append(fallback)
    return np.column_stack(pred), np.column_stack(back)


def evaluate(sample, threshold=10, year=False, detail=False):
    block = sample.block.to_numpy()
    direction = sample.direction.to_numpy()
    folds = YEAR[block] if year else block
    outcome = sample.rise.to_numpy() >= threshold
    now, past, lead = (sample[c].to_numpy() for c in ('now', 'past', 'lead'))
    loss = np.zeros((len(sample), 3))
    fallback = np.zeros((len(sample), 2), bool)
    for k in sorted(set(folds)):
        test = folds == k
        pred, fallback[test] = predict(now, past, lead, outcome, ~test, test)
        loss[test] = (outcome[test, None] - pred)**2
    rows = []
    for k in sorted(set(block)):
        m = block == k
        if not all((m & (direction == b)).any() for b in (0, 1)):
            raise ValueError('empty direction')
        both = np.mean([loss[m & (direction == b)].mean(axis=0) for b in (0, 1)], axis=0)
        if detail:
            print('block', k, m.sum(), outcome[m].sum(), past[m].sum(), lead[m].sum(),
                  *fallback[m].sum(axis=0), *['%.10f' % v for v in both],
                  '%.10f %.10f' % (both[0] - both[1], both[2] - both[1]))
        rows.append(both)
    return np.stack(rows)


def display(label, sample, threshold=10, year=False, detail=False):
    s = evaluate(sample, threshold, year, detail)
    b, x, l = s.mean(axis=0)
    wins = (s[:, 1] < s[:, 0]).sum()
    print(label, len(sample), len(s), '%.10f %.10f %.10f %.10f %.10f' %
          (b, x, l, b-x, l-x), wins)
    return b-x, l-x, wins


def primary(d):
    print('block n Y X L fallback-X fallback-L B X L B-X L-X')
    print('panel n blocks B X L B-X L-X wins')
    a, b, wins = display('primary', d, detail=True)
    ok = a > 0 and b > 0 and wins >= 5
    for i in range(7):
        x, y, _ = display('omit-%d' % i, d[d.block != i])
        ok &= x > 0 and y > 0
    print('forecast', 'PASS' if ok else 'FAIL')


def pairs(data):
    for i in range(3):
        for j in range(3):
            display('pair-%d%d' % (i, j), select(data, i, j))
    d = select(data)
    clean = d[~d.block.isin([4, 5])]
    display('drop-repaired', clean)
    for k in sorted(set(clean.block)):
        display('clean-omit-%d' % k, clean[clean.block != k])


def time_checks(d):
    for threshold in (5, 20):
        display('rise-%d' % threshold, d, threshold=threshold)
    display('hold-years', d, year=True)
    for r in range(4):
        thin = d[(d.t // M) % 4 == r]
        assert set(thin.block) == set(range(7))
        assert thin.groupby('recipient').t.diff().dropna().min() >= 4 * M
        display('grid-%d' % r, thin)
