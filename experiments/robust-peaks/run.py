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
import conditions as panel
import d3
import independent
import spatial_audit
import peak_audit
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
CUTS = (9.578217818093421, 4.067604818211759, 3.0497654088313206)
GRID = ('H325','H350','H375','H400','H425')
REF = ('D2','B','R','S')


def hashes():
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted([HERE/'plan.md', *HERE.glob('*.py')])}


def bank():
    z = np.arange(-10, 11) - np.arange(4)[:, None]*np.array([-.30, 0., .30])[:, None, None]
    def pulse(t):
        f = np.array([3000, 3400, 3800])[:, None, None, None]
        return np.exp(-t*t/24.5)*np.cos(2*np.pi*f*t/16000+.012*t*t)
    templates = (pulse(z)-.28*pulse(z-1)).reshape(9, -1)
    return templates / np.linalg.norm(templates, axis=1, keepdims=True)


BANK = bank()


def extract(raw, mask):
    x = raw.astype(float)
    if mask:
        a = abs(x)
        threshold = 5*np.sqrt((a[:, :, :512]**2).mean((1, 2)))
        prev = maximum_filter1d(a, 4, axis=-1, origin=1, mode='constant')
        nxt = maximum_filter1d(a, 4, axis=-1, origin=-2, mode='constant')
        spike = a > threshold[:, None, None]
        spike[:, :, 1:] &= a[:, :, 1:] > 2*prev[:, :, :-1]
        spike[:, :, :-1] &= a[:, :, :-1] > 2*nxt[:, :, 1:]
        x[spike] = 0.
    y = x.copy()
    y[:, :, 1:] -= .28*x[:, :, :-1]
    sigma = np.sqrt((y[:, :, 1:512]**2).mean((1, 2)))
    assert np.all(sigma > 0)
    w = np.lib.stride_tricks.sliding_window_view(y, 21, axis=-1)
    samples = np.stack([w[:, c, 1+c:4070+c] for c in range(4)], axis=2)
    corr = samples.reshape(len(y), 4069, 84) @ BANK.T
    result = np.zeros((len(y), d3.LENGTH))
    result[:, 11:] = corr.max(2)/sigma[:, None]
    left = maximum_filter1d(result, 20, axis=1, origin=9, mode='constant')
    right = maximum_filter1d(result, 20, axis=1, origin=-10, mode='constant')
    peaks = result > 2.5
    peaks[:, 1:] &= result[:, 1:] > left[:, :-1]
    peaks[:, :-1] &= result[:, :-1] > right[:, 1:]
    return np.round(np.where(peaks, result, 0.), 10)


def decide(peak, floors):
    sets, points = d3.competitors(peak)
    rival = sets[:, 1]
    veto = np.isfinite(points[:, 2])
    veto[veto] = np.round(points[veto, 1]-points[veto, 2], 10) < .75
    available = peak.copy()
    available[np.arange(len(peak))[:, None], rival] = 0.
    options = d3.options(available)
    for floor in floors:
        best, second, form, t = d3.best_two(options, floor)
        valid = np.isfinite(best) & ~veto
        gap = np.zeros(len(best))
        gap[valid] = np.round(best[valid]-second[valid], 10)
        keep = valid & (gap >= .75) & (form < 4)
        t[~keep] = -1
        slot = np.where(keep & (t < 0).any(1), (t < 0).argmax(1)+1, 0)
        label = np.where(keep, np.where(slot == 0, form, -2), -1)
        assert not ((t[:, :, None] == rival[:, None]) & (t[:, :, None] > 0)).any()
        yield label, t, slot, gap


def compare(original, vector, i):
    label, t, miss, margin = vector
    assert original[:3] == (label[i], tuple(t[i]), miss[i])
    if label[i] != -1:
        np.testing.assert_allclose(original[3], margin[i], rtol=0, atol=1e-8)


def compare_list(original, array):
    assert set(original) == set(np.flatnonzero(array))
    np.testing.assert_allclose([original[k] for k in original], array[list(original)],
                               rtol=0, atol=1e-8)


def batch(x, sample, grid):
    _, beam, span, ties = estimate.choose(*estimate.endpoints(x))
    d = estimate.read_at(x, CUTS, beam, span, ties)
    d.update(beam=beam, span=span, tie=ties)
    y = d['label'][:, 1]
    stamps = np.where(y[:, None] >= 0, d['time'], -1)
    out, _ = spatial.read(x)
    b = d3.strengths(x)
    h = extract(x, True)
    floors = [int(name[1:])/100 for name in grid if name.startswith('H')]
    extra = 'T' in grid
    if extra:
        unmasked = extract(x, False)
        old, threshold = decide(b, (4.25, floors[0]))
        for aa, bb in zip(old, out[0]):
            assert np.array_equal(aa, bb)
    candidates = list(decide(h, floors + ([4.25] if extra else [])))
    if extra:
        candidates.extend([threshold, *decide(unmasked, floors[:1])])
    if sample:
        alt = cross_reader.read(x[:sample], CUTS)
        for k, item in alt.items():
            np.testing.assert_array_equal(d[k][:sample], item)
        for i in range(sample):
            ref, _ = spatial_audit.read(x[i])
            for original, vector in zip(ref, out, strict=True):
                compare(original, vector, i)
            bo = independent._peaks(x[i])
            ho = peak_audit.peaks(x[i])
            compare_list(bo, b[i])
            compare_list(ho, h[i])
            checks = [peak_audit.decide(ho, f) for f in floors]
            if extra:
                mo = peak_audit.peaks(x[i], False)
                compare_list(mo, unmasked[i])
                checks.extend([peak_audit.decide(ho, 4.25), peak_audit.decide(bo, floors[0]),
                               peak_audit.decide(mo, floors[0])])
            for original, vector in zip(checks, candidates, strict=True):
                compare(original, vector, i)
    return (np.stack([y]+[row[0] for row in out+candidates]),
            np.stack([stamps]+[row[1] for row in out+candidates]), b, h)


def group(args):
    split, i, grid = args
    raw, truth, order = panel.make(split, i)
    rows = raw.reshape(-1, 4, 4096)
    y = np.full((len(REF)+len(grid), len(rows)), -9, dtype='i1')
    t = np.full(y.shape+(5,), -1, dtype='i2')
    support = np.zeros((2, len(rows), 5))
    for k, ix in enumerate(np.array_split(order, 4)):
        sample = len(ix) if split == 'check' else 4 if not k else 0
        y[:, ix], t[:, ix], b, h = batch(rows[ix], sample, grid)
        # Truth is used only here, after the reader has returned.
        rows_full = np.flatnonzero(((ix % 30) >= 2) & ((ix % 30) < 6))
        slots = ix[rows_full]
        positions = truth[slots % 30-2, :, None]+np.arange(-4, 5)
        for j, peaks in enumerate((b, h)):
            support[j, slots] = peaks[rows_full[:, None, None], positions].max(2)
    assert np.all((y >= -2) & (y <= 3))
    assert np.all((t > 0).sum(-1) == np.where(y >= 0, 5, np.where(y == -2, 4, 0)))
    assert np.all(np.diff(t[y >= 0], axis=1) > 0)
    return dict(y=y.reshape(len(y), -1, 30), t=t.reshape(len(y), -1, 30, 5),
                truth=truth, support=support.reshape(2, 4, 30, 5)[:, :, 2:6])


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
    grid = GRID if split == 'dev' else (('H375' if split == 'check' else rule['winner']), 'F', 'T', 'M')
    print(split,n,sys.version.split()[0],np.__version__,scipy.__version__,flush=True)
    records = []
    with Pool(min(6, os.cpu_count() or 1)) as workers:
        for record in workers.imap(group, [(split, i, grid) for i in range(n)]):
            records.append(record)
            if len(records) % 20 == 0 or len(records) == n:
                print(len(records), 'of', n, 'groups checked', flush=True)
    arrays = {k:np.stack([r[k] for r in records], axis=int(k in ('y','t')))
              for k in records[0]}
    with target.open('xb') as f:
        np.savez_compressed(f, modes=panel.MODES, names=REF+grid, **arrays)
    print(split,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
