"""Locate a Windows CAL mismatch without running dev or check. See noise-cal-audit-plan.md."""
import argparse
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import noise_budget as nb
import numpy as np


def models(pool, cache):
    z = np.concatenate([nb.features(pool, cache, t, arm, 300000+j*4000, 4000, False)[0]
                        for j, arm in enumerate(nb.ARMS) for t in 'NV'])
    k = np.random.default_rng(302612).integers(0, 4, 32000).repeat(2)
    probe = z[:1024, 0].copy()
    fitted, records = [], []
    for j in range(5):
        x = z[:, j].copy() if j < 4 else z[np.arange(len(z)), k]
        assert nb.digest(x) == nb.TRAIN[j], (j, nb.digest(x))
        model = nb.pp.vt.ft.fit(x, True)
        assert len(model._predictors) == 105
        bins = model._bin_mapper.transform(x)
        tree = hashlib.sha256()
        for step in model._predictors:
            nodes = step[0].nodes
            for field in nodes.dtype.names:
                tree.update(nodes[field].tobytes())
        records.append(dict(train=nb.TRAIN[j], bins=nb.digest(bins), trees=tree.hexdigest(),
                            raw_probe=nb.digest(model.decision_function(probe)),
                            prob_probe=nb.digest(model.predict_proba(probe)[:, 1])))
        fitted.append(model)
        print('fit', j, flush=True)
    return fitted, records


def measure(fitted, z):
    assert z.shape == (4000, 4, 172) and np.isfinite(z).all() and z.dtype == np.float32
    s = nb.scores(fitted, z)
    assert np.isfinite(s).all()
    raw = [m.decision_function(z.reshape(-1, 172)) for m in fitted]
    assert all(np.isfinite(v).all() for v in raw)
    return s, dict(features=nb.digest(z), raw=[nb.digest(v) for v in raw],
                   probability=[nb.digest(s[..., j]) for j in range(5)])


def count(x, y):
    assert x.shape == y.shape and x.dtype == y.dtype
    b = np.dtype(('V', x.itemsize))
    return dict(numeric=int((x != y).sum()),
                bytes_changed_entries=int((x.ravel().view(b) != y.ravel().view(b)).sum()))


def combine(cells):
    # Reproduce original shape and hash, then stream a second serialization.
    s = np.array(cells).reshape(2, 2, 4000, 4, 6)
    digest = nb.digest(s[..., :5].swapaxes(-2, -1))
    other = hashlib.sha256()
    for block in cells:
        for index in block:
            for j in range(5):
                other.update(index[:, j].tobytes())
    assert digest == other.hexdigest()
    return digest


def run(args):
    versions = [m.__version__ for m in (np, nb.scipy, nb.sklearn, nb.joblib, nb.threadpoolctl)]
    assert nb.platform.system() == 'Windows' and sys.version_info[:3] == (3, 12, 16)
    assert versions == ['2.3.5', '1.17.0', '1.8.0', '1.5.3', '3.6.0']
    assert not nb.os.environ.get('NPY_DISABLE_CPU_FEATURES')
    assert all(v['num_threads'] == 1 for v in nb.threadpoolctl.threadpool_info())
    args.work.mkdir(exist_ok=True, parents=True)
    empty = args.work/'no_feature_cache'
    assert not empty.exists()
    flags = sorted(k for k, v in np._core._multiarray_umath.__cpu_features__.items() if v)
    with nb.Pool(args.jobs) as pool:
        fitted, records = models(pool, args.train_cache or empty)
        fresh, old, rows = [], [], {}
        for tag in 'NV':
            for arm in ('free', 'double'):
                key = tag+'_'+arm
                z, _, _ = nb.features(pool, empty, tag, arm, 320000, 4000, True)
                s, row = measure(fitted, z)
                fresh.append(s)
                rows[key] = row
                if args.compare:
                    with np.load(args.compare/f'{key}_320000_4000_1_4.npz', allow_pickle=False) as f:
                        cached = f['z']
                    previous, previous_row = measure(fitted, cached)
                    old.append(previous)
                    row.update(cached=previous_row, features_delta=count(z, cached),
                               score_delta=count(s[..., :5], previous[..., :5]))
    digest = combine(fresh)
    out = dict(versions=versions, enabled=flags, models=records, cells=rows, CAL=digest,
               expected=nb.CAL, cached_CAL=combine(old) if old else None)
    nb.write(args.work/'cal-audit.json', out)
    print('CAL', digest, flush=True)
    assert digest == nb.CAL, 'CAL differs. Stop here and compare cal-audit.json.'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('work', type=Path)
    p.add_argument('--train-cache', type=Path)
    p.add_argument('--compare', type=Path)
    p.add_argument('--jobs', type=int, default=6)
    run(p.parse_args())
