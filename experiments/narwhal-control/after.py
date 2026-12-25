#!/usr/bin/env python3
"""Checks chosen after the score of notice.py. Same inputs.  python3 -I after.py DATA RULES [N]     N made-up sets in part 4 (default 100)"""
import importlib.util, os, sys
import numpy as np

s = importlib.util.spec_from_file_location('notice', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notice.py')); n = importlib.util.module_from_spec(s); s.loader.exec_module(n)


def tables(W, per): return [n.record(k + '0', q, q['buzz'].astype(float), per, 0) for k, q in W.items()]


# Rows that are missing without a mark: hour of the whale's record, seconds. Found after the score from the shared times of the air guns. A place is exact where the distance to the ship jumps,
# else it is the middle of the stretch in which the rows must be missing
HOLES = {'Asgeir': [(66.8, 2031), (128.4, 2031)], 'Frederik': [(90.6, 18279), (95.131, 20026)], 'Kyrri': [(135.372, 273), (136.501, 7532), (151.3, 16567), (168., 2031)]}


def refill(W):
    for k, H in HOLES.items():
        q = W[k]
        for h, s in reversed(H):
            i = int(h * 3600) + 1; q['cpa'] = [c + s * (c >= i) for c in q['cpa']]
            for f, v in (('buzz', np.nan), ('near', False), ('los', False), ('loss', 0.), ('far', False), ('dist', np.nan)): x = q[f].astype(float) if f == 'buzz' else q[f]; q[f] = np.concatenate([x[:i], np.full(s, v, x.dtype), x[i:]])
    return W


def lags(W):
    """seconds by which the start of each run of the air guns comes too early in a record, against the record of Helge18, which holds all runs"""
    s = {k: [a for a, b in n.runs(q['air'])] for k, q in W.items()}; e = {k: [b for a, b in n.runs(q['air'])] for k, q in W.items()}; f = lambda x: [int(i - x[0]) for i in x]; z = f(s['Helge18']), [int(i - s['Helge18'][0]) for i in e['Helge18']]
    return {k: [(a - b, c - d) for a, b, c, d in zip(z[0], f(s[k]), z[1], [int(i - s[k][0]) for i in e[k]])] for k in W}


def words(M, S, pick=n.RULES): return {k: (lambda v: f'{v[0]} ({v[1]} of {v[2]}' + (f', missing {v[3]:+.2f}, mirror {v[6]:+.2f})' if v[3] == v[3] else ')'))(n.RULES[k](M, S, np.random.default_rng(1), 4000)) for k in pick}


def main():
    W = n.load(sys.argv[1]); M = n.rules(sys.argv[2]); P, per = n.periods(W); S = tables(W, per)
    print('1. Why events were not scored')
    m = M['ships']; n.ship_rule(M, S, np.random.default_rng(1), 10); D = {r['name']: dict(c=np.minimum(r['b'], np.nanpercentile(r['b'][r['b'] > 0], 95)), all=r['mids'], mids=r['mids']) for r in S}; T, X = m.table(D); print('  T-2706', total(X[s_, 1] for s_ in D), '| mirror', total(X[s_, -1] for s_ in D))
    m = M['arrivals']; n.visit_rule(M, S, np.random.default_rng(1), 10); D = {r['name']: dict(c=r['b'], dep=(~np.isnan(r['b'])).astype(int), v={'pilot whales': r['bnear'].astype(float)}) for r in S}; T, X = m.table(D, 'pilot whales'); print('  T-2752', total(X[s_, 1] for s_ in D), '| mirror', total(X[s_, -1] for s_ in D))
    h = np.concatenate([np.flatnonzero(r['hnear'] & ~np.r_[False, r['hnear'][:-1]]) for r in S]); z = [int(sum(np.nan_to_num(r['h'][max(i - 1, 0)]) == 0 for r in S for i in np.flatnonzero(r['hnear'] & ~np.r_[False, r['hnear'][:-1]])))]; print(f'  T-2757 hours in which a ship comes within 12 km {len(h)}, no buzz in the hour before {z[0]}')
    m = M['positive_control']; tags = {r['name']: {int(i): dict(buzz=bool(r['m'][i] > 0), state='', exp='SON 05' if r['mnear'][i] else 'Other' if r['mlos'][i] else 'Baseline') for i in np.flatnonzero(~np.isnan(r['m']))} for r in S}; c, r, a = m.analyse(tags, 'stop'); print('  T-89 cues', len(c), dict(a['SON 05']), 'scored', [(x['tag'], 'stopped' if x['y'] else 'went on', round(x['p'], 2)) for x in r])
    print('2. T-478 by ship period, all whales and without Siggi')
    for name, Q in (('all', S), ('without Siggi', [r for r in S if not r['name'].startswith('Siggi')])):
        m = M['rate']; m.DRAWS = 4000; m.FLIPS = lambda k: m.product((-1, 1), repeat=k); tags = {}; pp = {}
        for r in Q:
            first = int(np.argmax(r['mlos'])); pp[r['name']] = r['mper']; tags[r['name']] = [m.Row(int(i), int(i) * 60, int(r['m'][i] > 0), '', 'SON' if r['mnear'][i] else 'Baseline' if i < first else 'Other', False, 0.) for i in np.flatnonzero(~np.isnan(r['m']))]
        E = [e for e in m.build(tags) if e.label == 'SON']; x = m.score(E, 'SON', cluster=lambda e: int(pp[e.tag][e.rows[0].row])); print(f'  {name}: events {x["periods"]} of {len(E)}, buzz minutes {x["O"]} against {float(x["E"]):.1f} expected, p {x["p"]:.4f}, ratio {x["ratio"]:.3f} (95% {x["interval"][0]:.3f} to {x["interval"][1]:.3f}), by period', {g: (o, round(float(e), 1)) for g, (o, e) in x['totals'].items()})
    print('3. Other settings')
    for name, near, tired in (('ship counts from 8 km', 8000, 24), ('from 16 km', 16000, 24), ('from 40 km', 40000, 24), ('first day kept', 12000, 0)):
        n.NEAR, n.TIRED = near, tired * 3600; V = n.load(sys.argv[1]); q = n.periods(V)[1]; print(f'  {name}:', words(M, tables(V, q))); n.NEAR, n.TIRED = 12000, 24 * 3600
    print('  seconds missing before the start and the end of each run of the air guns:', {k: v[:len(v)] for k, v in lags(W).items() if any(map(any, v))}); V = refill(n.load(sys.argv[1])); q = n.periods(V)[1]; print('  missing rows put back:', words(M, tables(V, q)), 'loss within 12 km', round(n.plain(V, {k: x['buzz'] for k, x in V.items()}), 3))
    for days in (1, 3):
        for f, k in (('ships', 'MINC'), ('arrivals', 'MIND'), ('boats', 'MINC')): setattr(M[f], k, days)
        print(f'  comparison times on at least {days} day(s):', words(M, S, list(n.RULES)[:3]))
    for f, k in (('ships', 'MINC'), ('arrivals', 'MIND'), ('boats', 'MINC')): setattr(M[f], k, 2)
    print('3b. Hours out of sight, before the ship is first seen and after it is last seen (the 16 approaches within 12 km; only times with no ship in sight, missing against the own rate far from ships)')
    for side in ('before', 'after'):
        out = []
        for a_, b_ in ((0, 2), (2, 4), (4, 6), (6, 12)):
            o = e = h = 0
            for q in W.values():
                L = n.runs(q['los'])
                for x, y in L:
                    if not q['near'][x:y].any(): continue
                    u, v = (x - b_ * 3600, x - a_ * 3600) if side == 'before' else (y + a_ * 3600, y + b_ * 3600); i = np.arange(max(u, n.TIRED), min(v, len(q['los']))); i = i[~q['los'][i]]
                    near = min([abs(z - (x if side == 'before' else y)) for p_ in L for z in p_ if p_ != (x, y)] + [10 ** 9]); i = i[abs(i - (x if side == 'before' else y)) < near / 2]; o += q['buzz'][i].sum(); e += len(i) * q['buzz'][q['far']].mean(); h += len(i) / 3600
            out.append(f'{a_} to {b_} h {1 - o / e:+.2f} ({h:.0f} h)')
        print(f'  {side}:', ', '.join(out))
    print('4. The loss as we count it here, planted by distance (0.99 to 8 km, 0.85 to 16 km, 0.47 to 40 km), more approaches: share yes / no / stopped by the mirror condition only')
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    for q in W.values(): d = np.where(q['los'], q['dist'], np.inf) / 1e3; q['loss'] = np.select([d < 8, d < 16, d < 40], [.99, .85, .47], 0.)
    for copies in (1, 8):
        for others in (0, 2, 5):
            rng = np.random.default_rng([9, copies, others]); V = {k: [] for k in n.RULES}
            for _ in range(N):
                Q = n.world(W, per, rng, 1, '', copies, others)
                for k, f in n.RULES.items():
                    if not others or k not in ('T-478 rate', 'T-89 stop'): V[k].append(f(M, Q, rng, 400))
            print(f'  {copies * 16} approaches, {others + 1} whale(s) heard: ' + ' | '.join(f'{k} {np.mean([v[0] in n.YES for v in x]):.2f} / {np.mean([v[0] in ("no", "not seen") for v in x]):.2f} / {np.mean([v[7] for v in x]):.2f}, missing {np.nanmean([v[3] for v in x]):+.2f}, mirror {np.nanmean([v[6] for v in x]):+.2f}, scored {np.mean([v[1] for v in x]):.1f}' for k, x in V.items() if x), flush=True)


def total(D):
    o = {}
    for d in D:
        for k, v in d.items(): o[k] = o.get(k, 0) + v
    return o


if __name__ == '__main__': main()
