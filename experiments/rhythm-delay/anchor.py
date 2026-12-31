"""T-5118. D2 timing controls. Development backgrounds only."""
from pathlib import Path
from hashlib import sha256
from multiprocessing import Pool
import os
import sys
import time

import study
import scenes
import near
import estimate
import anchor_read
import anchor_cross
import numpy as np
import scipy

ROOT = Path(__file__).resolve().parent
SPLITS = {'check': (45183071, 12), 'dev': (75193031, 500)}
PREVIOUS = (62470531, 91384761, 73164201, 96273141, 68430711, 82756931)
assert len({k+j for k in (*PREVIOUS, 45183071, 75193031) for j in range(6)}) == 48
# Background, endpoints, complete pair, two omission pairs and swapped pair.
ROWS = [0, 1, 4, 5, 19, 24, 20, 25, 28, 29]
INDEX = np.array([[0, 1, 2, 3, 4, 5, 8, 9], [0, 1, 2, 3, 6, 7, 8, 9]])


def measure(raw, donor=None, mode='free'):
    locks = {}
    if mode in ('start', 'both'):
        locks['lock_start'] = donor['start']
    if mode in ('span', 'both'):
        locks['lock_span'] = donor['span']
    a = anchor_read.read(raw, study.CUTS, **locks)
    b = anchor_cross.read(raw, study.CUTS, **locks)
    study.compare(a, b)
    if not locks:
        # Use the unchanged reader, including refusal reasons, as reference.
        _, slope, span, tie = estimate.choose(*estimate.endpoints(raw))
        ref = estimate.read_at(raw, study.CUTS, slope, span, tie)
        for k in ref:
            assert np.array_equal(a[k], ref[k]), k
    elif donor['ambiguous'].any():
        a['label'][donor['ambiguous'], 1] = -1
        a['why'][donor['ambiguous']] = 9
    assert np.array_equal(a['label'][:, 1] >= 0, a['why'] == 0)
    return {k: a[k] for k in ('start', 'span', 'beam', 'ambiguous', 'gate', 'time', 'why')} | {
        'label': a['label'][:, 1]}


def take(record, index):
    return {k: v[index] for k, v in record.items()}


def generate(job):
    split, i = job
    tag = 'anchors-'+split
    key = scenes.SEED[tag] = SPLITS[split][0]
    bg, target, truth, shuffle = scenes.background(tag, i)
    clock = truth[2]
    gen = np.random.default_rng([key+4, i])
    gen.integers(64, 129)
    other = scenes.waves(scenes.parameters(gen, int(gen.integers(2))))
    check = split == 'check'

    def draw(noise):
        return scenes.windows(noise, target, clock, check)[ROWS]

    # One physical unedited input for each control shared by slots 4 and 5.
    solo = draw(bg[0])
    raw = [solo[:1]]
    for lag in (4, 8):
        centers = clock[0, 0]+16*(near.OTHER+lag)
        assert np.all(near.nearest(clock[:, 3:], centers) == [3, 4])
        intact = bg[scenes.LAG.index(lag)]
        variants = list(near.edited_backgrounds(bg[0], intact, centers, other))
        full = draw(intact)
        raw.append(full)
        for k in (3, 4, 5):
            edited = draw(variants[k-1])
            c = centers[k-1]
            assert np.array_equal(full[:, :, :c-24], edited[:, :, :c-24])
            assert np.array_equal(full[:, :, c+25:], edited[:, :, c+25:])
            assert np.array_equal(solo[:, :, c-24:c+25], edited[:, :, c-24:c+25])
            raw.append(edited if k == 3 else edited[INDEX[k-4]])
    raw = np.concatenate(raw)
    assert raw.shape == (73, 4, 4096)
    perm = shuffle.permutation(73)
    free = take(measure(raw[perm]), np.argsort(perm))
    if check:
        for j in perm[:2]:
            single = measure(raw[[j]])
            assert all(np.array_equal(single[k][0], v[j]) for k, v in free.items())
    # Match the 32 edited windows with their own pre-edit estimates.
    original = np.arange(2)[:, None, None]*36+1+INDEX
    changed = np.arange(2)[:, None, None]*36+21+np.arange(16).reshape(2, 8)
    actual = np.stack((original, original+10, changed), axis=2)
    order = shuffle.permutation(32)
    donor = take(free, original.ravel()[order])
    signal = raw[changed.ravel()[order]]
    locked = [take(measure(signal, donor, mode), np.argsort(order))
              for mode in ('start', 'span', 'both')]
    data = {}
    for k, v in free.items():
        fixed = [entry[k].reshape((2, 2, 8)+v.shape[1:]) for entry in locked]
        data[k] = np.concatenate((v[actual], np.stack(fixed, axis=2)), axis=2)
    assert np.all(data['beam'][:, :, 2:] == data['beam'][:, :, 2:3])
    for name, pos in (('start', 3), ('span', 4)):
        assert np.array_equal(data[name][:, :, 0], data[name][:, :, pos])
        assert np.array_equal(data[name][:, :, 0], data[name][:, :, 5])
    assert np.array_equal(data['span'][:, :, 2], data['span'][:, :, 3])
    assert np.array_equal(data['gate'][:, :, 2], data['gate'][:, :, 3])
    assert np.array_equal(data['gate'][:, :, 4], data['gate'][:, :, 5])
    data.update(truth=clock[2:4], noise=free['label'][0])
    return data


def checks():
    study.unit()
    raw = np.random.default_rng(10887).normal(size=(3, 4, 4096)).astype('f4')
    donor = measure(raw)
    for mode in ('start', 'span', 'both'):
        same = measure(raw, donor, mode)
        assert all(np.array_equal(same[k], v) for k, v in donor.items())
    donor['start'] = np.array([620, 722, 850])
    donor['span'] = np.array([3072, 3328, 3328])
    edge = measure(raw, donor, 'both')
    assert edge['why'][2] == 8 and edge['label'][2] == -1
    assert np.all(edge['why'][:2] != 8)
    donor['ambiguous'][:] = True
    assert (measure(raw, donor, 'both')['why'] == 9).all()


def digest():
    names = ('anchor-plan.md', 'anchor.py', 'anchor_read.py', 'anchor_cross.py',
             'scenes.py', 'near.py', 'study.py', 'estimate.py', 'cross_reader.py')
    return ''.join(sha256((ROOT/k).read_bytes()).hexdigest()+'  '+k+'\n' for k in names)


def run(split):
    print(sys.version, 'NumPy', np.__version__, 'SciPy', scipy.__version__, flush=True)
    frozen = digest()
    lock = ROOT/'anchor-check.sha256'
    if split == 'check':
        checks()
    else:
        assert frozen == lock.read_text(encoding='ascii')
    n = SPLITS[split][1]
    start = time.monotonic()
    rows = []
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for j, r in enumerate(workers.imap(generate, [(split, i) for i in range(n)]), 1):
            rows.append(r)
            if j % 100 == 0 or j == n:
                print(j, 'backgrounds', 73*j, 'physical windows', 169*j, 'readings matched',
                      round(time.monotonic()-start, 1), 's', flush=True)
    assert len(rows) == n and digest() == frozen
    out = {k: np.stack([r[k] for r in rows]) for k in rows[0]}
    np.savez_compressed(ROOT/('anchor-'+split+'.npz'), **out)
    if split == 'check':
        lock.write_text(frozen, encoding='ascii')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2 or sys.argv[1] not in SPLITS:
        raise SystemExit('Run python -B anchor.py check then python -B anchor.py dev')
    run(sys.argv[1])
