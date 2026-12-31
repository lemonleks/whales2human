"""T-5118. Paired development diagnostics. Check an independent tally before reporting."""
from pathlib import Path
import csv
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
HEAD = ('lag drop arm omit_f omit_r swap_f swap_r background edges both forward reverse wrong '
        'refused abstain loss gain swap_clear swap_add omit_clear omit_add s12 s13 s14 s23 s24 s34')
EXTRA = ('lag drop arm issued_f issued_r unilateral skew span_ok RR RC RW CR CC CW WR WC WW '
         'onset_changes duration_changes beam_changes swap_same_clock swap_gate swap_maps '
         'impossible ambiguous missing_map multiple_maps failures')
ARMS = ('full', 'third', 'free', 'start', 'span', 'both')


def write(path, fields, rows):
    with path.open('w', encoding='ascii', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        for row in rows:
            assert len(row) == len(fields.split())
            writer.writerow(row)


def signs(t):
    d = np.diff(t, axis=-1)
    i, j = np.triu_indices(4, 1)
    return np.sign(d[..., i]-d[..., j])


def switch(old, new):
    return [int((old & ~new).sum()), int((new & ~old).sum())]


def intervals(x):
    # All columns are averages or paired differences in points per background.
    n = len(x)
    rng = np.random.default_rng(70531891)
    totals = np.zeros((10000, x.shape[1]))
    for parity in (0, 1):
        ids = rng.integers(0, n//2, (10000, n//2))
        for j in range(len(x.T)):
            totals[:, j] += x[parity::2, j][ids].sum(axis=1)
    ci = np.quantile(totals/n, [.025, .975], axis=0, method='linear')
    return np.column_stack((x.mean(0), ci.T))


def score(data, split):
    stem = 'anchor-'+split
    def path(name):
        return ROOT/(stem+'-'+name+'.txt')
    label, t, truth, noise = [data[k] for k in ('label', 'time', 'truth', 'noise')]
    n = len(label)
    assert n == {'check': 12, 'dev': 500}[split]
    assert label.shape == (n, 2, 2, 6, 8) and t.shape == label.shape+(5,)
    assert np.array_equal(data['why'] == 0, label >= 0)
    assert np.array_equal(t[..., 0][label >= 0], data['start'][label >= 0])
    assert np.array_equal((t[..., 4]-t[..., 0])[label >= 0], data['span'][label >= 0])
    assert (np.diff(t[label >= 0], axis=-1) > 0).all()
    assert np.all(truth[:, :, -1]-truth[:, :, 0] == 3232)
    assert np.all(np.isin(noise, [-1, 0, 1, 2, 3]))
    rates = [(noise >= 0)*100]
    keys = [[0, 0, 'noise', 'background', int((noise >= 0).sum()), n]]
    rows, extra = [], []
    for l, lag in enumerate((4, 8)):
        for d, drop in enumerate((4, 5)):
            y = label[:, l, d]
            issued = y >= 0
            valid = issued[:, :, 2:4]
            err = signs(t[:, l, d, :, 2:4]) != signs(truth[:, None])
            good = (y[:, :, 2:4] == [2, 3]) & ~err.any(-1)
            state = valid.astype(int)+(valid & ~good)
            paired = good.all(-1)
            om, sw = issued[:, :, 4:6], issued[:, :, 6:8]
            for a, arm in enumerate(ARMS):
                key = [lag, drop, arm]
                joint = np.bincount(state[:, a]@[3, 1], minlength=9)
                pairs = [joint[4], joint[3], joint[1], joint[[2, 5, 6, 7, 8]].sum(), joint[0]]
                assert sum(pairs) == n and pairs[0] == paired[:, a].sum()
                row = key+list(issued[:, a, [4, 5, 6, 7, 0, 1]].sum(0))
                row += pairs+[int((~valid[:, a]).sum())]
                row += switch(paired[:, 2], paired[:, a])+switch(sw[:, 2], sw[:, a])
                row += switch(om[:, 2], om[:, a])+list((err[:, a] & valid[:, a, :, None]).sum((0, 1)))
                rows.append(row)
                f, r = valid[:, a].T
                miss, swaps = om[:, a].sum(), sw[:, a].sum()
                errors = dict(coverage=10*pairs[0] < 9*n, omit=100*miss > 4*n,
                              swap=100*swaps > 4*n, skew=100*abs(f.sum()-r.sum()) > 2*n,
                              background=100*row[7] > n, edges=100*row[8] > n)
                fields = [data[k][:, l, d, :, 6:8] for k in ('start', 'span', 'beam')]
                shifts = [z[:, a] != z[:, 0] for z in fields]
                same = ~shifts[0] & ~shifts[1]
                why = data['why'][:, l, d, a]
                span = data['span'][:, l, d, a, 2:4]
                extra.append(key+[f.sum(), r.sum(), (f ^ r).sum(), f.sum()-r.sum(),
                                  (valid[:, a] & (np.abs(span-3232) <= 8)).sum()]+list(joint)
                             +[x.sum() for x in shifts]+[(sw[:, a] & same).sum(),
                              data['gate'][:, l, d, a, 6:8].sum(),
                              np.isin(why[:, 6:8], [0, 5, 6, 7]).sum()]
                             +[(why == v).sum() for v in (8, 9, 6, 5)]
                             +['|'.join(k for k, failed in errors.items() if failed) or 'pass'])
                for metric, series in [('pairs', paired[:, a]), ('swap', sw[:, a]),
                                       ('false', om[:, a]), ('abstain', ~valid[:, a]),
                                       ('background', issued[:, a, 0]), ('edges', issued[:, a, 1])]:
                    keys.append(key+[metric, int(series.sum()), series.size])
                    rates.append(series.reshape(n, -1).mean(1)*100)
    assert len(rows) == 24 and len(keys) == 145
    write(path('counts'), HEAD, rows)
    assert path('counts').read_text().splitlines() == path('independent').read_text(encoding='utf-8-sig').splitlines()
    write(path('details'), EXTRA, extra)
    sw = (label[:, :, 1, :, 6:8] >= 0).mean(-1)
    effect = (sw[:, :, 2]-sw[:, :, 5])*100
    x = np.column_stack((effect, effect[:, 0]-effect[:, 1]))
    ci = intervals(np.column_stack([x]+rates))
    np.testing.assert_allclose(ci[:3], np.loadtxt(path('limits')), rtol=0, atol=1e-10)
    write(path('rates'), 'lag drop arm metric numerator denominator percent lower upper',
          [key+list(v.round(6)) for key, v in zip(keys, ci[3:])])
    print('Independent recount and intervals agree. Pure noise:', keys[0][-2:])
    for name, row in zip(('four', 'eight', 'interaction'), ci[:3]):
        print(name, *row.round(6))
    print('Lower and higher level:', x[::2].mean(0), x[1::2].mean(0))
    leave = (x.sum(0)-x)/(n-1)
    print('Leave one out:', leave.min(0), leave.max(0))
    print('Directional counts:', np.unique(x[:, 2], return_counts=True))
    # Exploratory timing breakdown added after the main count table was seen.
    for lag in (0, 1):
        def swaps(key):
            return data[key][:, lag, 1, :, 6:8]
        positive = swaps('label') >= 0
        cleared = positive[:, 2] & ~positive[:, 5]
        print('Pulse 5, lag', (4, 8)[lag], 'ms, same errors span vs both',
              np.array_equal(positive[:, 4], positive[:, 5]))
        for key in ('start', 'span'):
            v = swaps(key)
            print(key, 'changed among cleared', ((v[:, 0] != v[:, 2]) & cleared).sum())
        print('Refusal reasons after both locks', np.bincount(swaps('why')[:, 5][cleared], minlength=10))
        bad = data['why'][:, lag, 1, 3] == 8
        print('Infeasible start-only by window', bad.sum(0))
        examples = np.argwhere(cleared)
        if len(examples):
            i, j = examples[0]
            print('First change (background, order)', i, j)
            for key in ('start', 'span', 'label', 'why'):
                print(key, swaps(key)[i, :, j])
    print('Planned prediction:', 'held' if ci[2, 0] >= 2 and ci[2, 1] > 0 else
          'against' if ci[2, 2] < 2 else 'inconclusive')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2 or sys.argv[1] not in ('check', 'dev'):
        raise SystemExit('Specify check or dev and run anchor_check.py first.')
    stage = sys.argv[1]
    with np.load(ROOT/('anchor-'+stage+'.npz'), allow_pickle=False) as archive:
        score(dict(archive), stage)
