"""Do tests in plans merged since 24 December pass as often as promised? Repeats T-2563 on later plans.

score.py table          the promise read from every row of promises.csv
score.py power          what this comparison can see; uses the promises as first read
score.py check REPO     every quote stands in its plan, on its page and in the printed output at the commit of the frame
score.py order REPO     which promises stood in the plan before its outcome was there
score.py score [FILE]   the three questions of plan.md, and what is shown beside them
score.py first          the same as first scored, before the corrections in corrected.csv
score.py agree          first and corrected rows score the same in either order, and the first as in first-score.txt

FILE is outcomes.csv if not named. Reading of a promise and fit of the cut are those of
../promised-power/score.py, imported unchanged. Only the standard library.
"""
import importlib.util, os, random, re, subprocess, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('parent', os.path.join(HERE, '..', 'promised-power', 'score.py'))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
S.HERE = HERE
AT = 'ceccb33f59'               # main at which the frame was drawn
SEED, DRAWS, GRID = 20261231, 10000, 200
FROZEN, FLAT = .368, .29        # of T-2563, committed before any test of this sample was read
PLACE = {'elsewhere': .18, 'same place': .58, 'some new places': .59}
FEW_TESTS, FEW_OWNERS = 15, 5


def rows(name, first_score=False):
    """a table, or the table as it stood at the first score: corrected.csv holds every change since"""
    t = S.rows(name)
    if first_score:
        for c in S.rows('corrected.csv'):
            if c['column'] == 'whole row':
                t = [r for r in t if r['id'] != c['id']]
            elif c['table'] == name:
                next(r for r in t if r['id'] == c['id'])[c['column']] = c['was']
    return placed(t, rows('places.csv', first_score)) if name == 'promises.csv' else t


def placed(t, places):
    """every promise carries its own place, so that two versions of a row cannot mix"""
    where = {p['id']: [set(p[k].split('; ')) for k in ('seen', 'tested')] for p in places}
    for r in t:
        seen, tested = where[r['id']]
        r['place'] = 'same place' if tested <= seen else 'some new places' if tested & seen else 'elsewhere'
    return t


def group(r):
    return r['place']


def at(r, f):
    """chance of a pass if the part f of the size seen is there"""
    w, _, curve = S.read(r)
    return S.line(curve, f) if r['scale'] else w


FORECASTS = {'promise': lambda r: S.read(r)[0], 'cut .368': lambda r: at(r, FROZEN), 'flat .29': lambda r: FLAT,
             'cut by place': lambda r: at(r, PLACE[group(r)])}


def grid(r, kept={}):
    """kept by the curve itself and not by the id, since a corrected row has the id of the old one"""
    w, _, curve = S.read(r)
    k = bool(r['scale']), w, tuple(curve)
    if k not in kept:
        kept[k] = [at(r, i / GRID) for i in range(GRID + 1)]
    return kept[k]


def owners(t):
    """for each owner: passes and passes expected at each f, of the tests that have a size"""
    g = defaultdict(lambda: [0, [0.] * (GRID + 1)])
    for r, y in t:
        if r['scale']:
            g[r['owner']][0] += y
            g[r['owner']][1] = [a + b for a, b in zip(g[r['owner']][1], grid(r))]
    return g


def solve(items):
    """f whose expected passes equal the passes; items are (times drawn, passes, expected)"""
    k, lo, hi = sum(n * y for n, y, _ in items), 0, GRID
    while lo < hi:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if sum(n * e[m] for n, _, e in items) >= k else (m + 1, hi)
    return lo / GRID


def middle(v):
    v = sorted(v)
    return v[int(.025 * len(v))], v[min(int(.975 * len(v)), len(v) - 1)]


def redraw(names, draws=DRAWS, seed=SEED):
    rng, names = random.Random(seed), sorted(names)
    for _ in range(draws):
        yield Counter(rng.choices(names, k=len(names)))


def fit(t, draws=DRAWS):
    g = owners(t)
    if not g:
        return None, (None, None)
    best = solve([(1, *g[o]) for o in g])
    return best, middle([solve([(n, *g[o]) for o, n in c.items()]) for c in redraw(g, draws)])


def first(lo, hi):
    one, cut = lo <= 1 <= hi, lo <= FROZEN <= hi
    return ('Cannot tell' if one and cut else 'Promises are right now' if one else
            'Repeats' if cut else 'Still too high, by another amount' if hi < 1 else '?')


def say(name, t, draws=DRAWS):
    if not t:
        return print(f'  {name:44} none')
    f, (lo, hi) = fit(t, draws)
    tail = f'f {f:.2f} ({lo:.2f} to {hi:.2f})' if f is not None else ''
    print(f'  {name:44}{len(t):3} tests of {len({r["owner"] for r, _ in t}):2} owners, '
          f'{sum(S.read(r)[0] for r, _ in t):5.1f} promised, {sum(y for _, y in t):3} passed; {tail}')


def table():
    for r in rows('promises.csv'):
        w, how, c = S.read(r)
        print(f"{r['id']} #{r['pr']:<5}{w:.3f} {how:9}{group(r):16}", ' '.join(f'{g:.2f}:{p:.2f}' for g, p in c), '|', r['test'])


def world(job, worlds=400, draws=400):
    """one line of the power table"""
    kept, f, spread = job
    rs, rng, c, passes = rows('promises.csv', True), random.Random(SEED), Counter(), 0
    for _ in range(worlds):
        part = {o: min(max(f + rng.uniform(-spread, spread), 0), 1) for o in sorted({r['owner'] for r in rs})}
        t = [(r, rng.random() < at(r, part[r['owner']])) for r in rs if rng.random() < kept]
        g = owners(t)
        c[first(*middle([solve([(n, *g[o]) for o, n in d.items()]) for d in redraw(g, draws, rng.random())]))] += 1
        passes += sum(y for _, y in t)
    return (f'  {kept:.0%} of the tests scored, true part {f:<6}{"with spread" if spread else "":13}'
            f'{passes / worlds:5.1f} pass; ' + ', '.join(f'{k} {v / worlds:.0%}' for k, v in c.most_common()))


def places(job, worlds=400, draws=400):
    a, b = job
    rs, rng, hit = rows('promises.csv', True), random.Random(SEED), 0
    for _ in range(worlds):
        t = [(r, rng.random() < at(r, a if group(r) == 'elsewhere' else b)) for r in rs if group(r) != 'some new places']
        hit += middle(gap(t, draws, rng.random()))[0] > 0
    return f'  {a} and {b}: shown in {hit / worlds:.0%}'


def power():
    rs = rows('promises.csv', True)
    print(f'{len(rs)} tests of {len({r["plan"] for r in rs})} plans and {len({r["owner"] for r in rs})} owners, '
          f'{sum(S.read(r)[0] for r in rs):.1f} passes promised if all are scored')
    print('places:', dict(Counter(map(group, rs))), '| known:', dict(Counter(r['known'] for r in rs)))
    print('read as:', dict(Counter(S.read(r)[1] for r in rs)), '| covers:', dict(Counter(r['covers'] for r in rs)))
    print('\nFirst question, 400 made-up samples a line, whole owners drawn 400 times in each.')
    print('"with spread": every owner has a part of its own, drawn evenly from f - .3 to f + .3 and kept in 0 to 1')
    jobs = [(kept, f, s) for kept in (1, .6) for f, s in ((1, 0), (.7, 0), (.5, 0), (FROZEN, 0), (FROZEN, .3), (.2, 0))]
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        a, b = ex.map(world, jobs), ex.map(places, ((FROZEN, FROZEN), (.18, .58)))
        print(*a, sep='\n')
        print('\nSecond question: true parts elsewhere and at the same place, all tests scored')
        print(*b, sep='\n')


def gap(t, draws=DRAWS, seed=SEED):
    """f at the same place less f elsewhere, whole owners drawn anew; draws without one of the two are left out"""
    a, b = (owners([x for x in t if group(x[0]) == k]) for k in ('elsewhere', 'same place'))
    out = []
    for c in redraw(set(a) | set(b), draws, seed):
        x, y = ([(n, *g[o]) for o, n in c.items() if o in g] for g in (a, b))
        if x and y:
            out.append(solve(y) - solve(x))
    return out


def scored(name='outcomes.csv', flip=None, first_score=False, outside=False):
    out = {o['id']: o for o in rows(name, first_score)}
    t = []
    for r in rows('promises.csv', first_score):
        o = out.get(r['id'])
        v = o and ((flip and o.get(flip)) or o['passed'])
        if v in ('yes', 'no') and not r['late'] and not r['open_then'] and (r['sample'] == 'main' or outside):
            t.append((r, v == 'yes'))
    return t


def third(t):
    err = {k: [(r['owner'], (f(r) - y) ** 2) for r, y in t] for k, f in FORECASTS.items()}
    for k, v in err.items():
        print(f'  {k:14}{sum(e for _, e in v) / len(v):.3f}')
    by = {k: defaultdict(lambda: [0, 0.]) for k in err}
    for k, v in err.items():
        for o, e in v:
            by[k][o][0] += 1
            by[k][o][1] += e
    n = {o: x[0] for o, x in by['promise'].items()}
    wins = Counter()
    for c in redraw(n):
        m = sum(n[o] * j for o, j in c.items())
        e = {k: sum(by[k][o][1] * j for o, j in c.items()) / m for k in by}
        for k in e:
            wins[k] += e[k] < e['flat .29']
    for k in 'promise', 'cut .368', 'cut by place':
        print(f'  {k} is nearer than the flat rate in {wins[k] / DRAWS:.1%} of the draws')
    print('  the place helps' if wins['cut by place'] >= .975 * DRAWS else '  not shown that the place helps')


def score(name='outcomes.csv', first_score=False):
    t, rs = scored(name, None, first_score), rows('promises.csv', first_score)
    out = {o['id']: o for o in rows(name, first_score)}
    for r in rs:
        o = out.get(r['id'], {})
        mark = 'outside' if r['sample'] != 'main' else 'late' if r['late'] else 'open then' if r['open_then'] else {'yes': 'passed', 'no': 'no pass'}.get(o.get('passed'), 'not counted')
        print(f"{r['id']} #{r['pr']:<5}{S.read(r)[0]:.2f} {mark:12}{group(r):16}| {r['test']}")
    print('\nFIRST QUESTION')
    say('all counted tests', t)
    f, (lo, hi) = fit(t)
    enough = len(t) >= FEW_TESTS and len({r['owner'] for r, _ in t}) >= FEW_OWNERS
    print('  verdict:', first(lo, hi) if enough else 'none, too few tests')
    print('\nSECOND QUESTION')
    for k in 'elsewhere', 'same place', 'some new places':
        say(k, [x for x in t if group(x[0]) == k])
    d = middle(gap(t))
    print(f'  same place less elsewhere: 95% {d[0]:+.2f} to {d[1]:+.2f}:', 'shown' if d[0] > 0 else 'not shown')
    if not first_score:
        print('  f rests on the tests that have a size. The others count as passed or not, but say nothing about f:')
        for k in 'all', 'elsewhere', 'same place', 'some new places':
            x = [(r, y) for r, y in t if r['scale'] and k in ('all', group(r))]
            print(f'    {k:18}{len(x):3} tests, {sum(at(r, 1) for r, _ in x):5.1f} promised, {sum(y for _, y in x):3} passed')
    print('\nTHIRD QUESTION, mean squared error')
    third(t)
    print('\nSHOWN, DECIDING NOTHING')
    say('outcome not known when the promise was read', [x for x in t if x[0]['known'] == 'no'])
    seen = {}
    for x in t:
        seen.setdefault(x[0]['plan'], x)
    say('first test of each plan', list(seen.values()))
    say('stated promises', [x for x in t if S.read(x[0])[1] == 'stated'])
    for k in 'rule', 'limit':
        say({'rule': 'number for the whole rule', 'limit': 'number for the limit on p alone'}[k], [x for x in t if x[0]['covers'] == k])
    say('without doubtful promises', [x for x in t if not x[0]['doubt']])
    say('without made-up numbers', [x for x in t if x[0]['owner'] != 'ivanbaluta'])
    say('doubtful outcomes towards a pass', scored(name, 'for', first_score))
    say('doubtful outcomes against a pass', scored(name, 'against', first_score))
    if not first_score:
        say('without plans begun before the cutoff', [x for x in t if not x[0]['early']])
        say('with the tests that the search missed (X)', scored(name, outside=True))
        say('as first scored, see corrected.csv', scored(name, None, True))
    for o in sorted({r['owner'] for r, _ in t}):
        say(f'without {o}', [x for x in t if x[0]['owner'] != o])


def agree():
    """the first and the corrected rows in one run, in both orders, and the first rows against first-score.txt"""
    def one(version):
        t = scored(first_score=version)
        return fit(t), middle(gap(t)), [(r['id'], y, group(r), S.read(r), grid(r)) for r, y in t]
    got = []
    for order in (True, False), (False, True):
        grid.__defaults__[0].clear()
        got.append({version: one(version) for version in order})
    for version, name in (True, 'first rows'), (False, 'corrected rows'):
        (f, (lo, hi)), d, t = got[0][version]
        print(f'{name:15}{len(t):3} tests, f {f:.3f} ({lo:.3f} to {hi:.3f}), same place less elsewhere {d[0]:+.3f} to {d[1]:+.3f}')
        if got[0][version] != got[1][version]:
            raise SystemExit('DIFFERENT when the other version is scored first')
    (f, (lo, hi)), d, _ = got[0][True]
    with open(os.path.join(HERE, 'first-score.txt')) as x:
        printed = x.read()
    for line in f'f {f:.2f} ({lo:.2f} to {hi:.2f})\n  verdict', f'same place less elsewhere: 95% {d[0]:+.2f} to {d[1]:+.2f}:':
        if line not in printed:
            raise SystemExit(f'NOT in first-score.txt: {line}')
    print('the same in both orders, and as in first-score.txt')


def check(repo):
    todo = [(r['id'], f"experiments/{r['plan']}", r['quote']) for r in S.rows('promises.csv')]
    if os.path.exists(os.path.join(HERE, 'outcomes.csv')):
        for o in S.rows('outcomes.csv'):
            if o['passed']:
                todo += [(o['id'], o['where'], o['quote']), (o['id'], o['second'], o['printed'])]
    with ThreadPoolExecutor(8) as ex:
        text = dict(zip({p for _, p, _ in todo}, ex.map(lambda p: S.flat(S.git(repo, 'show', f'{AT}:{p}')), {p for _, p, _ in todo})))
    bad = [(i, p) for i, p, q in todo if not q or S.flat(q) not in text[p]]
    for x in bad:
        print('not found:', *x)
    print(f'{len(todo) - len(bad)} quotes found, {len(bad)} not')


def git(repo, *a):
    """as in the parent, but stops if git fails for another reason than a file that was not there yet"""
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, errors='replace')
    if r.returncode and not re.search('does not exist in|exists on disk, but not in', r.stderr):
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout


def order(repo):
    """the promise must stand in a version of the plan at which neither page nor printed output held the outcome"""
    out = {o['id']: o for o in S.rows('outcomes.csv') if o['passed'] in ('yes', 'no')}
    todo = [r for r in S.rows('promises.csv') if r['id'] in out]
    S.git = git
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda r: S.place(repo, AT, r, out[r['id']]), todo))
    for r, (n, of, c, there) in zip(todo, got):
        if there or n > 1:
            print(f"{r['id']} {r['plan']}: first in version {n} of {of}, {c}", '- OUTCOME ALREADY THERE' if there else '')
    print(f'{len(todo)} promises, {sum(x[3] for x in got)} with the outcome already there')


if __name__ == '__main__':
    a = sys.argv[1:] or ['']
    {'table': table, 'power': power, 'check': check, 'order': order, 'score': score, 'agree': agree,
     'first': lambda: score(first_score=True)}.get(a[0], lambda *_: print(__doc__))(*a[1:])
