"""Post-score development diagnostics only. See plan.md."""
import runpy
import sys
from itertools import product
from pathlib import Path

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name('score.py')))


def report(label, days, y, p, step, use):
    w = s['weights'](days[use])
    base = w @ (y[use]-p[use])**2
    new = w @ (y[use]-p[use]-step[use])**2
    print(f'{label}: n={use.sum()} {base:.9f} -> {new:.9f}, saved {100*(1-new/base):+.5f}%')


def hindsight(rows, days, y, p, m, q):
    """How much could different nonnegative strengths save with the answers visible?"""
    w = s['weights'](days)
    residual = y-p
    base = w @ residual**2
    r = p*(1-p)*(m-q)
    tags = [row.b for row in rows]
    for name, groups in [('one', [0]*len(rows)), ('date', days), ('match', m),
                         ('date and match', list(zip(days, m))),
                         ('recipient tag and match', list(zip(tags, m)))]:
        gain = 0.
        for key in sorted(set(groups)):
            use = np.array([v == key for v in groups])
            slope = w[use] @ (residual[use]*r[use])
            cost = w[use] @ r[use]**2
            strength = max(0, slope/cost)
            if name == 'date and match':
                print(key[0], int(key[1]), f'strength {strength:.5f}')
            gain += strength**2*cost
        print(name, f'hindsight saving {100*gain/base:.6f}%')
    # Compare with changing only the daily mean in hindsight.
    shift = np.array([residual[days == d].mean() for d in days])
    assert np.all((0 <= p+shift) & (p+shift <= 1))
    report('date shift alone', days, y, p, shift, np.ones(len(y), bool))


def main(root):
    pairs = s['PAIRS'][:-1]
    data = s['clicks'](root, pairs)
    sets, stable = [], []
    for y, day, names, shift in pairs:
        tags = [s['Tag'](root, y, day+k, data[day+k], lag)
                for k, lag in zip(names, [0, shift*10**7])]
        sets.append({angle: s['sample'](tags, error=angle) for angle in (-10, 0, 10)})
        for r in sets[-1][0]:
            a, b = tags if tags[0].name == r.a else tags[::-1]
            target = a.state((r.t-5)*s['S'])[2][0]
            gaps = [abs(s['wrap'](target-b.state((r.t-k)*s['S'])[2][0]))
                    for k in (15, 10, 5, 0)]
            stable.append(min(np.diff(gaps)) >= 0)

    rows, days, y, _, _, m, p, q = s['score']([r for group in sets for r in group[0]])
    v = .4*p*(1-p)*(m-q)
    all_rows = np.ones(len(y), bool)
    report('no earlier closing for three steps', days, y, p, v, np.array(stable))
    report('absolute end pitch <=45', days, y, p, v,
           np.array([abs(r.end_pitch) <= 45 for r in rows]))
    for tag in sorted({r.b for r in rows}):
        report(tag, days, y, p, v, np.array([r.b == tag for r in rows]))
    report('0.5, fitted q', days, y, np.full(len(y), .5), .1*(m-q), all_rows)
    report('0.5, q=0.5', days, y, np.full(len(y), .5), .1*(m-.5), all_rows)
    x = np.array([r.features for r in rows])
    simple, grouped, joint_q = p.copy(), p.copy(), q.copy()
    for day in np.unique(days):
        test = days == day
        small = x[:, [0, 1, 14, 15]]
        simple[test] = s['logistic'](small[~test], y[~test], days[~test], small[test])
    report('simple', days, y, simple, .4*simple*(1-simple)*(m-q), all_rows)
    test = np.isin(days, ['078','090'])
    for out, target in [(grouped, y), (joint_q, m)]:
        out[test] = s['logistic'](x[~test], target[~test], days[~test], x[test])
    report('grouped', days, y, grouped, .4*grouped*(1-grouped)*(m-joint_q), all_rows)
    hindsight(rows, days, y, p, m, q)

    gains = []
    for choices in product((-10, 0, 10), repeat=len(sets)):
        pooled = [r for group, angle in zip(sets, choices) for r in group[angle]]
        _, labels, truth, _, _, match, base, expected = s['score'](pooled)
        w = s['weights'](labels)
        update = .4*base*(1-base)*(match-expected)
        gains.append(100*(1-w@(truth-base-update)**2/(w@(truth-base)**2)))
    print('compass sensitivity: min, max, positive, >=1%, total',
          min(gains), max(gains), sum(g > 0 for g in gains),
          sum(g >= 1 for g in gains), len(gains))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
