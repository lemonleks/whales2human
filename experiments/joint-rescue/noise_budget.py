"""Synthetic noise scaling and detector pairs. See noise-budget-plan.md."""
import argparse
import hashlib
import json
from multiprocessing import Pool
import os
from pathlib import Path
import platform
import sys
from unittest.mock import patch

for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import scipy
import sklearn
import joblib
import threadpoolctl
import phase_probe as pp

ARMS = ('free', 'linked', 'double', 'silent')
PAIRS = dict(C=(0, 4), N=(6, 7), B=(0, 5), H=(6, 8))
TRAIN = (
    '50afb5b9bb6b0e0fa9093f130e14e4b68f560f94acede375c8717f7f5b4604b4',
    '9b9047b458b5963088a0df856dc964472f12da7d949b9c0e04f458c6fb3ae0e2',
    'c5a942477280495ed499ef2a3afac0a37fbeb6f88bdfeb47d8b0671be21b9b54',
    '8586e7acbf19e5aed1d3a4b200bf30bf327d360f7ff6c679f7a3bc0ede378c36',
    'd2de4ad3e46117d0bfaea644293db77c9b9dd49a6e83487c7573bea63a8bc52b',
)
CAL = 'da0d71a63ef003a49e8f0b8c74b0a23f324a87efcc6c44988f5f706a2cbed4b2'
SPLITS = dict(dev=(400000, 1000), check=(410000, 2000))


def digest(x):
    return hashlib.sha256(x.tobytes(order='C')).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n', encoding='utf-8')


_probed = False


def shared(x, tau, k):
    # All three consumers request the same steering transform. Only the first
    # one mutates it. Reuse it inside a single phase, checking the first block.
    import steer
    import variable
    import trim
    original = steer._waves
    cache = []

    def first(a, d):
        assert a is x and d is tau and not cache
        cache.append(original(a, d))
        return cache[0].copy()

    def again(a, d):
        assert a is x and d is tau
        return cache[0]

    with (patch.object(steer, '_waves', first), patch.object(trim, '_waves', again),
          patch.object(variable, '_waves', again)):
        z = pp.phase(x, tau, k)
    if not _probed:
        assert digest(z) == digest(pp.phase(x, tau, k))
    return z


def block(task):
    global _probed
    t, arm, i, background, prefix_only = task
    x, tau, flags = pp.vt.ff.data(t, arm, i)
    assert np.array_equal(flags[::2], flags[1::2])
    assert np.array_equal(x[::2, :, :128], x[1::2, :, :128])
    level = np.median(np.abs(x[::2, :, :128].astype('d')), axis=(1, 2))
    if background:
        x, tau = x[::2].copy(), tau[::2].copy()
    if prefix_only:
        z = np.empty((0,), dtype='f')
    else:
        z = np.stack([shared(x, tau, k) for k in range(4)], axis=1)
        _probed = True
    return z, flags[::2].astype(bool), level


def features(pool, cache, t, arm, start, n, background):
    path = cache / f'{t}_{arm}_{start}_{n}_{int(background)}_4.npz'
    # External cache reuse is limited to training and background calibration.
    pinned = start in (300000, 304000, 308000, 312000, 320000)
    reuse = pinned and path.exists()
    if reuse:
        with np.load(path, allow_pickle=False) as data:
            z, alt = data['z'], data['a']
    if not reuse or background:
        jobs = [(t, arm, i, background, reuse) for i in range(start, start+n, 10)]
        rows, flags, levels = zip(*pool.map(block, jobs, chunksize=2))
        if reuse:
            assert np.array_equal(alt, np.concatenate(flags))
        else:
            z, alt = np.concatenate(rows), np.concatenate(flags)
        level = np.concatenate(levels)
    else:
        level = None
    assert z.shape == (n if background else 2*n, 4, 172)
    assert z.dtype == np.float32 and np.isfinite(z).all() and alt.shape == (n,)
    print(t, arm, start, n, 'cached' if reuse else 'built', digest(z)[:12], flush=True)
    return z, alt, level


def train(pool, cache):
    z = np.concatenate([features(pool, cache, t, arm, 300000+j*4000, 4000, False)[0]
                        for j, arm in enumerate(ARMS) for t in 'NV'])
    k = np.random.default_rng(302612).integers(0, 4, 32000).repeat(2)
    models = []
    for j in range(5):
        x = z[:, j].copy() if j < 4 else z[np.arange(len(z)), k]
        assert digest(x) == TRAIN[j], (j, digest(x))
        models.append(pp.vt.ft.fit(x, True))
        print('fit', j, flush=True)
    return models


def scores(models, z):
    p = [m.predict_proba(z.reshape(-1, 172))[:, 1].reshape(len(z), 4) for m in models]
    s = np.stack(p + [z[..., 30]], axis=-1)
    assert s.dtype == np.float64 and np.isfinite(s).all()
    return s


def rule_scores(s):
    return np.concatenate([s, np.stack([np.maximum(s[..., i], s[..., j])
                                        for i, j in PAIRS.values()], axis=-1)], axis=-1)


def standard(s, high, stats):
    # Final axis holds six original scores. Include every phase in each pool.
    assert s.shape[:-2] == high.shape
    z = (s - stats[0, 0])/stats[0, 1]
    sub = stats[1 + high.astype(int)]
    q = (s - sub[..., 0, None, :])/sub[..., 1, None, :]
    out = np.concatenate([z, q[..., [0, 4, 5]]], axis=-1)
    assert np.isfinite(out).all()
    return out


def prepare(pool, cache, models, work):
    values, levels = [], []
    for t in 'NV':
        for arm in ('free', 'double'):
            z, _, lev = features(pool, cache, t, arm, 320000, 4000, True)
            values.append(scores(models, z))
            levels.append(lev)
    s = np.array(values).reshape(2, 2, 4000, 4, 6)
    assert digest(s[..., :5].swapaxes(-2, -1)) == CAL
    high = np.array(levels).reshape(2, 2, 4000) >= 1.18
    base, noisy = s[:, :, :2000], high[:, :, :2000]
    stats, counts = [], []
    for group in (base, base[~noisy], base[noisy]):
        x = group.reshape(-1, 6)
        assert len(x)
        counts.append(len(x))
        med = np.median(x, axis=0)
        stats.append([med, np.maximum(np.median(np.abs(x-med), axis=0), 1.e-8)])
    stats = np.asarray(stats)
    cal = standard(s[:, :, 2000:], high[:, :, 2000:], stats)
    a = rule_scores(cal)
    cuts = np.sort(a, axis=2)[:, :, -11].max(axis=(0, 1, 2))
    hits = (a > cuts).sum(2)
    assert hits.max() <= 10
    np.savez(work/'cal.npz', s=cal, cuts=cuts, stats=stats)
    lock = dict(cal=digest(cal), stats=digest(stats), cuts=cuts.tolist(),
                counts=hits.tolist(), pool_sizes=counts)
    write(work/'frozen.json', lock)
    print('locked', counts, cuts, flush=True)


def evaluate(pool, cache, models, work, stage):
    start, n = SPLITS[stage]
    lock = json.loads((work/'frozen.json').read_text())
    with np.load(work/'cal.npz', allow_pickle=False) as f:
        stats, cuts = f['stats'], f['cuts']
        assert lock['cal'] == digest(f['s']) and lock['stats'] == digest(stats)
        assert lock['cuts'] == cuts.tolist()
    views, silent, flags, quiet = [], [], [], []
    for t in 'NV':
        for arm in ('free', 'double'):
            z, alt, lev = features(pool, cache, t, arm, start, n, False)
            u = scores(models, z).reshape(n, 2, 4, 6)
            views.append(standard(u, (lev >= 1.18).repeat(2).reshape(n, 2), stats))
            flags.append(alt)
        z, alt, lev = features(pool, cache, t, 'silent', start, 500, True)
        silent.append(standard(scores(models, z), lev >= 1.18, stats))
        assert np.array_equal(flags[-2], flags[-1]) and np.array_equal(flags[-1][:500], alt)
        quiet.append(~alt)
    s = np.asarray(views).reshape(2, 2, n, 2, 4, 9)
    np.savez(work/(stage+'.npz'), s=s, silent=np.array(silent), quiet=np.array(quiet),
             alt=np.array(flags).reshape(2, 2, n), cuts=cuts)
    print(stage, digest(s), flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['prepare', 'dev', 'check'])
    p.add_argument('work', type=Path)
    p.add_argument('--cache', type=Path, help='Pinned training and calibration blocks only')
    p.add_argument('--jobs', type=int, default=4)
    a = p.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    cache = a.cache or a.work
    versions = [np.__version__, scipy.__version__, sklearn.__version__, joblib.__version__,
                threadpoolctl.__version__]
    print(platform.system(), platform.machine(), platform.python_version(), versions, flush=True)
    assert versions == ['2.3.5', '1.17.0', '1.8.0', '1.5.3', '3.6.0']
    assert not os.environ.get('NPY_DISABLE_CPU_FEATURES')
    assert all(v['num_threads'] == 1 for v in threadpoolctl.threadpool_info())
    with Pool(a.jobs) as pool:
        models = train(pool, cache)
        if a.stage == 'prepare':
            prepare(pool, cache, models, a.work)
        else:
            evaluate(pool, cache, models, a.work, a.stage)


if __name__ == '__main__':
    main()
