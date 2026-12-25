"""After the review of T-2781: three numbers for the page. No vote, standard library only.

  python3 -I review.py CHECK2.PY CHECK2_LIMITS.PY feb.xlsx july.csv
1. The reviewer's chance of 36 or fewer, worked out a second way: random draws kept only where each dolphin gives as often
   as it really did in that run, instead of a sum over all orders.
2. How often the first line of the planned rule (p more <= .025) would be met with these runs and these givers.
3. Is each July row the first touch of its clip, giver and receiver in the February file?
"""
import contextlib, csv, importlib.util, io, random, sys
from collections import defaultdict
sys.dont_write_bytecode = True


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


c2_path, lim_path, feb, july = sys.argv[1:5]
c2 = module('c2', c2_path)
sys.argv = [lim_path, c2_path, feb]                    # check2_limits.py reads its own arguments
with contextlib.redirect_stdout(io.StringIO()):
    lim = module('lim', lim_path)
events = c2.load(feb)
runs = c2.make_runs(events)


def draw(run, ans, rng, want=4000):
    """Changes at steps up to 60 s in made-up runs with the real number of touches by each dolphin."""
    n, a = len(run), run[0]['g']
    k = sum(e['g'] == a for e in run)
    near = [y['sec'] - x['sec'] <= 60 for x, y in zip(run, run[1:])]
    out = []
    while len(out) < want:
        p = rng.random()                               # habit of every kind, as planned: Beta(1, 1)
        s = [rng.random() < p]
        for q in near:
            s.append(not s[-1] if q and rng.random() < ans else rng.random() < p)
        if sum(s) == k:
            out.append(sum(x != y and q for x, y, q in zip(s, s[1:], near)))
    return out


print('chance of 36 or fewer, given how often each dolphin really gave (habits of every kind)')
rng = random.Random(9)
for ans in (.1, .2, .3):
    sets = [draw(r, ans, rng) for r in runs]
    for s in sets:
        rng.shuffle(s)
    sums = [sum(x) for x in zip(*sets)]
    print(f'  answers {ans:.0%}: random draws {sum(x <= 36 for x in sums) / len(sums):.3f}, exact sum {lim.low(runs, ans):.3f}')


def total(ans, spread):
    d = {0: 1.}
    for r in runs:
        new = defaultdict(float)
        for x, p in d.items():
            for y, w in lim.rundist(r, ans, spread, 60).items():
                new[x + y] += p * w
        d = new
    return d


lim.CAP = 60
null = total(0., 1.)
need = min(c for c in null if sum(p for x, p in null.items() if x >= c) <= .025)
print(f'\nwith these runs and givers the planned rule needs {need} of 97 changes or more; chance to reach that')
for spread, word in ((4., 'habits nearly even'), (1., 'habits of every kind'), (.3, 'very one-sided')):
    print(f'  {word}: ' + ', '.join(f'answers {a:.0%} {sum(p for x, p in total(a, spread).items() if x >= need):.2f}'
                                    for a in (.2, .3, .4, .5, .7)))

first = defaultdict(list)
for e in events:
    if e['kind'] == 'known':
        first[e['clip'].upper(), e['g'], c2.name(e['raw']['K'])].append(e['sec'])
with open(july, encoding='utf-8-sig', newline='') as f:
    rows = list(csv.reader(f))[1:]
both = [r for r in rows if c2.name(r[4]) and c2.name(r[10]) and c2.name(r[4]) != c2.name(r[10])]
hit = sum(abs(round(float(r[2]) * 1440) - min(first[r[0].strip().upper(), c2.name(r[4]), c2.name(r[10])])) <= 1 for r in both)
print(f'\nJuly file: {len(rows)} rows, {len(both)} with giver and receiver known by name, '
      f'{hit} of them the first touch of that clip, giver and receiver in February')
