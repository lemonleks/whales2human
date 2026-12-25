#!/usr/bin/env python3
"""Answers to the review of T-2797, written after the score. Same inputs as notice.py.
  python3 -I corrections.py DATA RULES [N]     N made-up sets in part 3 (default 400, as in trials.txt)

notice.py says "nothing scored" for the three recorder rules when fewer than two events are left in any set of rows a rule needs, or, for T-2757, when all of them are from
one whale. That limit is ours and is not in the rules. Here the rules answer without it."""
import importlib.util, os, sys
import numpy as np

s = importlib.util.spec_from_file_location('after', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'after.py')); after = importlib.util.module_from_spec(s); s.loader.exec_module(after); n = after.n
R = np.random.default_rng


def ship(M, S, rng, draws):
    m = M['ships']; n.ship_rule(M, S, R(0), 2); T, _ = m.table({r['name']: dict(c=np.minimum(r['b'], np.nanpercentile(r['b'][r['b'] > 0], 95)), all=r['mids'], mids=r['mids']) for r in S})
    return T, m.verdict(T, rng, draws) if (T[:, 2] == 1).any() else ('nothing scored',)


def visit(M, S, rng, draws):
    m = M['arrivals']; n.visit_rule(M, S, R(0), 2); T, _ = m.table({r['name']: dict(c=r['b'], dep=(~np.isnan(r['b'])).astype(int), v={'pilot whales': r['bnear'].astype(float)}) for r in S}, 'pilot whales')
    return T, m.verdict(T, rng, draws) if (T[:, 2] == 1).any() else ('nothing scored',)


def start(M, S, rng, draws):
    m = M['boats']; pad = np.full(24 * (m.DAYS + 2), np.nan); L = len(S[0]['h']) + len(pad); boat = np.concatenate([np.r_[r['hnear'], pad > 0] for r in S]); no = np.zeros(len(boat), bool)
    H = m.Hours(np.concatenate([np.r_[r['h'], pad] for r in S]), boat, no, no, 0); H.week = np.concatenate([np.r_[r['hper'], np.zeros(len(pad), int)] for r in S]); H.month = np.arange(len(boat)) // L; ev = m.events(H); A = H.rows(ev)[0]
    v = m.verdict(H, ev, rng, draws) if len(A) else dict(answer='nothing scored'); return A, (v['answer'], v)


def main():
    W = n.load(sys.argv[1]); M = n.rules(sys.argv[2]); P, per = n.periods(W); S = after.tables(W, per); V = after.refill(n.load(sys.argv[1])); S2 = after.tables(V, n.periods(V)[1])
    f = lambda v: ' '.join(f'{x:+.3f}' for x in v)
    for name, Q in (('1. The rules without our lower limit, table as published', S), ('2. The same with the missing rows put back', S2)):
        print(name); T, v = ship(M, Q, R(1), 4000); m = M['ships']; names = [r['name'][:-1] for r in Q]; F = T[T[:, 2] == 1]
        print(f'  T-2706: {v[0]}. scored {len(F)} from {[names[int(i)] for i in F[:, 0]]}; missing {v[1]:+.3f} ({f(v[2:4])}); before {v[4]:+.3f} from {(T[:, 2] == -1).sum()} passages; after minus before, 5% point {v[5]:+.3f} (a yes needs more than 0); smallest without one whale {v[6]:+.3f} (a yes needs +0.04)')
        print('    missing without', {names[int(i)]: round(float(m.loss(T[T[:, 0] != i], 1)), 3) for i in np.unique(F[:, 0])})
        T, v = visit(M, Q, R(1), 4000); print(f'  T-2752: {v[0]}. scored {(T[:, 2] == 1).sum()}; missing {v[1]:+.3f} ({f(v[2:4])}); before {v[4]:+.3f}; after minus before, 5% point {v[5]:+.3f}; smallest without one whale {v[7]:+.3f} (a "fewer" needs +0.05)')
        A, (a, v) = start(M, Q, R(1), 4000); print(f'  T-2757: {a}. starts scored {[(names[int(x[1])], int(x[2]), round(float(x[3]), 1)) for x in A]} (whale, buzz minutes heard, expected); missing {v["loss"]:+.3f}; rows in quiet hours {v["nq"]}, before {v["nm"]}; smallest without one whale {v["less"]:+.3f} (a yes needs +0.04)')
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    print(f'3. Trials with 16 approaches, one whale a table, {N} sets, the same sets as in trials.txt: share yes / no. With our limit, then without it, then sets in which our limit answered')
    for i in (0, 3):
        name, size, mode, copies = n.WORLDS[i]; rng = R([1, i, 0]); own = R([2, i]); C = {k: [] for k in list(n.RULES)[:3]}
        for _ in range(N):
            Q = n.world(W, per, rng, size, mode, copies, 0)
            for k, g in n.RULES.items():
                a = g(M, Q, rng, 400)[0]
                if k in C: C[k].append((a, dict(zip(C, (ship, visit, start)))[k](M, Q, own, 400)[1][0]))
        q = lambda x: f'{np.mean([a in n.YES for a in x]):.3f} / {np.mean([a == "no" for a in x]):.3f}'
        print(f'  {name}: ' + ' | '.join(f'{k} {q([a for a, b in x])}, {q([b for a, b in x])}, {np.mean([a == "nothing scored" for a, b in x]):.3f}' for k, x in C.items()), flush=True)


if __name__ == '__main__': main()
