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
import d3
import reader_check
import conditions as panel
from scipy.ndimage import maximum_filter1d
from d3 import LENGTH, GRID, OFFSETS

HERE = Path(__file__).resolve().parent
NAMES = ('H400', 'J1', 'J2', 'J3', 'L')
# Correction to the plan before any runs: parity stratifies amplitude.
# Also tabulate base carrier frequency below vs at/above 3385 Hz,
# the midpoint of the uniform generator. No change to any draws or tests.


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
    responses = np.zeros((len(raw), LENGTH, 9))
    responses[:, 11:] = corr / sigma[:, None, None]
    return np.round(np.where(peaks, result, 0.), 10), responses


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


def compare_list(original, array):
    assert set(original) == set(np.flatnonzero(array))
    np.testing.assert_allclose([original[k] for k in original], array[list(original)],
                               rtol=0, atol=1e-8)


def options(peak):
    """Build measured and one-end-projected hypotheses. Use zero for absent peaks."""
    n = len(peak)
    def strongest(a, b):
        part = peak[:, a:b+1]
        width = max(1, (part > 0).sum(1).max())
        idx = np.argsort(-part, kind='stable')[:, :width]
        return np.where(np.take_along_axis(part, idx, 1) > 0, idx+a, 0)
    first, last = strongest(600, 750), strongest(3692, 4050)
    left_n, right_n = first.shape[1], last.shape[1]
    pairs = left_n*right_n
    measured = pairs+left_n
    s = np.column_stack((first.repeat(right_n, axis=1), first, last-3200))
    e = np.column_stack((np.tile(last, (1, left_n)), first+3200, last))
    span = e-s
    ok = (s >= 600) & (s <= 750) & (e >= 3692) & (e <= 4050) & (span >= 3120) & (span <= 3280)
    mid = s[:, :, None, None]+np.rint(span[:, :, None, None]*OFFSETS/200).astype(int)
    mid = np.where(ok[:, :, None, None], mid, 0)
    # There can be at most two strict peaks in the 41-sample search region.
    ix = np.where(peak > 0, GRID, 0).astype(np.int32)
    hi = maximum_filter1d(ix, 41, axis=1, mode='constant')
    lo = LENGTH-maximum_filter1d(np.where(ix > 0, LENGTH-ix, 0), 41, axis=1, mode='constant')
    lo[lo == LENGTH] = 0
    z = np.arange(n)[:, None, None, None]
    left, right = lo[z, mid], hi[z, mid]
    vl, vr = peak[z, left], peak[z, right]
    chosen = np.where(vl >= vr, left, right)
    valid = ok[:, :, None] & ~((left != right) & (vl == vr)).any(-1)
    times = np.zeros((n, s.shape[1], 8, 5), dtype=np.int32)
    times[:, :, :, 1:4] = chosen
    times[:, :measured, :, 0] = np.where(ok, s, 0)[:, :measured, None]
    times[:, :pairs, :, 4] = np.where(ok, e, 0)[:, :pairs, None]
    times[:, measured:, :, 4] = last[:, :, None]
    strength = peak[z, times]
    return times, strength, valid, np.abs(span-3200)/100.


def best_two(bank, strength, floor, relative):
    times, raw, valid, penalty = bank
    use = strength >= np.maximum(4., relative)[..., None]
    for k in (0, 4):
        use[..., k] = strength[..., k] >= np.maximum(floor, relative)
    present = use.sum(3)
    score = np.where(use, np.minimum(strength, 10.), -3.).sum(3)-penalty[:, :, None]
    score = np.round(score, 10)
    score[~valid | (present < 4)] = -np.inf
    n = len(score)
    assignments = np.where(use, times, -1).reshape(n, -1, 5)
    score = score.reshape(n, -1)
    row = np.arange(n)
    first = score.argmax(1)
    best = score[row, first].copy()
    a = assignments[row, first]
    form = first % 8
    # Equal present assignments may result from different virtual endpoints.
    duplicate = (assignments == a[:, None]).all(-1) & (np.arange(score.shape[1]) % 8 == form[:, None])
    score[duplicate] = -np.inf
    quality = strength.reshape(n, -1, 5)[row, first][:, [0, 4]].min(1)
    return best, score.max(1), form, a, quality


def batch(raw, sample):
    peaks, responses = extract(raw, True)
    label, stamps, _, _ = next(decide(peaks, [4.]))
    row = np.arange(len(raw))
    quality = peaks[row[:, None], stamps[:, [0, 4]].clip(min=0)].min(1)
    results = [(label, stamps, np.where(label >= 0, quality, 0.))]
    sets, points = d3.competitors(peaks)
    veto = np.isfinite(points[:, 2])
    veto[veto] = np.round(points[veto, 1]-points[veto, 2], 10) < .75
    available = peaks.copy()
    available[row[:, None], sets[:, 1]] = 0.
    bank = options(available)
    times, strengths, _, _ = bank
    adjusted = strengths.copy()
    z = row[:, None, None]
    mids = times[..., 1:4]
    votes = np.rint(responses[z[..., None], mids]*1e8).astype(np.int64)
    common = votes.sum(-2).argmax(-1)
    exists = (mids > 0).all(-1)
    for k in (0, 4):
        v = strengths[..., k]
        bins = np.rint(responses[z, times[..., k], common]*1e8)
        avg = np.rint((np.rint(v*1e10)+100*bins)/200.) / 1e8
        adjusted[..., k] = np.where(exists, avg, v)
    relative = .4*np.sort(strengths, axis=-1)[..., 2]
    top = np.sort(strengths[..., 1:4], axis=-1)[..., 1:]
    adaptive = (.55*top.mean(-1)).clip(3.25, 4.)
    for values, floor in ((strengths, 4.), (adjusted, 3.5),
                          (adjusted, adaptive), (strengths, 3.5)):
        best, second, form, t, q = best_two(bank, values, floor, relative)
        valid = np.isfinite(best) & ~veto & (form < 4)
        valid[valid] = np.round(best[valid]-second[valid], 10) >= .75
        t[~valid] = -1
        y = np.where(valid, np.where((t < 0).any(1), -2, form), -1)
        results.append((y, t, np.where(y >= 0, q, 0.)))
    for i in range(sample):
        original, reference = reader_check.read(raw[i])
        compare_list(original, peaks[i])
        for (y, t, q), (a, b, c) in zip(results, reference, strict=True):
            assert (y[i], tuple(t[i])) == (a, b)
            assert abs(q[i]-c) <= 1e-8
    return tuple(np.stack(x) for x in zip(*results))


def group(args):
    split, i = args
    raw, truth, order = panel.make(split, i)
    data = raw.reshape(180, 4, 4096)
    y = np.full((5, 180), -9, np.int8)
    t = np.full((5, 180, 5), -9, np.int16)
    q = np.zeros((5, 180), float)
    for start in range(0, 180, 20):
        ix = order[start:start+20]
        sample = len(ix) if split == 'check' else (4 if start == 0 else 0)
        y[:, ix], t[:, ix], q[:, ix] = batch(data[ix], sample)
    assert np.all((y >= -2) & (y <= 3))
    assert np.all((t > 0).sum(-1) == np.where(y >= 0, 5, np.where(y == -2, 4, 0)))
    assert np.all(np.diff(t[y >= 0], axis=1) > 0)
    assert (q[y < 0] == 0).all() and (q[y >= 0] >= 3.25).all()
    return dict(y=y.reshape(5, 6, 30), t=t.reshape(5, 6, 30, 5),
                q=q.reshape(5, 6, 30), truth=truth)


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
        assert (HERE/'dev.npz').exists()
    print(split,n,sys.version.split()[0],np.__version__,scipy.__version__,flush=True)
    records = []
    with Pool(min(6, os.cpu_count() or 1)) as workers:
        for record in workers.imap(group, [(split, i) for i in range(n)]):
            records.append(record)
            if len(records) % 20 == 0 or len(records) == n:
                print(len(records), 'of', n, 'groups checked', flush=True)
    arrays = {k:np.stack([r[k] for r in records], axis=int(k in ('y','t','q')))
              for k in records[0]}
    with target.open('xb') as f:
        np.savez_compressed(f, modes=panel.MODES, names=NAMES, **arrays)
    print(split,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
