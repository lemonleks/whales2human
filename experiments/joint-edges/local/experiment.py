"""Local endpoint comparison using the frozen T-5373 scoring and front end."""
from pathlib import Path
import hashlib
import json
import sys
import os
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from run import extract, decide, options, best_two, compare_list, d3
import numpy as np
import scipy
import panel4 as panel
import single4
import contrasts4
import score
import recount
import diagnostics

NAMES = ('H400', 'L', 'M')
CELLS = [m+'/'+f for m in panel.MODES for f in ('W2', 'P5')]
score.CELLS = CELLS
BINS = np.arange(9)
DIST = (abs(BINS[:, None]//3-BINS//3)+abs(BINS[:, None]%3-BINS%3))
ALLOWED = DIST <= 1


def hashes():
    return {str(f.relative_to(HERE.parent).as_posix()): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted([HERE/'plan.md', *HERE.glob('*.py'), *HERE.parent.glob('*.py')])}


def local_values(times, strengths, responses):
    """Use only the adjacent interior click for each edge, prior to any floor."""
    adjusted = strengths.copy()
    z = np.arange(len(times))[:, None, None]
    for edge, near in ((0, 1), (4, 3)):
        interior = times[..., near]
        anchor = np.rint(responses[z, interior]*1e8).argmax(-1)
        bins = np.rint(responses[z, times[..., edge]]*1e8)
        signed = np.where(ALLOWED[anchor], bins, -np.inf).max(-1)
        v = strengths[..., edge]
        avg = np.rint((np.rint(v*1e10)+100*signed)/200.) / 1e8
        adjusted[..., edge] = np.where(interior > 0, avg, v)
        assert (adjusted[..., edge] <= v+1.1e-8).all()
    return adjusted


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
    adjusted = local_values(times, strengths, responses)
    relative = .4*np.sort(strengths, axis=-1)[..., 2]
    for values, floor in ((strengths, 3.5), (adjusted, 3.5)):
        best, second, form, t, q = best_two(bank, values, floor, relative)
        valid = np.isfinite(best) & ~veto & (form < 4)
        valid[valid] = np.round(best[valid]-second[valid], 10) >= .75
        t[~valid] = -1
        y = np.where(valid, np.where((t < 0).any(1), -2, form), -1)
        results.append((y, t, np.where(y >= 0, q, 0.)))
    for i in range(sample):
        original, reference = single4.read(raw[i])
        compare_list(original, peaks[i])
        for (y, t, q), (a, b, c) in zip(results, reference, strict=True):
            assert (y[i], tuple(t[i])) == (a, b)
            assert abs(q[i]-c) <= 1e-8
    return tuple(np.stack(x) for x in zip(*results))


def group(args):
    split, i = args
    raw, truth, order = panel.make(split, i)
    data = raw.reshape(240, 4, 4096)
    y = np.full((3, 240), -9, np.int8)
    t = np.full((3, 240, 5), -9, np.int16)
    q = np.zeros((3, 240), float)
    for start in range(0, 240, 20):
        ix = order[start:start+20]
        sample = len(ix) if split == 'check' else (4 if start == 0 else 0)
        y[:, ix], t[:, ix], q[:, ix] = batch(data[ix], sample)
    assert np.all((y >= -2) & (y <= 3))
    assert np.all((t > 0).sum(-1) == np.where(y >= 0, 5, np.where(y == -2, 4, 0)))
    assert np.all(np.diff(t[y >= 0], axis=1) > 0)
    assert (q[y < 0] == 0).all() and (q[y >= 0] >= 3.5).all()
    return dict(y=y.reshape(3, 8, 30), t=t.reshape(3, 8, 30, 5),
                q=q.reshape(3, 8, 30), truth=truth)


def boundaries():
    single4.check_boundaries()
    assert ALLOWED.sum(1).tolist() == [3,4,3,4,5,4,3,4,3]
    assert not ALLOWED[2,3] and not ALLOWED[2,4] and ALLOWED[2,5]
    times = np.array([[[[1, 2, 3, 4, 5]]]])
    strengths = np.array([[[[5., 3., 7., 6., 4.]]]])
    bins = np.zeros((1, 6, 9))
    bins[0, 2, 2:4] = 3.
    bins[0, 1, [3, 5]] = [5., 2.]
    bins[0, 4, 4] = 6.
    bins[0, 5, [0, 7]] = [4., 3.00000001]
    got = local_values(times, strengths, bins).ravel()
    assert got.tolist() == [3.5, 3., 7., 6., 3.5]
    times[..., 1] = 0
    assert local_values(times, strengths, bins).ravel()[0] == 5.


def predict(split):
    n = panel.N[split]
    target = HERE/(split+'.npz')
    if target.exists():
        raise FileExistsError(target)
    if split != 'check':
        assert (HERE/'check.npz').is_file()
    if split == 'test':
        assert read('dev')['hashes'] == hashes()
    print(split, n, sys.version.split()[0], np.__version__, scipy.__version__, flush=True)
    records = []
    with Pool(min(6, os.cpu_count() or 1)) as workers:
        for record in workers.imap(group, [(split, i) for i in range(n)]):
            records.append(record)
            if len(records) % 20 == 0 or len(records) == n:
                print(len(records), 'of', n, 'groups checked', flush=True)
    arrays = {k: np.stack([r[k] for r in records], axis=int(k in ('y','t','q')))
              for k in records[0]}
    with target.open('xb') as f:
        np.savez_compressed(f, modes=panel.MODES, names=NAMES, sources=json.dumps(hashes()), **arrays)
    print(split, hashlib.sha256(target.read_bytes()).hexdigest(), flush=True)


def read(task):
    return json.loads((HERE/(task+'.txt')).read_text('ascii'))


def checks(y, t, q, truth, v, idx, w):
    rows = {}
    for a, b in ((2, 0), (2, 1), (1, 0)):
        x, z = NAMES[a], NAMES[b]
        cells = rows[x+'-'+z] = {}
        for j, cell in enumerate(CELLS):
            m, f = divmod(j, 2)
            flags = [v[reader][cell]['CC'] for reader in (x, z)]
            gains = flags[0] > flags[1]
            row = diagnostics._attribution(y[a, :, m], t[a, :, m], truth, f, gains)
            row.update(gained=int(gains.sum()), lost=int((flags[0] < flags[1]).sum()))
            levels = [diagnostics._levels(y[r, :, m], q[r, :, m], f) for r in (a,b)]
            common = max(levels[0].keys() & levels[1].keys())
            matched = []
            for r, values, pairs in zip((a,b), levels, flags):
                cut, accepted, ref = recount.match(y[r, :, m], t[r, :, m], q[r, :, m],
                                                   truth, f, common)
                assert cut == values[common] and accepted == common
                if common < min(max(zero) for zero in levels):
                    for k in range(common+1, min(max(zero) for zero in levels)+1):
                        assert any(recount.match(y[s, :, m], t[s, :, m], q[s, :, m],
                                                 truth, f, k)[1] != k for s in (a,b))
                first = 2+2*f
                keep = [all(round(float(vv), 8) > cut for vv in pair)
                        for pair in q[r, :, m, first:first+2]]
                new = pairs * np.asarray(keep, int)
                assert np.array_equal(new, ref)
                matched.append(new)
            out = diagnostics._paired(*matched, (idx,w.astype(np.int16, copy=False)))
            cells[cell] = dict(edges=row, matched=dict(false=common, cut_a=levels[0][common],
                                                       cut_b=levels[1][common], **out))
    return rows


def score_saved(task):
    split = 'dev' if task == 'dev' else 'test'
    n = panel.N[split]
    with np.load(HERE/(split+'.npz'), allow_pickle=False) as archive:
        assert json.loads(str(archive['sources'])) == hashes()
        assert tuple(archive['modes']) == panel.MODES and tuple(archive['names']) == NAMES
        y, t, q, truth = (archive[k] for k in ('y', 't', 'q', 'truth'))
    assert y.shape == q.shape == (3, n, 8, 30)
    assert t.shape == y.shape+(5,) and truth.shape == (n,4,5)
    idx, w = score.samples(n)
    ids = {'h400':[0], 'lower':[1]}.get(task, [0,1,2])
    names = [NAMES[k] for k in ids]
    stats, v = score.tables(y[ids], t[ids], truth, names, w)
    result = dict(task=task, key=panel.KEY[split], n=n, hashes=hashes(),
                  verified_windows=4*n, check_windows=960)
    if task == 'diagnostics':
        assert stats == read('primary')['tables']
        result['diagnosis'] = checks(y, t, q, truth, v, idx, w)
    else:
        result['tables'] = stats
    if task in ('dev','primary'):
        if task == 'primary':
            for name, ref in (('H400','h400'), ('L','lower')):
                control = read(ref)
                assert control['tables'][name] == stats[name] and control['hashes'] == hashes()
        result['contrasts'] = contrasts4.compare(v, idx, w)
    serial = json.dumps(result, sort_keys=True, indent=1, allow_nan=False)+'\n'
    target = HERE/(task+'.txt')
    if target.exists():
        assert read(task) == json.loads(serial)
    else:
        with target.open('x', encoding='ascii', newline='\n') as f:
            f.write(serial)
    print(task, n, 'verified', len(serial), 'bytes', flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    task, = sys.argv[1:]
    boundaries()
    if task in ('check','dev','test'):
        predict(task)
        if task == 'dev':
            score_saved(task)
    else:
        assert task in ('h400','lower','primary','diagnostics')
        score_saved(task)


if __name__ == '__main__':
    main()
