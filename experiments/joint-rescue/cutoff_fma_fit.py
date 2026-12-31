"""Full Variable calibration with FMA3 disabled in NumPy. See cutoff-fma-fit-plan.md."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_fma as probe
import cutoff_dispatch as d
import cutoff_cross as cc
import numpy as np


CONTROLS = {
    'L': (0.720966908502931, [13, 9, 14, 7, 1, 1, 20, 5]),
    'D': (0.7066350401720968, [16, 12, 19, 12, 1, 0, 20, 11]),
}


def reference(work, code):
    hashes = cc.read(work / f'dispatch-fit-{code}.json')['hashes']

    def load(suffix):
        name = 'dispatch-Variable-' + suffix
        a = np.load(work / (name+'.npy'), allow_pickle=False)
        assert hashes[name] == cc.digest(a)
        return a

    arrays = {k: cc.inputs(work, k, code) for k in ('train', 'cal')}
    arrays.update(bins=load(code*2+'-bins'), scores=load(code*3))
    assert arrays['bins'].shape == (64000, 172) and arrays['scores'].shape == (32000,)
    row, calls = d.summarize(arrays['scores'], None)
    assert (row['cut'], row['counts']) == CONTROLS[code]
    arrays['decisions'] = calls
    return arrays


def compare(x, y):
    assert x.dtype == y.dtype and x.shape == y.shape and np.isfinite(x).all()
    raw = np.dtype(('V', x.itemsize))
    diff = x.ravel().view(raw) != y.ravel().view(raw)
    n = int(np.count_nonzero(x != y))
    b = int(diff.sum())
    assert (b == 0) == (cc.digest(x) == cc.digest(y)) and b >= n
    return dict(entries=x.size, numeric=n, byte_only=b-n,
                affected_rows=int(diff.reshape(len(x), -1).any(axis=1).sum()))


def run(work, jobs):
    flags = probe.flags(work, 'F')
    d.validate(work)
    prior = cc.read(work/'fma-F.json')
    assert flags == prior['flags'] and prior['counts']['D']['features'] == [0, 27520, 0]
    refs = {c: reference(work, c) for c in CONTROLS}
    print('L and D controls verified', flush=True)
    cc.build(work, 'F', jobs)
    data = {k: cc.inputs(work, k, 'F') for k in ('train', 'cal')}
    model = cc.free_test.fit(data['train'], True)
    assert len(model._predictors) == 105
    data['bins'] = model._bin_mapper.transform(data['train'])
    data['scores'] = np.concatenate([model.predict_proba(z)[:, 1]
                                     for z in np.split(data['cal'], len(cc.CELLS))])
    s = data['scores']
    row, calls = d.summarize(s, None)
    data['decisions'] = calls
    changes = {}
    for c, ref in refs.items():
        counts = {k: compare(v, ref[k]) for k, v in data.items()}
        paired, _ = d.summarize(s, ref['decisions'])
        assert paired['lost'] + paired['gained'] == counts['decisions']['numeric']
        first = next((k for k, v in counts.items() if v['numeric'] or v['byte_only']), None)
        changes[c] = dict(counts=counts, first=first, lost=paired['lost'], gained=paired['gained'],
                          both=paired['both'], same_cut=abs(row['cut'] - CONTROLS[c][0]) <= cc.EPS)
    for k in ('bins', 'scores'):
        np.save(work/f'fma-fit-{k}.npy', data[k], allow_pickle=False)
    hashes = {k: cc.digest(v) for k, v in data.items()}
    result = dict(flags=flags, hashes=hashes, row=row, changes=changes,
                  historical_match=abs(row['cut'] - cc.REF['L']) <= cc.EPS)
    cc.write(work/'fma-fit.json', result)
    print(row['cut'], row['counts'], row['total'], changes, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--jobs', type=int, default=1)
    args = parser.parse_args()
    run(args.work, args.jobs)
