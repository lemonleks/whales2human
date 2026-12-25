"""Second reviewer, after check2.py: how much can the 97 steps say? Usage: python3 -I check2_limits.py CHECK2.PY feb.xlsx
Exact, no random worlds: chance of 36 or fewer changes when the touched dolphin answers in a share of the steps up to
60 s and habit ~ Beta(s, s) decides otherwise, given how many touches each dolphin gave in each real run."""
import importlib.util, sys
from collections import Counter, defaultdict
from itertools import product
from math import exp, lgamma
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location('c2', sys.argv[1]); c2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(c2)
ev = c2.load(sys.argv[2]); runs = c2.make_runs(ev)
B = lambda a, b: exp(lgamma(a) + lgamma(b) - lgamma(a + b))


def rundist(r, ans, s, within):
    n = len(r); a = r[0]['g']; k = sum(e['g'] == a for e in r)
    gap = [y['sec'] - x['sec'] for x, y in zip(r, r[1:])]
    # polynomial in habit draws: sum over which steps were answers -> Beta moments
    out = Counter()
    for seq in product((0, 1), repeat=n):
        if sum(seq) != k: continue
        w = {(seq[0], 1 - seq[0]): 1.0}
        for i in range(1, n):
            q = ans if gap[i - 1] <= within else 0.0
            new = defaultdict(float)
            for (u, v), p in w.items():
                new[u + seq[i], v + 1 - seq[i]] += p * (1 - q)
                if seq[i] != seq[i - 1]: new[u, v] += p * q
            w = new
        pr = sum(p * B(s + u, s + v) / B(s, s) for (u, v), p in w.items())
        out[sum(x != y and g <= CAP for x, y, g in zip(seq, seq[1:], gap))] += pr
    t = sum(out.values())
    return {x: p / t for x, p in out.items()}


def low(rs, ans, s=1.0, within=60):
    d = {0: 1.0}; seen = 0
    for r in rs:
        seen += sum(x['g'] != y['g'] and y['sec'] - x['sec'] <= CAP for x, y in zip(r, r[1:]))
        new = defaultdict(float)
        for x, p in d.items():
            for y, w in rundist(r, ans, s, within).items(): new[x + y] += p * w
        d = new
    return sum(p for x, p in d.items() if x <= seen)


CAP = 60
mx = sum(max(c2.dist(r, lambda g: g <= 60)) for r in runs); mn = sum(min(c2.dist(r, lambda g: g <= 60)) for r in runs)
print('fewest and most changes any order of these givers can give:', mn, mx, '| expected 37.5 | highest possible ratio %.2f' % (mx / float(c2.score(runs, lambda g: g <= 60)[2])))
print('chance of 36 or fewer, answers up to 60 s')
for s in (4., 1., .5, .3):
    print('  habit spread', s, ' '.join(f'{a:.0%}: {low(runs, a, s):.3f}' for a in (0, .1, .2, .3, .4, .5)))
print('one date left out, spread 1: chance as low, answers 20% / 30%')
for d in sorted({r[0]['date'] for r in runs}):
    q = [r for r in runs if r[0]['date'] != d]
    print('  ', d, f'{low(q, .2):.3f} {low(q, .3):.3f}')
CAP = 10
print('answers within 10 s only, steps up to 10 s, spread 1', ' '.join(f'{a:.0%}: {low(runs, a, 1., 10):.3f}' for a in (0, .1, .2, .3, .4, .5)))
CAP = 60
print('unknown giver, both named, by year', dict(Counter(e['date'].year for e in ev if e['kind'] == 'unknown')))
print('initiator cell filled, by year', dict(Counter(e['date'].year for e in ev if (e['raw'].get('E') or '').strip())))
print('receiver response, known giver', dict(Counter((e['raw'].get('P') or '').strip() for e in ev if e['kind'] == 'known')))
