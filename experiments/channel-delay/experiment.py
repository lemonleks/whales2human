"""One fixed synthetic panel. Run check, test, then score with assertions enabled."""
from pathlib import Path
from multiprocessing import Pool
import hashlib
import os
import sys

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'

import numpy as np
import scipy
import d3
import signals
import spatial
import spatial_audit

ROOT = Path(__file__).resolve().parent
SPLITS = {'check': (83643101, 8), 'test': (83643151, 400)}


def verify(x, out, d, full):
    if full:
        original = d3.read(x, [('B', 4.25)])[0]
        for j in range(3):
            np.testing.assert_array_equal(out[0][j], original[j])
    for i, row in enumerate(x if full else x[:4]):
        expected, estimate = spatial_audit.read(row)
        np.testing.assert_allclose(d[i], estimate, atol=1e-10, rtol=0, equal_nan=True)
        for actual, ref in zip(out, expected, strict=True):
            y, t, k, margin = actual
            assert (int(y[i]), tuple(t[i]), int(k[i])) == ref[:3]
            if y[i] != -1:
                np.testing.assert_allclose(margin[i], ref[3], rtol=0, atol=1e-8)


def group(args):
    split, i = args
    check = split == 'check'
    raw, truth, slopes, order = signals.make(SPLITS[split][0], i, check=True)
    x = raw.reshape(-1, 4, 4096)
    y = np.empty((3, len(x)), np.int8)
    t = np.empty((*y.shape, 5), np.int16)
    slot = np.empty_like(y)
    delay = np.empty(len(x))
    for j in range(0, len(x), 30):
        ix = order[j:j+30]
        data = x[ix]
        out, d = spatial.read(data)
        if check or j == 0:
            verify(data, out, d, check)
        delay[ix] = d
        for m, (labels, times, missing, _) in enumerate(out):
            y[m, ix], t[m, ix], slot[m, ix] = labels, times, missing
        assert np.array_equal(y[:, ix], np.stack([r[0] for r in out]))
    shape = (3, len(signals.MODES), 30)
    return dict(labels=y.reshape(shape), times=t.reshape(*shape, 5),
                slot=slot.reshape(shape), delay=delay.reshape(shape[1:]),
                truth=truth, slopes=slopes, order=order)


def run(split):
    _, n = SPLITS[split]
    print(split, n, sys.version.split()[0], np.__version__, scipy.__version__, flush=True)
    target = ROOT/(split+'.npz')
    if target.exists():
        raise FileExistsError(target)
    rows = []
    with Pool(min(6, os.cpu_count() or 1)) as workers:
        for i, result in enumerate(workers.imap(group, [(split, k) for k in range(n)])):
            rows.append(result)
            if (i+1) % 40 == 0 or i+1 == n:
                print(i+1, 'groups checked', flush=True)
    arrays = {k: np.stack([row[k] for row in rows], axis=int(k in ('labels','times','slot')))
              for k in rows[0]}
    with target.open('xb') as f:
        np.savez_compressed(f, methods=list('BRS'), modes=signals.MODES, **arrays)
    print('sha256', hashlib.sha256(target.read_bytes()).hexdigest(), flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    arg, = sys.argv[1:]
    if arg in SPLITS:
        if arg == 'test':
            assert (ROOT/'check.npz').is_file()
        run(arg)
    elif arg in ('baseline', 'score'):
        import report
        report.summarize(ROOT, arg == 'baseline')
    else:
        raise ValueError(arg)


if __name__ == '__main__':
    main()
