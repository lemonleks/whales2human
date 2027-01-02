"""Second count of the three questions, from the words of plan.md. Shares no code with score.py. Needs numpy.

second.py [FILE]    FILE is outcomes.csv if not named
"""
import csv, os, sys
from statistics import NormalDist, median
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
norm, F = NormalDist(), np.linspace(0, 1, 1001)


def table(name):
    with open(name if os.path.isabs(name) else os.path.join(here, name), newline='') as f:
        return {r['id']: r for r in csv.DictReader(f)}


def curve(r):
    """chance of a pass at every part F of the size seen, on the probit scale"""
    amount = (lambda s: abs(np.log(float(s)))) if r['scale'] == 'ratio' else (lambda s: float(s))
    seen = median(amount(s) for s in r['seen'].split('/'))
    x, p = [], []
    for item in r['points'].split(';'):
        size, chance = item.split('=')
        chance = [float(c) for c in chance.split('/')]
        x.append(amount(size) / seen)
        p.append(min(max((min(chance) + max(chance)) / 2, .005), .995))
    if not r['scale']:
        return np.full(len(F), p[0])
    x, p = np.array(x), np.array(p)
    close = abs(x - 1) < .1 + 1e-9
    if close.any():
        full = p[close][np.argmin(abs(x[close] - 1))]
        x, p = x[~close], p[~close]
    elif x.max() < 1:
        full = p[np.argmax(x)]
    else:
        full = None
    x, p = np.append(x, 0), np.append(p, min(max(float(r['none']), .005), .995))
    if full is not None:
        x, p = np.append(x, 1), np.append(p, full)
    k = np.argsort(x)
    y = np.interp(F, x[k], [norm.inv_cdf(q) for q in p[k]])
    return np.array([norm.cdf(v) for v in y])


def part(passes, expected):
    """the f at which as many passes are expected as came, for each row"""
    return F[np.argmax(expected >= passes[:, None], axis=1)] * (expected[:, -1] >= passes) + (expected[:, -1] < passes)


def main(name='outcomes.csv'):
    promises, outcomes, places = table('promises.csv'), table(name), table('places.csv')
    ids = [i for i, r in promises.items() if r['sample'] == 'main' and not r['late'] and not r['open_then'] and outcomes.get(i, {}).get('passed') in ('yes', 'no')]
    y = np.array([outcomes[i]['passed'] == 'yes' for i in ids], float)
    c = np.array([curve(promises[i]) for i in ids])
    sized = np.array([promises[i]['scale'] != '' for i in ids])
    who = np.array([promises[i]['owner'] for i in ids])
    names = sorted(set(who))
    old = [(set(places[i]['seen'].split('; ')), set(places[i]['tested'].split('; '))) for i in ids]
    where = np.array(['same' if b <= a else 'both' if a & b else 'elsewhere' for a, b in old])
    rng = np.random.default_rng(1)
    member = (who[None] == np.array(names)[:, None]).astype(float)

    def fit(keep, owners):
        """the part, and the part in every redraw of whole owners; nan where nothing was drawn"""
        k = keep & sized
        m = member[:, k]
        g, e = m @ y[k], m @ c[k]
        best = part(np.array([g.sum()]), e.sum(0)[None])[0]
        some = owners @ m.sum(1) > 0
        v = np.full(len(owners), np.nan)
        v[some] = part(owners[some] @ g, owners[some] @ e)
        return best, v

    has = [(member @ sized)[n] > 0 for n in range(len(names))]
    pool = np.flatnonzero(has)
    draws = np.zeros((10000, len(names)))
    np.add.at(draws, (np.repeat(np.arange(10000), len(pool)), rng.choice(pool, 10000 * len(pool))), 1)
    for title, keep in (('all', np.ones(len(ids), bool)), ('elsewhere', where == 'elsewhere'), ('same', where == 'same'), ('both', where == 'both')):
        if not keep.any():
            continue
        mine = np.zeros_like(draws)
        p = np.flatnonzero(member @ (keep & sized) > 0)
        np.add.at(mine, (np.repeat(np.arange(10000), len(p)), rng.choice(p, 10000 * len(p))), 1)
        best, v = fit(keep, mine)
        print(f'{title:10}{keep.sum():3} tests, {c[keep, -1].sum():5.1f} promised, {y[keep].sum():3.0f} passed, '
              f'part {best:.2f} ({np.quantile(v, .025):.2f} to {np.quantile(v, .975):.2f})')
    # places: the same draw of owners for both groups
    p = np.flatnonzero(member @ (sized & (where != 'both')) > 0)
    mine = np.zeros_like(draws)
    np.add.at(mine, (np.repeat(np.arange(10000), len(p)), rng.choice(p, 10000 * len(p))), 1)
    d = fit(where == 'same', mine)[1] - fit(where == 'elsewhere', mine)[1]
    print('same less elsewhere, 95%: {:+.2f} to {:+.2f}'.format(*np.nanquantile(d, [.025, .975])))
    at = lambda f: np.where(sized, c[:, int(round(f * 1000))], c[:, -1])
    by = np.where(where == 'same', at(.58), np.where(where == 'both', at(.59), at(.18)))
    err = {k: (v - y) ** 2 for k, v in {'promise': c[:, -1], 'cut .368': at(.368), 'flat .29': np.full(len(y), .29), 'cut by place': by}.items()}
    mine = np.zeros_like(draws)
    np.add.at(mine, (np.repeat(np.arange(10000), len(names)), rng.integers(0, len(names), 10000 * len(names))), 1)
    n = mine @ member.sum(1)
    for k, v in err.items():
        better = (mine @ (member @ v) / n < mine @ (member @ err['flat .29']) / n).mean()
        print(f'{k:14}{v.mean():.3f}' + ('' if k == 'flat .29' else f', nearer than the flat rate in {better:.1%} of the draws'))


if __name__ == '__main__':
    main(*sys.argv[1:])
