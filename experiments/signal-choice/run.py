"""Create local predictions without sending metadata to the readers."""
from multiprocessing import Pool
from pathlib import Path
import hashlib
import json
import os
import sys

for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[k] = '1'
import numpy as np
import scipy
import estimate
import cross_reader
import spatial
import panel_choice as panel
import check_choice

HERE = Path(__file__).resolve().parent
CUTS = (9.578217818093421, 4.067604818211759, 3.0497654088313206)
GRID = ('U25','U35','U45','C25','C35','C45')


def hashes():
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted([HERE/'plan.md', *HERE.glob('*.py')])}


def target_slope(x, b, r):
    idx = [0, 1, 2, 4]
    stamps = np.where(((b[:, idx] > 0).sum(1) >= 3)[:, None], b, r)[:, idx]
    present = stamps > 0
    z = spatial.phasors(x, np.maximum(stamps, 7))*present[:, :, None]
    cross = (z[:, :, 1:]*z[:, :, :-1].conj()).sum((1, 2))
    valid = (present.sum(1) >= 3) & (cross != 0)
    return np.where(valid, np.clip(1.-np.angle(cross)/spatial.W, .65, 1.35), np.nan)


def choose(method, labels, dr, dt):
    assert method in GRID
    b, r, s = labels
    wide = np.abs(dt-dr) >= int(method[1:]) / 100
    agree = (b == r) & (b == s)
    abstain = (method[0] == 'C') & np.isfinite(dr) & (b >= 0) & ~agree
    return np.where(wide, 2, np.where(abstain, -1, 0)).astype(np.int8)


def batch(x, sample):
    _, beam, span, ties = estimate.choose(*estimate.endpoints(x))
    d = estimate.read_at(x, CUTS, beam, span, ties)
    d.update(beam=beam, span=span, tie=ties)
    y = d['label'][:, 1]
    stamps = np.where(y[:, None] >= 0, d['time'], -1)
    out, dr = spatial.read(x)
    dt = target_slope(x, out[0][1], out[1][1])
    if sample:
        alt = cross_reader.read(x[:sample], CUTS)
        for k, item in alt.items():
            np.testing.assert_array_equal(d[k][:sample], item)
        for i in range(sample):
            ref, rival, target = check_choice.signal(x[i])
            np.testing.assert_allclose([dr[i], dt[i]], [rival, target],
                                       rtol=0, atol=1e-10, equal_nan=True)
            for original, (label, t, miss, margin) in zip(ref, out, strict=True):
                assert original[:3] == (label[i], tuple(t[i]), miss[i])
                if label[i] != -1:
                    np.testing.assert_allclose(original[3], margin[i], rtol=0, atol=1e-8)
    return (np.stack([y]+[row[0] for row in out]),
            np.stack([stamps]+[row[1] for row in out]), dr, dt)


def group(args):
    split, i = args
    raw, truth, slopes, order = panel.make(split, i)
    rows = raw.reshape(-1, 4, 4096)
    y = np.full((4, len(rows)), -9, dtype='i1')
    t = np.full(y.shape+(5,), -1, dtype='i2')
    dr, dt = np.empty((2, len(rows)))
    for k, ix in enumerate(np.array_split(order, 12)):
        sample = len(ix) if split == 'check' else 4 if not k else 0
        y[:, ix], t[:, ix], dr[ix], dt[ix] = batch(rows[ix], sample)
    assert np.all((y >= -2) & (y <= 3))
    assert np.all((t > 0).sum(-1) == np.where(y >= 0, 5, np.where(y == -2, 4, 0)))
    assert np.all(np.diff(t[y >= 0], axis=1) > 0)
    return dict(y=y.reshape(4, -1, 30), t=t.reshape(4, -1, 30, 5),
                dr=dr.reshape(-1, 30), dt=dt.reshape(-1, 30),
                truth=truth, slopes=slopes)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    split, = sys.argv[1:]
    n = panel.N[split]
    target = HERE/(split+'.npz')
    if target.exists():
        raise FileExistsError(target)
    if split != 'check':
        assert (HERE/'check.npz').exists()
    if split == 'test':
        rule = json.loads((HERE/'selection.txt').read_text('ascii'))
        assert rule['hashes'] == hashes() and rule['winner'] in GRID
    print(split,n,sys.version.split()[0],np.__version__,scipy.__version__,flush=True)
    records = []
    with Pool(min(6, os.cpu_count() or 1)) as workers:
        for record in workers.imap(group, [(split, i) for i in range(n)]):
            records.append(record)
            if len(records) % 20 == 0 or len(records) == n:
                print(len(records), 'of', n, 'groups checked', flush=True)
    arrays = {k:np.stack([r[k] for r in records], axis=int(k in ('y','t')))
              for k in records[0]}
    with target.open('xb') as f:
        np.savez_compressed(f, modes=panel.MODES, names=['D2','B','R','S'], **arrays)
    print(split,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
