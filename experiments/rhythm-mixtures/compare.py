"""Blinded synthetic comparison, one invocation per disjoint split."""
from pathlib import Path
from multiprocessing import Pool
from hashlib import sha256
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import sys
import time
import json
import numpy as np
import scipy
import panels
import estimate
import cross_reader
import d3
import independent

HERE = Path(__file__).resolve().parent
CUTS = (9.578217818093421, 4.067604818211759, 3.0497654088313206)


def locks():
    names = ('plan.md', 'decisions.md', 'panels.py', 'scenes.py', 'estimate.py',
             'cross_reader.py', 'd3.py', 'independent.py', 'compare.py', 'score.py', 'recount.py')
    return {f: sha256((HERE/f).read_bytes()).hexdigest() for f in names}


def baseline(raw):
    _, b, span, ties = estimate.choose(*estimate.endpoints(raw))
    result = estimate.read_at(raw, CUTS, b, span, ties)
    result.update(beam=b, span=span, tie=ties)
    alt = cross_reader.read(raw, CUTS)
    for k in alt:
        assert np.array_equal(result[k], alt[k]), ('D2', k)
    label = result['label'][:, 1]
    t = np.where(label[:, None] >= 0, result['time'], -1)
    return label, t, np.zeros(len(raw), int)


def audit(raw, request, batch, count):
    for (m, f), (label, times, missing, margin, _) in zip(request, batch):
        for j in range(count):
            y, t, d, g = independent.read(raw[j], m, f)
            assert (y, t, d) == (label[j], tuple(times[j]), missing[j]), (m, f, j, y, label[j], t, times[j])
            if y != -1:
                assert np.isclose(g, margin[j], rtol=0, atol=1e-8), (m, f, g, margin[j])


def process(job):
    split, i, request = job
    raw, truth, shuffle = panels.make(split, i)
    windows = raw.reshape(-1, 4, 4096)
    labels = np.full((1+len(request), 360), -9, dtype='i1')
    times = np.full(labels.shape+(5,), -1, dtype='i2')
    gaps = np.zeros(labels.shape, dtype='i1')
    margins = np.zeros(labels.shape, dtype='f4')
    owners = np.zeros(labels.shape+(5,), dtype='i2')
    for k, idx in enumerate(np.array_split(shuffle, 8)):
        x = windows[idx]
        labels[0, idx], times[0, idx], gaps[0, idx] = baseline(x)
        batch = d3.read(x, request)
        if k == 0:
            audit(x, request, batch, 12 if split == 'check' else 2)
            if split == 'check':
                for a, b in zip(batch, d3.read(x[:1], request)):
                    for u, v in zip(a, b):
                        np.testing.assert_array_equal(u[:1], v)
        for j, (y, t, d, g, h) in enumerate(batch, 1):
            labels[j, idx], times[j, idx], gaps[j, idx] = y, t, d
            margins[j, idx], owners[j, idx] = np.where(y == -1, 0, g), h
    assert (labels >= -2).all() and np.array_equal(labels == -2, gaps > 0)
    return labels, times, gaps, margins, owners, truth


def setup(split):
    if split in ('check', 'cal'):
        return [(m, f) for m in 'ABC' for f in d3.FLOORS]
    name = 'calibration' if split == 'dev' else 'selection'
    cfg = json.loads((HERE/(name+'.txt')).read_text(encoding='ascii'))
    assert locks() == cfg['hashes'], 'Reader or protocol changed'
    chosen = cfg['readers']
    assert len(chosen) == (3 if split == 'dev' else 1)
    return [tuple(v) for v in chosen]


def run(split):
    assert __debug__ and split in panels.N
    out = HERE/(split+'.npz')
    if out.exists():
        raise FileExistsError('Retain the original archive. Use a clean copy for a replay.')
    frozen = locks()
    req = setup(split)
    print(sys.version, 'NumPy', np.__version__, 'SciPy', scipy.__version__, split, req, flush=True)
    names = ['D2']+[m+format(f, '.2f') for m, f in req]
    n = panels.N[split]
    records = []
    start = time.monotonic()
    with Pool(min(5, os.cpu_count() or 1)) as workers:
        for i, record in enumerate(workers.imap(process, [(split, j, req) for j in range(n)]), 1):
            records.append(record)
            if i % 25 == 0 or i == n:
                print(i, 'backgrounds', 360*i, 'windows', round(time.monotonic()-start, 1), 's', flush=True)
    assert len(records) == n and locks() == frozen and setup(split) == req
    arrays = {}
    for j, field in enumerate(('labels', 'times', 'missing', 'margin', 'owners')):
        v = np.stack([r[j] for r in records], axis=1)
        arrays[field] = v.reshape((len(names), n, 12, 30)+v.shape[3:])
    np.savez_compressed(out, methods=np.array(names), truth=np.stack([r[5] for r in records]),
                        hashes=json.dumps(frozen, sort_keys=True), **arrays)


if __name__ == '__main__':
    run(sys.argv[1])
