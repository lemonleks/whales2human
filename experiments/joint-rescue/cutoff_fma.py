"""One Linux NumPy setting on fixed synthetic inputs. See cutoff-fma-plan.md."""
from pathlib import Path
import os
import platform
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_products as p
from cutoff_products import d, trace
import numpy as np


def compare(counts, name, x, y):
    assert x.shape == y.shape and x.dtype == y.dtype
    assert np.isfinite(x).all() and np.isfinite(y).all()
    # Numeric changes and additional signed-zero-only changes.
    n = int(np.count_nonzero(x != y))
    raw = np.dtype(('V', x.itemsize))
    b = int(np.count_nonzero(x.ravel().view(raw) != y.ravel().view(raw)))
    assert b >= n
    # Second count using real components and sign bits.
    diff, sign = x.real != y.real, np.signbit(x.real) != np.signbit(y.real)
    if np.iscomplexobj(x):
        diff |= x.imag != y.imag
        sign |= np.signbit(x.imag) != np.signbit(y.imag)
    assert n == int(diff.sum()) and b-n == int((sign & ~diff).sum())
    a, size, z = counts.get(name, [0, 0, 0])
    counts[name] = [a+n, size+x.size, z+b-n]


def columns(counts, key, a, b):
    compare(counts, key, a, b)
    for j, (lo, hi) in enumerate(zip(p.BLOCKS, p.BLOCKS[1:])):
        compare(counts, key+str(j), a[:, lo:hi], b[:, lo:hi])


def flags(work, code):
    if code in ('L', 'D'):
        return d.environment(code)
    assert code == 'F' and os.environ['NPY_DISABLE_CPU_FEATURES'] == 'FMA3'
    assert (platform.system(), platform.machine(), platform.python_version()) == (
        'Linux', 'x86_64', '3.12.16')
    assert (np.__version__, d.cc.scipy.__version__, d.cc.sklearn.__version__) == (
        '2.3.5', '1.17.0', '1.8.0')
    enabled = {k for k, v in np._core._multiarray_umath.__cpu_features__.items() if v}
    previous = set(d.cc.read(work/'fma-L.json')['flags'])
    assert 'FMA3' in previous and enabled == previous - {'FMA3'}
    assert {'AVX', 'F16C', 'AVX2'} <= enabled
    assert d.cc.read(work/'fma-D.json')['flags'] == d.cc.read(work/'dispatch-build.json')['flags']
    return sorted(enabled)


def compute(x, tau):
    a = trace.trace(x, tau)
    a['features'] = d.cc.variable.search(x, tau)
    z = a['fft']*a['phase']
    assert z.tobytes() == a['shifted'].tobytes()
    q = trace.s._SIZE
    a['low'] = z[:, None, :, :q]*trace.s._BANK[None, :, None, :q]
    a['high'] = z[:, None, :, q:-1]*trace.s._BANK[None, :, None, q:-1]
    a['product2'] = a['selected']*a['phase2']
    a['sum2'] = a['product2'].sum(axis=1)
    assert (a['low']+a['high']).tobytes() == a['folded'].tobytes()
    assert (a['sum2']/2.).tobytes() == a['direct'].tobytes()
    own = trace.substitute(x, tau, a['waves'], a['beams'])
    assert own.tobytes() == a['features'].tobytes()
    return a


def run(work, code):
    options = flags(work, code)
    old = d.validate(work)
    if code == 'D':
        assert options == old['flags']
    refs = 'LD' if code == 'F' else code
    counts = {ref: {} for ref in refs}
    constants = dict(omega=trace.s._OMEGA, bank=trace.s._BANK, omega2=trace.e.W,
                     indices=trace.e.K, bank2=trace.e.BANK)
    for ref in refs:
        with np.load(work/f'filters-{ref}.npz', allow_pickle=False) as archive:
            for k, v in constants.items():
                compare(counts[ref], k, v, archive[k])
    baseline = {}
    waves, delays = p.inputs(work)
    assert waves.shape == (8, 20, 4, 4096) and delays.shape == (8, 20, 4)
    for i, (x, tau) in enumerate(zip(waves, delays, strict=True)):
        a = compute(x, tau)
        for ref in refs:
            with np.load(p.stage(work, ref, i), allow_pickle=False) as saved:
                for k, v in a.items():
                    if k == 'features':
                        columns(counts[ref], k, v, saved[k])
                    else:
                        compare(counts[ref], k, v, saved[k])
                if code == 'F' and ref == 'D':
                    changed = trace.substitute(x, tau, saved['waves'], saved['beams'])
                    columns(counts[ref], 'substitution', changed, saved['features'])
                    with np.load(p.stage(work, 'L', i), allow_pickle=False) as left:
                        for k in ('shifted', 'product2', 'features'):
                            compare(baseline, k, left[k], saved[k])
    if code in ('L', 'D'):
        assert all(n == z == 0 for n, _, z in counts[code].values()), counts
    else:
        assert baseline == dict(shifted=[583546, 1352320, 0],
                                product2=[377457, 860800, 0], features=[15436, 27520, 0])
        for rows in counts.values():
            assert all(rows[k][0] == rows[k][2] == 0 for k in ('fft', 'phase', 'selected', 'phase2'))
    d.cc.write(work/f'fma-{code}.json', dict(flags=options, counts=counts, baseline=baseline))
    print(code, 'completed', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run(Path(sys.argv[2]), sys.argv[1])
