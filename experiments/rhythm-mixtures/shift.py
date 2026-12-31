"""T-5146. One-pulse displacement on new paired development backgrounds."""
from pathlib import Path
from hashlib import sha256
from multiprocessing import Pool
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import json
import sys
import numpy as np
import scipy
import scenes
import d3
import independent
import compare
import score
import shift_audit
import audit

HERE = Path(__file__).resolve().parent
SPLITS = {'check': (72642021, 8), 'dev': (72642061, 512)}
SHIFTS = (0, -64, -16, 16, 64)
REQUEST = [('B', 4.25), ('A', 4.25)]
FAMILIES = ('W2', 'P5')


def versions():
    assert compare.setup('test') == REQUEST[:1]
    files = ('shift-plan.md', 'shift.py', 'shift_audit.py', 'selection.txt', 'audit.py')
    return json.dumps({**compare.locks(), **{
        f: sha256((HERE/f).read_bytes()).hexdigest() for f in files}}, sort_keys=True)


def make(split, i):
    key, n = SPLITS[split]
    assert 0 <= i < n
    scenes.SEED['shift'] = key
    base, pulse, clocks, rng = scenes.background('shift', i)
    truth = clocks[2]
    start = int(truth[0, 0])
    source = np.random.Generator(np.random.PCG64([key+4, i]))
    source.integers(64, 129)
    other = scenes.waves(scenes.parameters(source, int(source.integers(2))))
    packets = []
    center = start+2304
    for shift in SHIFTS:
        bg = base[scenes.LAG.index(-1)].copy()
        scenes.add(bg, start+np.array([64, 720, 1552, 2304+shift, 3264]), other)
        if shift == 0:
            assert np.array_equal(bg, base[scenes.LAG.index(4)])
        x = scenes.windows(bg, pulse, truth, i < 8)
        if i < 8:
            check, times = shift_audit.rebuild(i, key, shift)
            assert np.array_equal(check, x) and np.array_equal(times, truth[:4])
        if shift:
            for ch, off in enumerate(other[0]):
                where = np.arange(4096)-center-off
                outside = (abs(where) > 18) & (abs(where-shift) > 18)
                assert np.array_equal(x[:, ch, outside], packets[0][:, ch, outside])
                assert not np.array_equal(x[0, ch], packets[0][0, ch])
        packets.append(x)
    return np.concatenate(packets), truth[:4], rng.permutation(150)


def process(job):
    split, i = job
    x, truth, order = make(split, i)
    y = np.full((2, 150), -9, dtype='i1')
    missing = np.zeros_like(y)
    t = np.full((2, 150, 5), -1, dtype='i2')
    owners = np.zeros_like(t)
    for k, ids in enumerate(order.reshape(5, 30)):
        raw = x[ids]
        output = d3.read(raw, REQUEST)
        for m, (label, clocks, slot, margin, other) in enumerate(output):
            y[m, ids], t[m, ids] = label, clocks
            missing[m, ids], owners[m, ids] = slot, other
            count = 30 if split == 'check' else (4 if k == 0 else 0)
            for j in range(count):
                a, b, c, gap = independent.read(raw[j], *REQUEST[m])
                assert (a, b, c) == (label[j], tuple(clocks[j]), slot[j]), (i, k, j, m)
                if a != -1:
                    assert np.isclose(gap, margin[j], rtol=0, atol=1e-8)
    assert (y >= -2).all() and np.array_equal(y == -2, missing > 0)
    assert not owners[1].any()
    return y, t, missing, owners, truth


def run(split):
    frozen = versions()
    path = HERE/('shift-'+split+'.npz')
    if path.exists():
        raise FileExistsError('Retain the archive. Replay in a clean copy.')
    if split == 'dev':
        with np.load(HERE/'shift-check.npz', allow_pickle=False) as archive:
            assert str(archive['versions']) == frozen
    n = SPLITS[split][1]
    print(sys.version, np.__version__, scipy.__version__, split, n, flush=True)
    records = []
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for i, record in enumerate(workers.imap(process, [(split, j) for j in range(n)]), 1):
            records.append(record)
            if i % 64 == 0 or i == n:
                print(i, 'backgrounds', 150*i, 'windows', flush=True)
    assert len(records) == n and versions() == frozen
    data = {}
    for j, field in enumerate(('y', 't', 'missing', 'owners')):
        v = np.stack([r[j] for r in records], axis=1)
        data[field] = v.reshape((2, n, 5, 30)+v.shape[3:])
    np.savez_compressed(path, versions=frozen, truth=np.stack([r[4] for r in records]), **data)


def counts(y, t, missing, owners, truth):
    n = len(y)
    full = y[:, 2:6]
    stamps = t[:, 2:6]
    issued = full >= 0
    signs = (score.signs(stamps) != score.signs(truth)) & issued[..., None]
    accurate = issued & (abs(score.span(stamps)-score.span(truth)) <= 8)
    right = (full == np.arange(4)) & ~signs.any(2)
    state = np.where(right, 1, 2*issued).reshape(n, 2, 2)
    joint = state @ np.array([3, 1])
    v = {k: joint == j for j, k in enumerate(score.KEYS[-15:-6])}
    v.update(pairs=v['CC'], forward=v['CR'], reverse=v['RC'], wrong=(state == 2).any(2),
             refused=v['RR'], issued_f=issued[:, ::2], issued_r=issued[:, 1::2],
             background=np.repeat((y[:, :1] >= 0), 2, axis=1),
             edges=np.repeat((y[:, 1:2] >= 0), 2, axis=1),
             swap_f=y[:, 26::2] >= 0, swap_r=y[:, 27::2] >= 0,
             partial_f4=missing[:, 2:6:2] == 4, partial_r4=missing[:, 3:6:2] == 4,
             partial_f=full[:, ::2] == -2, partial_r=full[:, 1::2] == -2)
    for key, x in [('right', right), ('span_ok', accurate), ('abstain', ~issued)]:
        v[key] = x.reshape(n, 2, 2).sum(2)
    for j in range(5):
        v['miss'+str(1+j)] = (y[:, 6+j:26:5] >= 0).reshape(n, 2, 2).sum(2)
    for j, key in enumerate(score.KEYS[-6:]):
        v[key] = signs[..., j].reshape(n, 2, 2).sum(2)
    scalar, paired = shift_audit.check_rows(y, t, missing, truth)
    assert np.array_equal(v['pairs'], paired)
    for j in range(2):
        assert {k: int(x[:, j].sum()) for k, x in v.items()} == scalar[j]
    near = (abs(owners[:, 2:6:2]-truth[:, ::2, 3, None]) <= 4).any(2)
    v['near_f4'] = near & v['partial_f4']
    for j in range(2):
        assert sum(any(abs(int(u)-int(q)) <= 4 for u in group) and flag == 4
                   for group, q, flag in zip(owners[:, 2+2*j], truth[:, 2*j, 3],
                                              missing[:, 2+2*j])) == int(v['near_f4'][:, j].sum())
    return v, paired

def resample(n):
    rng = np.random.Generator(np.random.PCG64(72642101))
    w = np.zeros((10000, n), dtype=float)
    for k in (0, 1):
        ids = rng.integers(0, n//2, (10000, n//2))
        np.add.at(w, (np.arange(10000)[:, None], 2*ids+k), 1)
    assert np.all(w[:, ::2].sum(1) == n/2) and np.all(w.sum(1) == n)
    return w


def stats(x, w):
    n = len(x)
    limits = np.percentile(w @ x/n, [2.5, 97.5], axis=0)
    loo = (x.sum(0)-x)/(n-1)
    return 100*np.stack((x.mean(0), *limits, x[::2].mean(0), x[1::2].mean(0),
                         loo.min(0), loo.max(0)), axis=-1)


def metrics(v):
    return {'pairs': v['pairs']*1., 'partial_f4': v['partial_f4']*1.,
            'partial_r4': v['partial_r4']*1., 'miss4': v['miss4']/2,
            'swap': (v['swap_f']*1.+v['swap_r'])/2,
            'false': sum(v['miss'+str(j+1)] for j in range(5))/10,
            'abstain': v['abstain']/2}


def csvrow(fields):
    return ','.join(str(x) for x in fields)


def summarize():
    with np.load(HERE/'shift-dev.npz', allow_pickle=False) as archive:
        assert str(archive['versions']) == versions()
        y, t, missing, owners, truth = (archive[k] for k in ('y', 't', 'missing', 'owners', 'truth'))
    n = SPLITS['dev'][1]
    assert y.shape == (2, n, 5, 30)
    w = resample(n)
    keys = score.KEYS+['partial_f4', 'partial_r4', 'partial_f', 'partial_r', 'near_f4']
    rows = [csvrow(['method', 'shift', 'family']+keys+['failures'])]
    rates = ['method,shift,family,metric,num,den,pct,lo,hi']
    effects = ['method,shift,family,metric,pp,lo,hi,low_level,high_level,loo_min,loo_max']
    books = {}
    for m, (letter, floor) in enumerate(REQUEST):
        name = f'{letter}{floor:.2f}'
        for j, shift in enumerate(SHIFTS):
            v, scalar = counts(y[m, :, j], t[m, :, j], missing[m, :, j], owners[m, :, j], truth)
            if j == 0:
                ref = v['pairs']
                old = scalar.copy()
            v.update(lost=ref & ~v['pairs'], gained=~ref & v['pairs'])
            totals = {k: a.sum(0) for k, a in v.items()}
            for q in range(2):
                change = [int(now)-int(then) for now, then in zip(scalar[:, q], old[:, q])]
                assert totals['lost'][q] == change.count(-1)
                assert totals['gained'][q] == change.count(1)
            for q, family in enumerate(FAMILIES):
                row = {k: int(totals[k][q]) for k in keys}
                _, flags = audit.assess(row, n)
                failed = '+'.join(sorted(flags)) or 'pass'
                rows.append(csvrow([name, shift, family]+[row[k] for k in keys]+[failed]))
            book = books[m, j] = metrics(v)
            for k, x in book.items():
                den = n*(10 if k == 'false' else 2 if k in ('swap', 'miss4', 'abstain') else 1)
                interval = stats(x, w)
                for q, family in enumerate(FAMILIES):
                    num = round(interval[q, 0]*den/100)
                    rates.append(csvrow([name, shift, family, k, num, den]+[
                        f'{z:.8f}' for z in interval[q, :3]]))
    primary = []
    for m, method in ((0, 'B4.25'), (1, 'A4.25'), (2, 'B-A')):
        for j, shift in enumerate(SHIFTS):
            for k in ('partial_f4', 'pairs', 'miss4', 'partial_r4', 'swap', 'false', 'abstain'):
                if m == 2:
                    diff = books[0, j][k]-books[1, j][k]
                else:
                    diff = books[m, j][k]-books[m, 0][k]
                if k == 'partial_f4':
                    diff = -diff
                results = stats(diff, w)
                if m == 0 and shift == 64 and k in ('partial_f4', 'pairs', 'miss4'):
                    primary.append(results[1])
                for q, family in enumerate(FAMILIES):
                    label = 'reduction_f4' if k == 'partial_f4' else k
                    effects.append(csvrow([method, shift, family, label]+[
                        f'{z:.8f}' for z in results[q]]))
    check = shift_audit.audit_effects(y, t, missing, truth)
    np.testing.assert_allclose(primary, check, rtol=0, atol=1e-10)
    score.save('shift-counts.txt', rows)
    score.save('shift-rates.txt', rates)
    score.save('shift-effects.txt', effects)
    print('B +64 versus zero, forward flag reduction, pair change, false completion change')
    print(np.array(primary))
    print(len(rows)-1, 'cells reconciled')


if __name__ == '__main__':
    assert __debug__ and sys.argv[1:] in (['check'], ['dev'], ['score'])
    if sys.argv[1] == 'score':
        summarize()
    else:
        run(sys.argv[1])
