"""Report paired synthetic decisions. Run noise_recount.py first on the same split."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


LABELS = 'F0 F1 F2 F3 R E F0n Rn En C N B H'.split()
PAIRS = [(0, 4), (6, 7), (0, 5), (6, 8)]
CELLS = ['N-Free', 'N-Double', 'V-Free', 'V-Double']


def scores(s):
    return np.concatenate([s, np.stack([np.maximum(s[..., i], s[..., j])
                                        for i, j in PAIRS], axis=-1)], axis=-1)


def paired(a, b):
    return [int((a & ~b).sum()), int((b & ~a).sum())]


def intersection(a, b):
    return [int(a.sum()), int(b.sum()), int((a & b).sum()), int((~a & ~b).sum())]


def rows(x):
    return x.sum(2).reshape(16, -1)


def attainable(s, cut):
    bg = s[:, :, :, 0].ravel()
    levels, counts = np.unique(bg[bg > cut], return_counts=True)
    return dict(zip(np.r_[counts.sum(), counts.sum()-np.cumsum(counts)],
                    np.r_[cut, levels]))


def bootstrap(calls):
    # Rows are indices. Apply the same resample to every arm, offset and rule.
    rng = np.random.default_rng(704)
    n = calls.shape[2] // 2
    reps = 2000
    out = np.empty((reps, 2, 2, 2, 2, 4, len(LABELS)))
    for p in range(2):
        for parity in range(2):
            x = calls[p, :, parity::2].swapaxes(0, 1).reshape(n, -1).astype('d')
            weights = np.stack([np.bincount(rng.integers(n, size=n), minlength=n)
                                for _ in range(reps)])
            out[:, p, :, parity] = (weights @ x).reshape(reps, 2, 2, 4, -1)
    w = out[:, :, :, 0, 1].reshape(reps, 16, -1)
    b = out[:, :, :, :, 0].sum(3).reshape(reps, 16, -1)
    misses = n*16-w.sum(1)
    ref = misses[:, 9:10]
    rel = 100*(ref-misses)/np.where(ref == 0, np.nan, ref)
    def interval(x):
        return np.percentile(x, [2.5, 97.5], axis=0).round(5).tolist()
    d = w[..., :4].reshape(reps, 4, 4, 4)
    phase = (4*np.trace(d, axis1=2, axis2=3)-d.sum((2, 3)))*100/(12*n)
    return dict(phase_pp=interval(phase), miss_pct=interval(100*misses/(n*16)), alarm_pct=interval(100*b.mean(1)/(2*n)),
                relative_pct=interval(rel) if ref.min() else None,
                weak_delta_pp=interval(100*(ref-misses)/(n*16)),
                worst_recall_pct=interval(100*w.min(1)/n))


def report(folder, split):
    with np.load(folder/(split+'.npz'), allow_pickle=False) as data:
        raw, cuts, quiet = data['s'], data['cuts'], data['quiet']
        z, silent = scores(raw), scores(data['silent'])
    with np.load(folder/'cal.npz', allow_pickle=False) as f:
        assert np.array_equal(f['cuts'], cuts)
        cal = scores(f['s'])
    assert np.isfinite(z).all() and np.isfinite(silent).all()
    assert np.array_equal(np.partition(cal, -11, axis=2)[:, :, -11].max((0, 1, 2)), cuts)
    assert (cal > cuts).sum(2).max() <= 10
    check = json.loads((folder/(split+'-recount.json')).read_text(encoding='utf-8-sig'))
    calls = z > cuts
    n = z.shape[2]
    bg, w, strong = calls[:, :, :, 0], calls[:, :, ::2, 1], calls[:, :, 1::2, 1]
    wc, bc, sc, wb = map(rows, (w, bg, strong, bg[:, :, ::2]))
    limits = (100*bc.max(0) <= n) & (200*wb.max(0) <= n) & (100*bc.sum(0) <= n*16)
    d = wc[:, :4].reshape(4, 4, 4)
    phase = (4*np.trace(d, axis1=1, axis2=2)-d.sum((1, 2)))*100/(12*(n//2))
    bounds = bootstrap(calls)
    output = dict(n=n, labels=LABELS, phase_pp=phase.tolist(), bounds=bounds, rules={})
    table = [f'{split} | one row per rule and cell | weak and strong each /{n//2}, all backgrounds /{n}',
             'Rule Cell k Weak Miss Strong Alarms WeakBG LostWeak NewWeak LostStrong NewStrong LostBG NewBG']
    phase_table = ['Mode Model Offset WeakHits LostVsOwn0 GainedVsOwn0 Alarms LostBGvs0 NewBGvs0']
    for i, name in enumerate(LABELS[:5]):
        for p, a, k in np.ndindex(2, 2, 4):
            weak = w[p, a, :, :, i]
            alarms = bg[p, a, :, :, i]
            data = [CELLS[p*2+a], name, k, weak[:, k].sum(), *paired(weak[:, 0], weak[:, k]),
                    alarms[:, k].sum(), *paired(alarms[:, 0], alarms[:, k])]
            phase_table.append(' '.join(map(str, data)))
    pair_table = ['Pair Cell k Left Right Both Neither | left right both neither at separate cuts | '
                  'BG left right both neither at joint cut | BG union at separate cuts']
    for j, name in enumerate(LABELS):
        vals = dict(cut=float(cuts[j]), budget=bool(limits[j]), weak=int(wc[:, j].sum()),
                    miss=int(8*n-wc[:, j].sum()), strong=int(sc[:, j].sum()),
                    alarms=int(bc[:, j].sum()), worst=int(wc[:, j].min()),
                    max_bg=int(bc[:, j].max()), max_weak_bg=int(wb[:, j].max()),
                    weak_pair=paired(w[..., 9], w[..., j]),
                    strong_pair=paired(strong[..., 9], strong[..., j]),
                    bg_pair=paired(bg[..., 9], bg[..., j]),
                    silent=[[int((u[keep] > cuts[j]).sum()), 4*int(keep.sum())]
                            for u, keep in zip(silent[..., j], quiet)])
        output['rules'][name] = vals
        for i in range(16):
            p, a, k = np.unravel_index(i, (2, 2, 4))
            diff = [v for x in (w, strong, bg)
                    for v in paired(x[p, a, :, k, 9], x[p, a, :, k, j])]
            data = [name, CELLS[i//4], k, wc[i, j], n//2-wc[i, j], sc[i, j],
                    bc[i, j], wb[i, j], *diff]
            table.append(' '.join(map(str, data)))
            if j < 9:
                continue
            l, r = PAIRS[j-9]
            x = raw[p, a, ::2, 1, k]
            y = raw[p, a, :, 0, k]
            hit = intersection(x[:, l] > cuts[j], x[:, r] > cuts[j])
            sep = intersection(x[:, l] > cuts[l], x[:, r] > cuts[r])
            alarm = intersection(y[:, l] > cuts[j], y[:, r] > cuts[j])
            count = int(((y[:, l] > cuts[l]) | (y[:, r] > cuts[r])).sum())
            assert hit[-1] == n//2-wc[i, j] and alarm[-1] == n-bc[i, j]
            pair_table.append(' '.join(map(str, [name, CELLS[i//4], k, *hit, '|', *sep,
                                                  '|', *alarm, '|', count])))
        if j < 9:
            continue
        l, r = PAIRS[j-9]
        v = check[name]
        assert hashlib.sha256(calls[..., j].tobytes()).hexdigest() == v['sha256']
        for field in ('cut', 'budget', 'weak', 'strong', 'miss', 'alarms'):
            assert vals[field] == v[field]
        for label in ('weak', 'strong', 'bg'):
            aux = v[('alarms' if label == 'bg' else label)+'_vs_C']
            assert vals[label+'_pair'] == [aux['lost'], aux['gained']]
        left, right = (raw[:, :, ::2, 1, :, t] > cuts[j] for t in (l, r))
        vals['votes'] = intersection(left, right)
        assert vals['votes'] == [v['left'], v['right'], v['overlap'], v['miss']]
        vals['separate'] = intersection(w[..., l], w[..., r])
        vals['separate_bg'] = int((bg[..., l] | bg[..., r]).sum())
        a, b = [attainable(z[..., t], cuts[t]) for t in (9, j)]
        cap = int(max(a.keys() & b.keys()))
        ref, other = z[..., 9] > a[cap], z[..., j] > b[cap]
        assert ref[:, :, :, 0].sum() == other[:, :, :, 0].sum() == cap
        vals['equal'] = [cap, *paired(ref[:, :, ::2, 1], other[:, :, ::2, 1])]
        assert vals['equal'] == [v['equal'][k] for k in ('alarms', 'lost', 'gained')]
        vals['min_delta'] = [int((x[:, j]-x[:, 9]).min()) for x in (wc, sc)]
        assert vals['min_delta'] == v['min_hit_delta']
        miss = output['rules']['C']['miss']
        vals['relative_pct'] = 100*(miss-vals['miss'])/miss if miss else None
        vals['gain'] = bool(miss and vals['relative_pct'] >= 30 and bounds['relative_pct']
                            and bounds['relative_pct'][0][j] > 0 and limits[9] and limits[j]
                            and min(vals['min_delta']) >= 0)
    summary = json.dumps(output, indent=2, allow_nan=False)
    (folder/(split+'-summary.json')).write_text(summary+'\n', encoding='utf-8')
    (folder/(split+'-cells.txt')).write_text('\n'.join(table+['']+pair_table+['']+phase_table)+'\n', encoding='utf-8')
    print(split, 'phase pp', phase)
    for code in ('C', 'N', 'B', 'H'):
        print(code, output['rules'][code])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('split', choices=['dev', 'check'])
    a = p.parse_args()
    report(a.folder, a.split)
