"""Single NumPy dispatch contrast for #5116. See cutoff-dispatch-plan.md."""
import argparse
import heapq
import itertools
import os
from pathlib import Path
import platform
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_cross as cc
import cutoff_trace as trace
import numpy as np

LIMIT = ('AVX512_ICL,AVX512_CNL,AVX512_CLX,AVX512_SKX,AVX512F,AVX512CD,'
         'AVX2,FMA3,AVX,F16C')
BASE = dict(train='a8b90b0080c6e7dd3f8d009890d2d471c4895056e3042fc8e1a93b4351d9f2e5',
            cal='10f182e0a04297c5fb9d6f36595848fb15725a2bf8693b672bb6dd6e4dc34f25')
MODELS = {'Variable': (172, 0.71574856522715535), 'Mix82': (82, 0.70195362548203055)}
TAGS = [''.join(t) for t in itertools.product('LD', repeat=3)]


def environment(code):
    assert (platform.system(), platform.machine(), platform.python_version()) == (
        'Linux', 'x86_64', '3.12.16')
    assert (np.__version__, cc.scipy.__version__, cc.sklearn.__version__) == (
        '2.3.5', '1.17.0', '1.8.0')
    assert os.environ.get('NPY_DISABLE_CPU_FEATURES', '') == (LIMIT if code == 'D' else '')
    flags = np._core._multiarray_umath.__cpu_features__
    assert all(bool(flags[k]) == (code == 'L') for k in ('AVX', 'F16C', 'FMA3', 'AVX2'))
    assert not any(v for k, v in flags.items() if k.startswith('AVX512'))
    enabled = sorted(k for k, v in flags.items() if v)
    print(code, 'NumPy enabled', *enabled, flush=True)
    return enabled


def fingerprints(work, code):
    return {p: cc.digest(cc.inputs(work, p, code)) for p in BASE}


def build(work, jobs):
    assert fingerprints(work, 'L') == BASE
    flags = environment('D')
    cc.build(work, 'D', jobs)
    cc.write(work / 'dispatch-build.json',
             dict(flags=flags, hashes=fingerprints(work, 'D')))


def sample(work, code):
    pairs = [cc.field_features.data(t, a, 60000 + cc.N*cc.ARMS.index(a))
             for t, a in cc.CELLS]
    x, tau, _ = map(np.stack, zip(*pairs))
    assert x.shape == (8, 20, 4, 4096) and tau.shape == (8, 20, 4)
    own = np.stack([cc.variable.search(a, d) for a, d in zip(x, tau)])
    expected = cc.inputs(work, 'train', code).reshape(8, 8000, 172)[:, :20]
    assert cc.digest(own) == cc.digest(expected)
    if code == 'L':
        ref, delays = x, tau
    else:
        with np.load(work / 'dispatch-sample-L.npz', allow_pickle=False) as data:
            ref, delays = data['x'], data['tau']
    common = np.stack([cc.variable.search(a, d) for a, d in zip(ref, delays)])
    traces = {}
    for a, d in zip(ref, delays):
        values = trace.trace(a, d)
        for k in ('argument', 'phase', 'argument2', 'phase2'):
            traces.setdefault(k, []).append(values[k])
    np.savez(work / f'dispatch-sample-{code}.npz', x=x, tau=tau, own=own,
             common=common, **{k: np.stack(v) for k, v in traces.items()})


def validate(work):
    assert fingerprints(work, 'L') == BASE
    other = cc.read(work / 'dispatch-build.json')
    assert fingerprints(work, 'D') == other['hashes']
    return other


def fit(work, runtime):
    flags = environment(runtime)
    other = validate(work)
    if runtime == 'D':
        assert flags == other['flags']
    sample(work, runtime)
    hashes = {}
    for name, (width, _) in MODELS.items():
        for source in 'LD':
            x = cc.inputs(work, 'train', source)[:, :width]
            model = cc.free_test.fit(x, True)
            assert len(model._predictors) == 105
            key = f'dispatch-{name}-{runtime}{source}'
            bins = model._bin_mapper.transform(x)
            assert bins.shape == x.shape
            np.save(work / (key + '-bins.npy'), bins, allow_pickle=False)
            hashes[key + '-bins'] = cc.digest(bins)
            for cal in 'LD':
                z = cc.inputs(work, 'cal', cal)[:, :width]
                s = np.concatenate([model.predict_proba(a)[:, 1]
                                    for a in np.split(z, len(cc.CELLS))])
                assert s.shape == (32000,) and np.isfinite(s).all()
                if name == 'Variable' and runtime + source + cal == 'LLL':
                    assert abs(cc.summarize(s)['cut'] - 0.720966908502931) <= cc.EPS
                    assert cc.digest(s) == '8d7a96acb396ba1edf8c621ca64892ea617b81a8c13ce7da8bb6eca12939d35c'
                np.save(work / (key + cal + '.npy'), s, allow_pickle=False)
                hashes[key + cal] = cc.digest(s)
            print(key, 'fit complete', flush=True)
    cc.write(work / f'dispatch-fit-{runtime}.json', dict(flags=flags, hashes=hashes))


def compare_samples(work):
    counts = {}
    with np.load(work / 'dispatch-sample-L.npz', allow_pickle=False) as left, \
            np.load(work / 'dispatch-sample-D.npz', allow_pickle=False) as right:
        for k in left.files:
            a, b = left[k], right[k]
            assert a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all()
            counts[k] = [int(np.count_nonzero(a != b)), a.size]
        np.testing.assert_array_equal(left['own'], left['common'])
        counts['D_input_swap'] = [int(np.count_nonzero(right['own'] != right['common'])),
                                  right['own'].size]
    return counts


def summarize(s, baseline):
    row = cc.summarize(s)
    cells = s.reshape(8, cc.N)
    near = [heapq.nlargest(22, block.tolist())[19:] for block in cells]
    assert near == row['rank_20_21_22']
    cut = row['cut']
    assert cut == max(v[1] for v in near)
    defining = [i for i, v in enumerate(near) if v[1] == cut]
    positions = [80000 + int(j) for i in defining for j in np.flatnonzero(cells[i] == cut)]
    calls = s > cut
    if baseline is None:
        baseline = calls
    a, b = (set(np.flatnonzero(m)) for m in (baseline, calls))
    lost, gained, both = len(a-b), len(b-a), len(a & b)
    assert lost + gained == int(np.count_nonzero(calls != baseline))
    assert gained + both == row['total'] and lost + both == int(baseline.sum())
    row.update(defining=defining, positions=positions, lost=lost, gained=gained, both=both,
               gaps=[[u-v, v-w] for u, v, w in near], mask=cc.digest(calls))
    return row, baseline


def effects(rows, target):
    deltas = {}
    for i, label in enumerate(('runtime', 'train', 'cal')):
        deltas[label] = [rows[t[:i] + 'D' + t[i+1:]]['cut'] - rows[t]['cut']
                         for t in TAGS if t[i] == 'L']
    train = deltas['train']
    larger = min(map(abs, train)) - max(map(abs, deltas['runtime'] + deltas['cal']))
    same = min(train) > cc.EPS or max(train) < -cc.EPS
    residual = rows['DDD']['cut'] - target
    return dict(deltas=deltas, stronger_train=same and larger > cc.EPS,
                residual=residual, reference_ok=abs(residual) <= cc.EPS)


def check(work):
    other = validate(work)
    files = {r: cc.read(work / f'dispatch-fit-{r}.json') for r in 'LD'}
    assert files['L']['flags'] == environment('L') and files['D']['flags'] == other['flags']
    comparison = {}
    for part in BASE:
        comparison[part] = cc.difference(*[cc.inputs(work, part, r) for r in 'LD'])
    info = dict(inputs=dict(L=BASE, D=other['hashes']), differences=comparison,
                sample=compare_samples(work), models={})
    print(info)

    def get(runtime, key):
        data = np.load(work / (key + '.npy'), allow_pickle=False)
        assert files[runtime]['hashes'][key] == cc.digest(data)
        return data

    for name, (width, target) in MODELS.items():
        baseline, rows, bins = None, {}, {}
        for tag in TAGS:
            prefix = f'dispatch-{name}-'
            s = get(tag[0], prefix + tag)
            assert s.shape == (32000,)
            row, baseline = summarize(s, baseline)
            rows[tag] = row
            print(name, tag, row['cut'], row['counts'], row['lost'], row['gained'])
            if tag[2] == 'L':
                b = get(tag[0], prefix + tag[:2] + '-bins')
                assert b.shape == (64000, width)
                bins[tag[:2]] = b
        diff = {a+'-'+b: cc.difference(bins[a], bins[b]) for a, b in
                [('LL','LD'), ('DL','DD'), ('LL','DL'), ('LD','DD')]}
        effect = effects(rows, target)
        info['models'][name] = dict(rows=rows, bins=diff, effects=effect)
        print(name, effect, diff)
    info['joint_reference_ok'] = all(v['effects']['reference_ok'] for v in info['models'].values())
    cc.write(work / 'dispatch.json', info)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['build', 'fit', 'check'])
    p.add_argument('runtime', nargs='?', choices=['L', 'D'])
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--jobs', type=int, default=9)
    args = p.parse_args()
    if args.stage == 'build':
        assert args.runtime == 'D' and args.jobs > 0
        build(args.work, args.jobs)
    elif args.stage == 'fit':
        assert args.runtime in ('L', 'D')
        fit(args.work, args.runtime)
    else:
        assert args.runtime is None
        check(args.work)


if __name__ == '__main__':
    main()
