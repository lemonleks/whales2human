"""Exploratory waveform crossover and bin recount for T-4992. See cutoff-followup.md."""
import argparse
from pathlib import Path
import platform
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_cross as cc
import numpy as np


def waves(work, runtime):
    pairs = [cc.field_features.data(t, a, 60000 + cc.N*cc.ARMS.index(a))
             for t, a in cc.CELLS]
    x, tau, _ = map(np.stack, zip(*pairs))
    np.savez(work / ('input' + runtime + '.npz'), x=x, tau=tau)


def load(work, key):
    with np.load(work / ('input' + key + '.npz'), allow_pickle=False) as data:
        x, tau = data['x'], data['tau']
    assert x.shape == (8, 20, 4, 4096) and tau.shape == (8, 20, 4)
    assert np.isfinite(x).all() and np.isfinite(tau).all()
    return x, tau


def extract(work, runtime):
    for source in 'WL':
        x, tau = load(work, source)
        z = np.concatenate([cc.variable.search(a, d) for a, d in zip(x, tau)])
        if source == runtime:
            whole = cc.inputs(work, 'train', runtime).reshape(8, 8000, 172)
            assert cc.digest(z) == cc.digest(whole[:, :20])
        np.save(work / ('small' + runtime + source + '.npy'), z, allow_pickle=False)


def reconstruct(x):
    flat = x.astype(np.float64)
    distinct = np.unique(flat)
    if len(distinct) <= 255:
        boundaries = (distinct[:-1] + distinct[1:]) / 2
    else:
        p = np.linspace(0, 100, 256)[1:-1]
        boundaries = np.percentile(flat, p, method='midpoint')
    return np.searchsorted(boundaries, flat, side='left')


def check(work):
    data = {}
    for kind, a, b in zip(('waveform', 'delay'), load(work, 'W'), load(work, 'L')):
        data[kind] = cc.difference(a.reshape(160, -1), b.reshape(160, -1))
    for a, b in [('WW', 'WL'), ('LW', 'LL'), ('WW', 'LW'), ('WL', 'LL'), ('WW', 'LL')]:
        # First letter is extraction runtime. Second is input source.
        data[a+'-'+b] = cc.difference(*[np.load(work / ('small' + key + '.npy'),
                                              allow_pickle=False) for key in (a, b)])
    bins = {}
    for source in 'WL':
        x = cc.inputs(work, 'train', source)
        b = np.column_stack([reconstruct(col) for col in x.T])
        for runtime in 'WL':
            saved = np.load(work / ('bins' + runtime + source + '.npy'), allow_pickle=False)
            np.testing.assert_array_equal(b, saved)
        bins[source] = b
    data['bins'] = cc.difference(bins['W'], bins['L'])
    cols = np.flatnonzero((bins['W'] != bins['L']).any(axis=0))
    data['first_column_zero_based'] = int(cols[0]) if len(cols) else None
    cc.write(work / 'followup.json', data)
    print(data)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['waves', 'extract', 'check'])
    parser.add_argument('runtime', nargs='?', choices=['W', 'L'])
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    if args.stage == 'check':
        check(args.work)
    else:
        assert platform.system() == {'W': 'Windows', 'L': 'Linux'}[args.runtime]
        if args.stage == 'waves':
            waves(args.work, args.runtime)
        else:
            extract(args.work, args.runtime)
