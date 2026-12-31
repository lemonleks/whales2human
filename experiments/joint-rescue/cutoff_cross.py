"""Cross the runtime and the sources of training/calibration features of Variable."""
import argparse
import hashlib
import itertools
import json
import os
from multiprocessing import Pool
from pathlib import Path
import platform
import sys

for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[key] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import scipy
import sklearn
import field_features
import free_test
import variable

ARMS = ('free', 'linked', 'double', 'silent')
CELLS = [(t, a) for a in ARMS for t in 'NV']
N = 4000
REF = dict(W=0.7126139513739126, L=0.71574856522715535)
EPS = 1e-12


def digest(a):
    return hashlib.sha256(a.tobytes(order='C')).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def block(task):
    panel, arm, i = task
    x, tau, flags = field_features.data(panel, arm, i)
    assert np.array_equal(flags[::2], flags[1::2])
    z = variable.search(x, tau)
    assert z.shape == (20, 172) and np.isfinite(z).all()
    return z[::2].copy() if i >= 80000 else z


def build(work, origin, jobs):
    # Keep both members of the pair together during feature extraction.
    with Pool(jobs) as pool:
        for part in ('train', 'cal'):
            matrices = []
            for t, arm in CELLS:
                start = 60000 + N*ARMS.index(arm) if part == 'train' else 80000
                tasks = [(t, arm, j) for j in range(start, start + N, 10)]
                z = np.concatenate(pool.map(block, tasks, chunksize=2))
                print(origin, part, t, arm, z.shape, digest(z), flush=True)
                matrices.append(z)
            matrix = np.concatenate(matrices)
            np.save(work / (part + origin + '.npy'), matrix, allow_pickle=False)


def inputs(work, part, origin):
    x = np.load(work / (part + origin + '.npy'), allow_pickle=False)
    assert x.shape == ((64000 if part == 'train' else 32000), 172)
    assert x.dtype == np.float32 and np.isfinite(x).all()
    return x


def tree_record(nodes):
    # Compare named fields, never padding bytes in a structured array.
    structure = ['feature_idx', 'bin_threshold', 'missing_go_to_left',
                 'is_leaf', 'left', 'right']
    return [digest(np.column_stack([nodes[k] for k in structure])),
            digest(nodes['num_threshold']), digest(nodes['value'])]


def fit(work, runtime):
    for train in 'WL':
        tag = runtime + train
        x = inputs(work, 'train', train)
        model = free_test.fit(x, True)
        bins = model._bin_mapper.transform(x)
        assert len(model._predictors) == 105
        np.save(work / ('bins' + tag + '.npy'), bins, allow_pickle=False)
        record = dict(train=digest(x), bins=digest(bins), cal={}, scores={},
                      trees=[tree_record(t[0].nodes) for t in model._predictors])
        for cal in 'WL':
            z = inputs(work, 'cal', cal)
            # Match paired blocks. The score for one row does not use any other.
            s = np.concatenate([model.predict_proba(chunk)[:, 1]
                                for chunk in np.split(z, len(CELLS))])
            assert s.shape == (32000,) and np.isfinite(s).all()
            record['cal'][cal] = digest(z)
            record['scores'][cal] = digest(s)
            np.save(work / ('scores' + tag + cal + '.npy'), s, allow_pickle=False)
        # Compare stage predictions on exactly the same Windows backgrounds.
        record['stages'] = [digest(a[:, 1]) for a in
                            model.staged_predict_proba(inputs(work, 'cal', 'W'))]
        write(work / ('model' + tag + '.json'), record)
        print(tag, 'train', record['train'], 'binned', record['bins'], flush=True)


def summarize(scores):
    cells = scores.reshape(len(CELLS), N)
    assert np.isfinite(cells).all() and cells.min() >= 0 and cells.max() <= 1
    near = np.sort(cells, axis=1)[:, -22:-19][:, ::-1]  # 20th, 21st, 22nd
    ranks = near[:, 1]
    assert np.all((cells > ranks[:, None]).sum(1) <= 20)
    assert np.all((cells >= ranks[:, None]).sum(1) >= 21)
    cut = float(ranks.max())
    where = np.flatnonzero(ranks == cut)
    counts = (cells > cut).sum(1)
    assert counts.max() <= 20
    return dict(cut=cut, winners=[list(CELLS[i]) for i in where],
                rank_20_21_22=near.tolist(), ties=(cells == cut).sum(1).tolist(),
                counts=counts.tolist(), total=int(counts.sum()))


def first(a, b):
    assert len(a) == len(b) == 105
    return next((i for i, (x, y) in enumerate(zip(a, b), 1) if x != y), None)


def difference(a, b):
    assert a.shape == b.shape
    return dict(entries=int((a != b).sum()), rows=int((a != b).any(1).sum()),
                columns=int((a != b).any(0).sum()),
                max_abs=float(np.max(np.abs(a.astype(float) - b))))


def effects(rows):
    by_factor = {}
    gap = rows['LLL']['cut'] - rows['WWW']['cut']
    isolated = []
    for i, factor in enumerate(['runtime', 'train', 'cal']):
        diffs = []
        for tag, record in rows.items():
            if tag[i] == 'W':
                other = tag[:i] + 'L' + tag[i+1:]
                diffs.append(rows[other]['cut'] - record['cut'])
        by_factor[factor] = diffs
    for name, changes in by_factor.items():
        if (abs(gap) > EPS and all(abs(x-gap) <= EPS for x in changes)
                and all(abs(x) <= EPS for f, ds in by_factor.items() if f != name for x in ds)):
            isolated.append(name)
    residual = {a: rows[a*3]['cut'] - REF[a] for a in 'WL'}
    stronger = min(map(abs, by_factor['train'])) > EPS + max(map(abs, by_factor['cal']))
    return dict(gap=gap, effects=by_factor, isolated=isolated, stronger_train=stronger,
                residual=residual, reference_ok=all(abs(x) <= EPS for x in residual.values()))


def check(work):
    rows, models, bins = {}, {}, {}
    hashes, differences = {}, {}
    for part in ('train', 'cal'):
        a, b = [inputs(work, part, t) for t in 'WL']
        hashes[part] = dict(W=digest(a), L=digest(b))
        differences[part] = difference(a, b)
    for r, t, c in itertools.product('WL', repeat=3):
        model, tag = r+t, r+t+c
        rec = models[model] = read(work / ('model' + model + '.json'))
        assert rec['train'] == hashes['train'][t] and rec['cal'][c] == hashes['cal'][c]
        s = np.load(work / ('scores' + tag + '.npy'), allow_pickle=False)
        assert rec['scores'][c] == digest(s)
        entry = summarize(s)
        pred = s > entry['cut']
        if tag == 'WWW':
            baseline = pred
        entry.update(changed=int((pred != baseline).sum()), mask=digest(pred))
        rows[tag] = entry
        print(tag, '%.17g' % entry['cut'], entry['winners'], entry['counts'],
              entry['total'], entry['changed'])
    for name, record in models.items():
        bins[name] = np.load(work / ('bins' + name + '.npy'), allow_pickle=False)
        assert digest(bins[name]) == record['bins']
    pairs = {}
    for a, b in itertools.combinations(models, 2):
        def series(k):
            return [[tree[k] for tree in models[name]['trees']] for name in (a, b)]
        pairs[a+'-'+b] = dict(bins=difference(bins[a], bins[b]),
                              first_shape=first(*series(0)), first_cut=first(*series(1)),
                              first_value=first(*series(2)),
                              first_score=first(models[a]['stages'], models[b]['stages']))
    info = effects(rows)
    print(info)
    print('W inputs vs L inputs', differences)
    print('WW vs WL', pairs['WW-WL'])
    write(work / 'cross.json', dict(rows=rows, inputs=hashes, differences=differences,
                                    pairs=pairs, comparison=info))

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['build', 'fit', 'check'])
    parser.add_argument('runtime', nargs='?', choices=['W', 'L'])
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    args.work.mkdir(exist_ok=True, parents=True)
    if args.stage == 'check':
        check(args.work)
    else:
        env = [platform.system(), platform.machine(), platform.python_version(),
               np.__version__, scipy.__version__, sklearn.__version__]
        assert env[0] == {'W': 'Windows', 'L': 'Linux'}[args.runtime]
        assert env[3:] == ['2.3.5', '1.17.0', '1.8.0']
        print('runtime', *env, flush=True)
        write(args.work / (args.stage + args.runtime + '.json'), env)
        if args.stage == 'build':
            build(args.work, args.runtime, args.jobs)
        else:
            fit(args.work, args.runtime)
