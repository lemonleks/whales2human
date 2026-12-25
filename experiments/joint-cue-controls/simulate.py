"""T-2728 constructed timelines. From repository root, use Python -I, NumPy only."""
from collections import Counter
from pathlib import Path
import argparse
import math
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import regularity_following as old

DRAWS, WORLDS, SEED = 1000, 500, 20261220


def signs(seed, serial):
    rng = np.random.default_rng(seed)
    cell = np.repeat([-1, 1], 6)

    def generate():
        if serial:
            records = [np.roll(cell, rng.integers(12)) for _ in range(14)]
            return np.repeat(np.reshape(records, (7, 2, 1, 12)), 2, axis=2)
        return np.array([rng.permutation(cell) for _ in range(28)]).reshape(7, 2, 2, 12)

    u, v = generate(), generate()
    mask = rng.random((7, 2, 2))[..., None] < .35
    return u, v, np.where(mask, u, v)


def design(dates, m, grouped=False):
    word = np.repeat([-1, 1], m//2) if grouped else np.tile([-1, 1], m//2)
    rec = np.arange(dates * 2 * m).reshape(dates, 2, m)
    # First appearance is always negative before positive, even after grouping.
    cells = [a[word == k] for a in rec.reshape(-1, m) for k in (-1, 1)]
    groups = [a[:, word == k].ravel() for a in rec for k in (-1, 1)]
    shifts = [s for s in range(m) if np.array_equal(np.roll(word, s), word)]
    controls = {}
    for key, blocks in [('S', groups), ('R', rec.reshape(-1, m)),
                        ('I', rec.reshape(-1, m)), ('C', cells)]:
        rng = np.random.default_rng(SEED)
        indices = np.empty((DRAWS, rec.size), dtype=int)
        for row in indices:
            for block in blocks:
                if key in 'SC':
                    row[block] = rng.permutation(block)
                else:
                    legal = range(m) if key == 'R' else shifts
                    row[block] = np.roll(block, legal[rng.integers(len(legal))])
        controls[key] = indices
    return word, controls


def centered(u, v, word, oracle=False):
    """Return CV minus 1/4 as world × date × eligible position."""
    context = np.array([-1, 1])[:, None] * word / 8
    delta = 1/1024 if len(word) == 4 else 1/4

    def flatten(sign):
        ordered = sign if np.all(np.diff(word) >= 0) else sign.swapaxes(-1, -2)
        x = ordered.reshape(*sign.shape[:3], -1) * (delta/8)
        if not oracle:
            x += context
        return x.reshape(*sign.shape[:2], -1)
    return flatten(u), flatten(v)


def ridge(dot, norm, width):
    """Date sums of centered x*y, x*x. Constant baseline, identical norm each date."""
    # Standardized x has training sum of squares train_n. Ridge with penalty one
    # multiplies the ordinary slope by train_n/(train_n+1), including after a draw.
    train_n = width * (dot.shape[-1] - 1)
    slopes = (dot.sum(-1, keepdims=True) - dot) * width / ((train_n + 1) * norm)
    gains = slopes * (2 * dot - slopes * norm) / width
    return gains, slopes


def scores(x, y, orders):
    worlds, days, width = x.shape
    norm = (x*x).sum(-1)[0, 0]
    assert np.all(x.sum(-1) == 0) and np.all(y.sum(-1) == 0)
    assert np.all((x*x).sum(-1) == norm)
    dots = (x*y).sum(-1)
    daily, slope = ridge(dots, norm, width)
    coef = dots.sum(-1) * width / ((width*days + 1)*norm)
    gain = daily.mean(-1)
    hits = {}
    for key, order in orders.items():
        count = np.empty(worlds, int)
        for start in range(0, worlds, 16):
            part = slice(start, start+16)
            shifted = x[part].reshape(-1, days*width)[:, order.reshape(-1, days, width)]
            cross = np.einsum('bpdi,bdi->bpd', shifted, y[part])
            null = ridge(cross, norm, width)[0].mean(-1)
            count[part] = (null >= gain[part, None] - 1e-12).sum(1)
        hits[key] = count
    wins = (daily > 0).sum(-1)
    return gain, wins, coef, slope, hits


def records(x, y, word):
    """Construct raw three-call sequences and check the corrected T-264 builder."""
    calls, labels = {}, []
    for i, (f, target) in enumerate(zip(x.ravel(), y.ravel())):
        d, j = divmod(i, x.shape[1])
        r, t = divmod(j, len(word))
        tag = f'D{d:05d}'
        rec = tag + str(r)
        n = 5 if word[t] == -1 else 9
        for a, (dt, role, clicks, cv) in enumerate([(0, 2-r, 5, .25),
                (16, 1+r, n, f+.25), (18, 2-r, 5, target+.25)]):
            gaps = [(1+z*cv)/(clicks-1) for z in (-1, 1)] * ((clicks-1)//2)
            start = 90*t+dt
            assert sum(gaps) == 1
            calls.setdefault(rec, []).append(dict(row=3*i+2+a, tag=tag, rec=rec,
                role=str(role), n=clicks, gaps=gaps, start=start, end=start+sum(gaps)))
        labels.append((3*i+3, 3*i+4, rec, str(1+r), n, tag, 2 if n == 5 else 3))
    counts = Counter()
    rows = old.collect(calls, {c[5] for c in labels}, lambda _: None, counts)
    assert counts == {'calls': 3*x.size, 'eligible': x.size, 'no reply within 10 s': 2*x.size}
    for c, meta, f, target in zip(rows, labels, x.ravel(), y.ravel(), strict=True):
        assert tuple(c[k] for k in 'row reply_row rec role clicks tag k'.split()) == meta
        assert c['base'] == [.25, math.log1p(16), 1, 0, 0]
        assert (c['f'], c['y']) == (f+.25, target+.25)
    return rows


def verify(x, y, word, orders, oracle):
    """Check world zero, observed and selected draws, against full historical fits."""
    rows = records(x, y, word)
    if oracle:
        for c, f, target in zip(rows, oracle[0].ravel(), oracle[1].ravel()):
            c.update(f=f+.25, y=target+.25)
        x, y = oracle
    trials = [np.arange(x.size)]
    for key in orders:
        stream = np.random.default_rng(SEED)
        for j, order in enumerate(orders[key]):
            if key in 'SR':
                f = old.shuffle if key == 'S' else old.rotate
                assert np.array_equal(order, f(rows, stream))
            if j in (0, 1, 999):
                trials.append(order)
    fs = old.folds({c['tag']: rows for c in rows})
    assert len(fs) == len(x)
    for order in trials:
        shuffled = x.ravel()[order].reshape(x.shape)
        q = (x[0]**2).sum()
        dot = (shuffled*y).sum(-1)
        gain, beta = ridge(dot, q, x.shape[1])
        ref = old.lodo(fs, order)
        np.testing.assert_allclose(gain, [b-a for b,a,_,_ in ref.values()], atol=1e-12, rtol=0)
        X = np.column_stack(([c['base'] for c in rows], old.cue_values(rows, order)))
        Y = np.array([c['y'] for c in rows])
        predicted = np.array([old.fit(X[tr], Y[tr])[0](X[te]) for _,tr,te,_ in fs.values()])
        np.testing.assert_allclose(predicted, .25+beta[:,None]*shuffled, atol=1e-12, rtol=0)
        pooled = old.fit(X, Y)[1][-1]
        np.testing.assert_allclose(pooled, dot.sum()*x.shape[1]/((x.size+1)*q), atol=1e-12, rtol=0)


def wilson(n, total):
    z = 1.959963984540054
    p = n/total
    h = z*math.sqrt(n*(1-p)+z*z/4)
    return (max(0, (n+z*z/2-h)/(total+z*z)), min(1, (n+z*z/2+h)/(total+z*z)))


def run(label, u, v, layout, detail):
    word, orders = layout
    x, y = centered(u, v, word)
    oracle = centered(u, v, word, oracle=True)
    ends = {}
    for adj in (False, True):
        keys = {k: orders[k] for k in ('SR' if adj else 'SRIC')}
        verify(x[0], y[0], word, keys, (oracle[0][0], oracle[1][0]) if adj else None)
        X, Y = oracle if adj else (x, y)
        gain, wins, coef, slope, hits = scores(X, Y, keys)
        ok = (gain > 0) & (wins >= 5) & (coef > 0)
        results = []
        for test in ('SR', 'SRI', 'SRC'):
            if adj and test != 'SR':
                results.append('-')
                continue
            p = (1 + np.maximum.reduce([hits[k] for k in test])) / (DRAWS+1)
            n = int((ok & (p <= .05/21)).sum())
            lo, hi = wilson(n, len(X))
            if not adj:
                ends[test] = (lo, hi)
            results.append(f'{n} [{lo:.6f},{hi:.6f}]' if len(X) > 1 else str(n))
        mode = 'oracle' if adj else 'raw'
        print(label, mode, len(X), *results, f'{gain[0]:.15g}', wins[0], f'{coef[0]:.15g}',
              *(hits[k][0] if k in hits else '-' for k in 'SRIC'), sep='\t', flush=True)
        if detail:
            for i, (f, a) in enumerate(zip(X[0].flat, Y[0].flat)):
                d, j = divmod(i, X.shape[-1])
                r, t = divmod(j, len(word))
                pred = f * slope[0, d]
                print(label, mode, d, 1+r, t, word[t], 3*i+3, f+.25, a+.25, .25, pred+.25,
                      a*a, (pred-a)**2, sep='\t', file=sys.stderr)
    return ends


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', action='store_true', help='world zero predictions to stderr')
    args = parser.parse_args()
    print('scenario\tmode\tworlds\tSR\tSRI\tSRC\tgain0\twins0\tcoef0\tS0\tR0\tI0\tC0')
    if args.cases:
        print('scenario\tmode\tdate\trole\tj\tk\trow\tCV\ttarget\tbase\taug\tL0\tL1', file=sys.stderr)
    ordinary = design(7, 24)
    short = design(6, 24)
    u, v, mix = map(np.array, zip(*(signs(241226+i, False) for i in range(WORLDS))))
    null = run('ordinary', u, v, ordinary, args.cases)
    full = run('planted', u, u, ordinary, args.cases)
    run('partial', u, mix, ordinary, args.cases)
    run('grouped_plant', u, u, design(7, 24, True), args.cases)
    run('six_null', u[:, 1:], v[:, 1:], short, args.cases)
    run('six_plant', u[:, 1:], u[:, 1:], short, args.cases)
    s, t, _ = map(np.array, zip(*(signs(341226+i, True) for i in range(WORLDS))))
    run('serial', s, t, ordinary, args.cases)
    run('serial_plant', s, s, ordinary, args.cases)
    tiny = design(7, 4)
    z = np.broadcast_to([-1, 1], (1, 7, 2, 2, 2))
    run('tiny_opposite', z, -z, tiny, args.cases)
    run('tiny_plant', z, z, tiny, args.cases)
    gates = null['SR'][0] > .5, null['SRI'][1] <= .05, full['SRI'][0] >= .8
    print('# ordinary gates', *gates, 'pass' if all(gates) else 'fail')


if __name__ == '__main__':
    main()
