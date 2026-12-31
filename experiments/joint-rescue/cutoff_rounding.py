"""Check rounding models on saved Linux complex64 products. See cutoff-rounding.md."""
from itertools import product
from pathlib import Path
import json
import os
import sys

for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[name] = '1'

import numpy as np


def add(x, y):
    """Round x+y once to binary32, checking for a binary64 midpoint tie."""
    assert x.dtype == y.dtype == np.float64
    s = x + y
    b = s - x
    # TwoSum gives the signed low part of x+y in binary64.
    low = (x - (s - b)) + (y - b)
    r = s.astype(np.float32)
    assert np.isfinite(r).all()
    # Double rounding can matter only if s is exactly a binary32 midpoint
    # and the residual points away from the tentative even answer.
    test = ((s > r) & (low > 0)) | ((s < r) & (low < 0))
    if test.any():
        h, t = s[test], r[test]
        side = np.where(h > t, np.float32(np.inf), np.float32(-np.inf))
        other = np.nextafter(t, side)
        mid = (other.astype('d') + t) * .5
        r[test] = np.where(h == mid, other, t)
    return r


def orders(x, y):
    # Both terms are exact products of binary32 inputs.
    p, q = x.astype('f').astype('d'), y.astype('f').astype('d')
    return {'S': add(p, q), 'X': add(x, q), 'Y': add(p, y)}


def unit_tests():
    u = 2.**-23
    x = np.array([1+u/2, 1+u/2, 1+3*u/2, 1+3*u/2, 1., -0., 0.])
    y = np.array([0., 2.**-60, 0., -2.**-60, -1., -0., -0.])
    expected = np.array([1., 1+u, 1+2*u, 1+u, 0., -0., 0.], dtype='f')
    assert add(x, y).tobytes() == expected.tobytes()
    assert add(-x[:4], -y[:4]).tobytes() == (-expected[:4]).tobytes()
    a = np.array([(1+u)*(1-u)])
    b = np.array([-1.])
    assert [v.item() for v in orders(a, b).values()] == [0., -u*u, 0.]
    assert [v.item() for v in orders(b, a).values()] == [0., 0., -u*u]


def check(work, keys, total, changed):
    pairs = [''.join(v) for v in product('SXY', repeat=2)]
    out = {k: dict.fromkeys(pairs, 0) for k in ('L', 'D', 'L_zero', 'D_zero', 'mask')}
    parts = dict.fromkeys(('L_real', 'L_imag', 'D_real', 'D_imag'))
    parts = {k: dict.fromkeys('SXY', 0) for k in parts}
    observed = np.zeros(5, np.int64)
    for i in range(8):
        def read(code):
            with np.load(work / f'products-{code}-{i}.npz', allow_pickle=False) as f:
                return [f[k] for k in keys]
        a, b, left = read('L')
        c, d, right = read('D')
        for v in (a, b, c, d, left, right):
            assert v.dtype == np.complex64 and v.shape == left.shape and np.isfinite(v).all()
        assert a.tobytes() == c.tobytes() and b.tobytes() == d.tobytes()
        ar, ai, br, bi = [v.astype('d') for v in (a.real, a.imag, b.real, b.imag)]
        real = orders(ar*br, -ai*bi)
        imag = orders(ar*bi, ai*br)
        dr, di = left.real != right.real, left.imag != right.imag
        observed += [left.size, dr.sum(), di.sum(), (dr & di).sum(), (dr | di).sum()]
        for key, z in [('L', left), ('D', right)]:
            mx, my, sx, sy = {}, {}, {}, {}
            for k in 'SXY':
                mx[k], my[k] = real[k] != z.real, imag[k] != z.imag
                sx[k] = np.signbit(real[k]) != np.signbit(z.real)
                sy[k] = np.signbit(imag[k]) != np.signbit(z.imag)
                parts[key+'_real'][k] += int(mx[k].sum())
                parts[key+'_imag'][k] += int(my[k].sum())
            for j, k in pairs:
                diff = mx[j] | my[k]
                out[key][j+k] += int(diff.sum())
                out[key+'_zero'][j+k] += int((~diff & (sx[j] | sy[k])).sum())
        for j, k in pairs:
            xr, xi = real[j] != real['S'], imag[k] != imag['S']
            out['mask'][j+k] += int(((dr != xr) | (di != xi)).sum())
    assert observed[0] == total and observed[-1] == changed
    return dict(observed=observed.tolist(), components=parts, **out)


def main(work):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert np.__version__ == '2.3.5' and sys.version_info[:3] == (3, 12, 16)
    unit_tests()
    steer = check(work, ['fft', 'phase', 'shifted'], 1352320, 583546)
    echo = check(work, ['selected', 'phase2', 'product2'], 860800, 377457)
    common = [k for k in steer['L'] if all(v['L'][k] == v['D']['SS'] == v['mask'][k] == 0
                                           for v in (steer, echo))]
    print(json.dumps(dict(steer=steer, echo=echo, common=common), allow_nan=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
