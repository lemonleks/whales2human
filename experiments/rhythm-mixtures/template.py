"""Cross the physical and assumed fourth competing clock, on identical inputs."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
from hashlib import sha256
import json
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np
import scipy
import audit
import d3
import independent
import score
import shift
import template_audit

HERE = Path(__file__).resolve().parent
SPLITS = {'check': (72642211, 8), 'dev': (72642251, 400)}
OFFSETS = (0, -16, 64)


def versions():
    hashes = json.loads(shift.versions())
    for name in ('template-plan.md', 'template.py', 'template_audit.py'):
        hashes[name] = sha256((HERE/name).read_bytes()).hexdigest()
    return json.dumps(hashes, sort_keys=True)


def waveform(split, i):
    # Reuse the audited generator, restricting its displacement list and
    # switching to disjoint streams. No clock settings enter the raw reader.
    saved = shift.SPLITS, shift.SHIFTS
    try:
        shift.SPLITS, shift.SHIFTS = SPLITS, OFFSETS
        windows, truth, _ = shift.make(split, i)
        # The earlier five-condition study returned a 150-element shuffle.
        # Draw this experiment's permutation directly from the same stream key.
        assert len(windows) == 90
        rng = np.random.Generator(np.random.PCG64([SPLITS[split][0]+5, i]))
        order = rng.permutation(len(windows))
        assert np.array_equal(np.sort(order), np.arange(90))
        return windows, truth, order
    finally:
        shift.SPLITS, shift.SHIFTS = saved


def read(raw, assumed):
    original = d3.OTHER
    assert tuple(original) == (0, 656, 1488, 2240, 3200)
    try:
        d3.OTHER = original.copy()
        d3.OTHER[3] += assumed
        return d3.read(raw, [('B', 4.25)])[0]
    finally:
        d3.OTHER = original


def process(job):
    split, i = job
    x, truth, order = waveform(split, i)
    y = np.full((3, 90), -9, dtype='i1')
    missing = np.zeros_like(y)
    t = np.full((3, 90, 5), -1, dtype='i2')
    owners = np.zeros_like(t)
    for k, ids in enumerate(order.reshape(3, 30)):
        raw = x[ids]
        raw.setflags(write=False)
        before = d3.strengths(raw)
        for m, assumed in enumerate(OFFSETS):
            label, stamps, slots, margins, other = read(raw, assumed)
            assert np.array_equal(before, d3.strengths(raw))
            assert int(d3.OTHER[3]) == 2240
            y[m, ids], t[m, ids] = label, stamps
            missing[m, ids], owners[m, ids] = slots, other
            count = 30 if split == 'check' else (4 if k == 0 else 0)
            for j in range(count):
                a, b, c, g = template_audit.read(raw[j], assumed)
                assert (a, b, c) == (label[j], tuple(stamps[j]), slots[j]), (i, k, j, m)
                if a != -1:
                    assert np.isclose(g, margins[j], rtol=0, atol=1e-8)
                    groups = template_audit._groups(independent._peaks(raw[j]), assumed)
                    assert tuple(sorted(v for v in other[j] if v)) == (groups[0][2] if groups else ())
    assert (y >= -2).all() and np.array_equal(y == -2, missing > 0)
    return y, t, missing, owners, truth


def run(split):
    frozen = versions()
    path = HERE/('template-'+split+'.npz')
    if path.exists():
        raise FileExistsError('Retain the archive. Replay in a clean copy.')
    if split == 'dev':
        with np.load(HERE/'template-check.npz', allow_pickle=False) as archive:
            assert str(archive['versions']) == frozen
    n = SPLITS[split][1]
    print(sys.version, np.__version__, scipy.__version__, split, n, flush=True)
    records = []
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for i, record in enumerate(workers.imap(process, [(split, j) for j in range(n)]), 1):
            records.append(record)
            if i % 50 == 0 or i == n:
                print(i, 'backgrounds', 90*i, 'windows', flush=True)
    assert len(records) == n and versions() == frozen
    data = {}
    for j, field in enumerate(('y', 't', 'missing', 'owners')):
        v = np.stack([r[j] for r in records], axis=1)
        data[field] = v.reshape((3, n, 3, 30)+v.shape[3:])
    np.savez_compressed(path, versions=frozen, truth=np.stack([r[4] for r in records]), **data)


def resample(n):
    rng = np.random.Generator(np.random.PCG64(72642291))
    weights = np.zeros((10000, n), dtype=float)
    for parity in (0, 1):
        ids = rng.integers(0, n//2, (10000, n//2))
        np.add.at(weights, (np.arange(10000)[:, None], 2*ids+parity), 1)
    assert (weights[:, ::2].sum(1) == n//2).all() and (weights.sum(1) == n).all()
    return weights


def summarize():
    with np.load(HERE/'template-dev.npz', allow_pickle=False) as data:
        assert str(data['versions']) == versions()
        y, t, d, h, truth = (data[k] for k in ('y', 't', 'missing', 'owners', 'truth'))
    n = SPLITS['dev'][1]
    assert y.shape == (3, n, 3, 30)
    weights = resample(n)
    keys = score.KEYS+['partial_f4', 'partial_r4', 'partial_f', 'partial_r',
                       'near_f4', 'miss4_f', 'miss4_r']
    rows = [shift.csvrow(['actual', 'template', 'family']+keys+['failures'])]
    rates = ['actual,template,family,metric,num,den,pct,lo,hi']
    effects = ['actual,template,family,metric,pp,lo,hi,low_level,high_level,loo_min,loo_max']
    primary = []
    for j, actual in enumerate(OFFSETS):
        for m, assumed in enumerate(OFFSETS):
            labels = y[m, :, j]
            v, scalar = shift.counts(labels, t[m, :, j], d[m, :, j], h[m, :, j], truth)
            v.update(miss4_f=labels[:, [9, 19]] >= 0, miss4_r=labels[:, [14, 24]] >= 0)
            assert np.array_equal(v['miss4'], v['miss4_f']*1+v['miss4_r'])
            book = shift.metrics(v)
            if m == 0:
                old, ref, control = scalar, v['pairs'], book
            v.update(lost=ref & ~v['pairs'], gained=~ref & v['pairs'])
            for q, family in enumerate(shift.FAMILIES):
                row = {k: int(v[k][:, q].sum()) for k in keys}
                delta = [int(a)-int(b) for a, b in zip(scalar[:, q], old[:, q])]
                assert row['lost'] == delta.count(-1) and row['gained'] == delta.count(1)
                _, flags = audit.assess(row, n)
                rows.append(shift.csvrow([actual, assumed, family]+[row[k] for k in keys]+[
                    '+'.join(sorted(flags)) or 'pass']))
            for k in ('miss4', 'pairs', 'partial_f4', 'partial_r4', 'false', 'swap', 'abstain'):
                den = n*(10 if k == 'false' else 2 if k in ('swap', 'miss4', 'abstain') else 1)
                interval = shift.stats(book[k], weights)
                diff = book[k]-control[k]
                label = k
                if k in ('miss4', 'partial_f4'):
                    label = 'reduction_'+k
                    diff = -diff
                change = shift.stats(diff, weights)
                if j == m and m and k in ('miss4', 'pairs', 'partial_f4'):
                    primary.append(change[1])
                for q, family in enumerate(shift.FAMILIES):
                    num = round(interval[q, 0]*den/100)
                    rates.append(shift.csvrow([actual, assumed, family, k, num, den]+[
                        f'{z:.8f}' for z in interval[q, :3]]))
                    effects.append(shift.csvrow([actual, assumed, family, label]+[
                        f'{z:.8f}' for z in change[q]]))
    second = template_audit.audit(y, t, d, truth)
    np.testing.assert_allclose(primary, second, rtol=0, atol=1e-10)
    score.save('template-counts.txt', rows)
    score.save('template-rates.txt', rates)
    score.save('template-effects.txt', effects)
    print('Matched versus fixed zero template within actual -16 then +64')
    print('Rows for each are omission error reduction, pair change and forward flag reduction')
    print(np.array(primary))
    print(len(rows)-1, 'cells reconciled')


if __name__ == '__main__':
    assert __debug__ and sys.argv[1:] in (['check'], ['dev'], ['score'])
    if sys.argv[1] == 'score':
        summarize()
    else:
        run(sys.argv[1])
