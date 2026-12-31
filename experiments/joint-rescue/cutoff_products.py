"""Locate arithmetic differences on the fixed Linux samples. See cutoff-products.md."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_dispatch as d
import cutoff_trace as trace
import numpy as np

BLOCKS = (0, 19, 43, 82, 172)


def stage(work, code, i):
    return work / f'products-{code}-{i}.npz'


def inputs(work):
    with np.load(work / 'dispatch-sample-L.npz', allow_pickle=False) as data:
        return data['x'], data['tau']


def separated(a, b):
    assert a.dtype == b.dtype == np.complex64
    z = np.empty_like(a)
    z.real = a.real*b.real - a.imag*b.imag
    z.imag = a.real*b.imag + a.imag*b.real
    return z


def build(work, code):
    d.environment(code)
    d.validate(work)
    s, e = trace.s, trace.e
    with np.load(work / f'dispatch-sample-{code}.npz', allow_pickle=False) as old:
        expected = old['common']
    np.savez(work / f'filters-{code}.npz', omega=s._OMEGA, bank=s._BANK,
             omega2=e.W, indices=e.K, bank2=e.BANK)
    for i, (x, tau) in enumerate(zip(*inputs(work))):
        a = trace.trace(x, tau)
        a['features'] = d.cc.variable.search(x, tau)
        assert d.cc.digest(a['features']) == d.cc.digest(expected[i])
        z = a['fft']*a['phase']
        np.testing.assert_array_equal(z, a['shifted'])
        a['separate'] = separated(a['fft'], a['phase'])
        q = s._SIZE
        a['low'] = z[:, None, :, :q]*s._BANK[None, :, None, :q]
        a['high'] = z[:, None, :, q:-1]*s._BANK[None, :, None, q:-1]
        np.testing.assert_array_equal(a['low'] + a['high'], a['folded'])
        a['product2'] = a['selected']*a['phase2']
        a['separate2'] = separated(a['selected'], a['phase2'])
        a['sum2'] = a['product2'].sum(axis=1)
        np.testing.assert_array_equal(a['sum2']/2., a['direct'])
        np.savez(stage(work, code, i), **a)


def swap(work, code):
    d.environment(code)
    donor = 'D' if code == 'L' else 'L'
    store = {k: [] for k in ('self', 'waves', 'beams', 'both')}
    for i, (x, tau) in enumerate(zip(*inputs(work))):
        with np.load(stage(work, code, i), allow_pickle=False) as a, \
                np.load(stage(work, donor, i), allow_pickle=False) as b:
            for k, w, h in [('self', a, a), ('waves', b, a),
                            ('beams', a, b), ('both', b, b)]:
                z = trace.substitute(x, tau, w['waves'], h['beams'])
                if k == 'self':
                    assert d.cc.digest(z) == d.cc.digest(a['features'])
                store[k].append(z)
    np.savez(work / f'swaps-{code}.npz', **{k: np.stack(v) for k, v in store.items()})


def check(work):
    d.environment('L')
    counts = {}

    def add(key, a, b):
        assert a.shape == b.shape and a.dtype == b.dtype
        assert np.isfinite(a).all() and np.isfinite(b).all()
        changed, total, byte_only = counts.get(key, (0, 0, 0))
        n = int(np.count_nonzero(a != b))
        # Count entries with different bytes, including different signs of zero.
        raw = np.dtype(('V', a.itemsize))
        m = int(np.count_nonzero(a.ravel().view(raw) != b.ravel().view(raw)))
        assert m >= n
        counts[key] = (changed + n, total + a.size, byte_only + m - n)

    def compare(p, q):
        with np.load(p, allow_pickle=False) as a, np.load(q, allow_pickle=False) as b:
            for k in a.files:
                add(k, a[k], b[k])
            if 'shifted' in a.files:
                for code, z in [('L', a), ('D', b)]:
                    add(code + '-split', z['shifted'], z['separate'])
                    add(code + '-split2', z['product2'], z['separate2'])

    compare(work / 'filters-L.npz', work / 'filters-D.npz')
    for i in range(8):
        compare(stage(work, 'L', i), stage(work, 'D', i))
    assert counts['features'][:2] == (15436, 27520)
    for code, donor in [('L', 'D'), ('D', 'L')]:
        with np.load(work / f'swaps-{code}.npz', allow_pickle=False) as a, \
                np.load(work / f'swaps-{donor}.npz', allow_pickle=False) as b:
            for k in a.files:
                z = a[k]
                assert z.shape == (8, 20, 172)
                for j, (lo, hi) in enumerate(zip(BLOCKS, BLOCKS[1:])):
                    label = 'baseline' if k == 'self' else k
                    add(f'{code}-{label}-{j}', z[..., lo:hi], b['self'][..., lo:hi])
    print('stage numeric_changes total byte_only')
    for key, row in counts.items():
        print(key, *row)
    d.cc.write(work / 'products.json', counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('step', choices=['L', 'D', 'swap', 'check'])
    p.add_argument('code', nargs='?', choices=['L', 'D'])
    p.add_argument('work', type=Path)
    args = p.parse_args()
    if args.step == 'swap':
        if not args.code:
            p.error('swap requires a runtime')
        swap(args.work, args.code)
    elif args.code:
        p.error('unexpected runtime')
    elif args.step == 'check':
        check(args.work)
    else:
        build(args.work, args.step)
