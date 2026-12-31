"""One five-fold comparison of fixed scores. See noise-fusion-plan.md."""
import hashlib
import json
import os
from pathlib import Path
import sys

for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'

import joblib
import numpy as np
import scipy
import sklearn
import threadpoolctl
from sklearn.ensemble import HistGradientBoostingClassifier

NAMES = ('C', 'F0', 'G', 'M', 'P')
FOLD = np.arange(1000) % 5
CAL = '5ffca32681802ebd7704b8a89a0c4c92996cf3e5f2051f146d9f20a0de2c443c'
DEV = '49f7959b168f98d80a63c011b3d0cfe7ece605bd4c9807789f6431bac2b5863c'


def load(work):
    versions = [m.__version__ for m in (np, scipy, sklearn, joblib, threadpoolctl)]
    assert sys.version_info[:3] == (3, 12, 16) and sys.platform == 'win32'
    assert versions == ['2.3.5', '1.17.0', '1.8.0', '1.5.3', '3.6.0']
    with np.load(work/'cal.npz', allow_pickle=False) as f:
        cal, cuts = f['s'], f['cuts']
    with np.load(work/'dev.npz', allow_pickle=False) as f:
        dev = f['s']
        assert np.array_equal(f['cuts'], cuts)
    assert cal.shape == (2, 2, 2000, 4, 9) and dev.shape == (2, 2, 1000, 2, 4, 9)
    for x, digest in [(cal, CAL), (dev, DEV)]:
        assert x.dtype == np.float64 and np.isfinite(x).all()
        assert hashlib.sha256(x.tobytes()).hexdigest() == digest
    return cal, dev, cuts[[9, 0]]


def cutoff(x):
    assert x.shape == (2, 2, 2000, 4) and np.isfinite(x).all()
    cut = np.partition(x, -11, axis=2)[:, :, -11, :].max()
    assert (x > cut).sum(axis=2).max() <= 10
    return cut


def fit(cal, dev, original):
    backgrounds = np.full((5, 5) + cal.shape[:-1], np.nan)
    scores = np.full((5,) + dev.shape[:-1], np.nan)
    cuts = np.full((5, 5), np.nan)
    for m, rule in enumerate([lambda x: np.maximum(x[..., 0], x[..., 4]), lambda x: x[..., 0]]):
        backgrounds[m] = rule(cal)
        cuts[m] = cutoff(backgrounds[m, 0])
        assert cuts[m, 0] == original[m]
        scores[m] = rule(dev)

    swap = np.random.default_rng(706).integers(0, 2, (2, 1000))
    used = np.zeros(1000, dtype=int)
    for f in range(5):
        test = np.flatnonzero(FOLD == f)
        train = np.flatnonzero((FOLD != f) & (np.arange(1000) % 2 == 0))
        assert not np.intersect1d(test, train).size
        assert np.array_equal(test, np.arange(f, 1000, 5)) and len(train) == 400
        # Reconstruct the partitions from absolute scene IDs, independently of FOLD.
        ids = range(400000, 401000)
        assert [i for i in ids if i % 5 == f] == (test+400000).tolist()
        assert [i for i in ids if i % 5 != f and not i % 2] == (train+400000).tolist()
        used[test] += 1
        x = dev[:, :, train]
        y = np.broadcast_to(np.arange(2)[:, None], x.shape[:-1])
        flipped = y ^ swap[:, None, train, None, None]
        assert x.shape == (2, 2, 400, 2, 4, 9) and flipped.shape == y.shape
        for m in (2, 3, 4):
            model = HistGradientBoostingClassifier(
                loss='log_loss', learning_rate=.08, max_iter=32, max_leaf_nodes=7,
                min_samples_leaf=100, l2_regularization=1., early_stopping=False,
                random_state=705, monotonic_cst=[1]*9 if m == 3 else None)
            model.fit(x.reshape(12800, 9), (flipped if m == 4 else y).ravel())
            backgrounds[m, f] = model.decision_function(cal.reshape(-1, 9)).reshape(cal.shape[:-1])
            cuts[m, f] = cutoff(backgrounds[m, f])
            xt = dev[:, :, test]
            scores[m][:, :, test] = model.decision_function(xt.reshape(-1, 9)).reshape(xt.shape[:-1])
    assert np.all(used == 1) and np.isfinite(scores).all()
    return backgrounds, cuts, scores


def counts(a):
    # Rows are panel, arm, offset in that order. Columns are weak hits,
    # strong hits, all alarms and alarms on weak-pair backgrounds.
    return np.stack([a[:, :, ::2, 1].sum(2), a[:, :, 1::2, 1].sum(2),
                     a[:, :, :, 0].sum(2), a[:, :, ::2, 0].sum(2)], -1).reshape(16, 4)


def reachable(x):
    b = x[:, :, :, 0]
    values, freq = np.unique(b[b > 0], return_counts=True)
    return {int(freq.sum()): 0., **dict(zip((freq.sum()-freq.cumsum()).tolist(),
                                           values.tolist(), strict=True))}


def pair(a, b):
    return dict(gained=counts(a & ~b), lost=counts(~a & b))


def compare(x, y):
    rx, ry = reachable(x), reachable(y)
    n = max(rx.keys() & ry.keys())
    a, b = x > rx[n], y > ry[n]
    ca, cb = counts(a), counts(b)
    assert ca[:, 2].sum() == cb[:, 2].sum() == n
    return dict(alarms=n, increments=[rx[n], ry[n]], G=ca, other=cb, **pair(a, b))


def bootstrap(hits):
    # Resample 100 whole groups from each panel x fold x strength.
    groups = hits[:, :, :, :, 1, :].sum(axis=(2, 4))
    rng = np.random.default_rng(707)
    out = np.zeros((5, 2000), dtype=int)
    for p in range(2):
        for f in range(5):
            for parity in range(2):
                ix = np.flatnonzero((FOLD == f) & (np.arange(1000) % 2 == parity))
                draw = rng.choice(ix, size=(2000, 100), replace=True)
                if parity == 0:
                    out += groups[:, p][:, draw].sum(-1)
    assert (out[0] < 8000).all()
    return np.percentile(100*(out-out[0])/(8000-out[0]), [2.5, 97.5], axis=1).T


def report(bg, cuts, scores):
    margin = scores - cuts[:, FOLD][:, None, None, :, None, None]
    hits = margin > 0
    assert np.array_equal(hits, scores > cuts[:, FOLD][:, None, None, :, None, None])
    cells = np.stack([counts(h) for h in hits])
    totals = cells.sum(1)
    assert totals[0, [0, 1, 2]].tolist() == [68, 291, 5]
    assert totals[1, [0, 2]].tolist() == [92, 14]
    ci = bootstrap(hits)
    equal = {NAMES[i]: compare(margin[2], margin[i]) for i in [0, 3, 1]}
    contrasts = {name: pair(h, hits[0]) for name, h in zip(NAMES, hits, strict=True)}
    cap = np.all(cells[:, :, 2:] <= [10, 5], axis=(1, 2))
    min_delta = (cells[:, :, :2]-cells[0, :, :2]).min(1)
    screen = bool(totals[2, 0] >= 2448 and ci[2, 0] > 0 and cap[0] and cap[2]
                  and np.all(min_delta[2] >= 0) and cells[2, :, 0].min() > 0
                  and totals[4, 0] < 2448)
    return dict(order=NAMES, cuts=cuts, cal_ties=(bg == cuts[:, :, None, None, None, None]).sum((2, 3, 4, 5)),
                cal_alarms=(bg > cuts[:, :, None, None, None, None]).sum((2, 3, 4, 5)),
                weak_ties=(margin[:, :, :, ::2] == 0).sum(axis=(1, 2, 3, 5)),
                cells=cells, totals=totals, ci=ci, cap=cap, min_delta=min_delta,
                versus_C=contrasts, equal=equal, screen=screen,
                beats_M=bool(equal['M']['G'][:, 0].sum() > equal['M']['other'][:, 0].sum()))


def main(work):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    toy = np.zeros((2, 2, 2000, 4))
    toy[0, 1, :13, 3] = 2.
    assert cutoff(toy) == 2. and not (toy > cutoff(toy)).any()
    assert reachable(toy[..., None, :]) == {13: 0., 0: 2.}
    assert reachable(-toy[..., None, :]) == {0: 0.}
    bg, cuts, scores = fit(*load(work))
    result = report(bg, cuts, scores)
    np.savez(work/'fusion-private.npz', cal=bg, cuts=cuts, scores=scores)
    print(json.dumps(result, default=lambda x: x.tolist(), allow_nan=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
