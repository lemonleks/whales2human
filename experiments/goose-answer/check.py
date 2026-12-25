"""Second, separate count for plan.md, written from the plan's text by a reviewing agent.
python3 -I check.py Flight_masterfile.csv goose.py
goose.py is read as text for one thing only: the hand list of misspellings (SPELL), which the plan points to. Nothing of it is run."""
import ast, csv, io, math, re, sys
from collections import defaultdict
import numpy as np

table, scorer = sys.argv[1:3]
src = open(scorer).read()
SPELL = next(ast.literal_eval(n.value) for n in ast.parse(src).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SPELL')
RELATED = {'mate', 'trio', 'offspring', 'parent', 'family', 'siblings'}
UNIT = {'1 pair', 'one pair', '1 family', 'one family', 'family'}


def bird(x):
    x = ' '.join(x.lower().split()).strip(' .,')
    x = {'romy lindy hop': 'romy'}.get(x, x)
    if re.fullmatch(r'bj.*rn', x): x = 'bjorn'
    if x.startswith('lauffu'): x = 'lauffuss'
    return SPELL.get(x, x)


def split(s):
    if s.strip().lower() in {'', 'na', 'none', 'mone'}: return []
    s = re.sub('ben solo +batata', 'Ben solo, Batata', s, flags=re.I)
    s = re.sub('balmenach batate', 'Balmenach, Batate', s, flags=re.I)
    s = re.sub('romy lindy hop', 'Romy, Lindy Hop', s, flags=re.I)
    s = re.sub(r'\. +([A-Z])', r', \1', s)
    out = []
    for x in re.split(r'[,;/&]|\band\b| - ', s):
        x = bird(x)
        if x and x not in out: out.append(x)
    return out


def nobody(x): return 'clan' in x or x in {'all her goslings', 'kids', 'one more', 'rub'}


text = open(table, 'rb').read().decode('utf-8-sig', 'replace')
R = []
for k, r in enumerate(csv.DictReader(io.StringIO(text))):
    r = {a.strip(): (b or '').strip() for a, b in r.items() if a}
    listed = split(r['Fliers']); start = split(r['Focal'])
    size = int(r['GroupSize']) if r['GroupSize'].isdigit() else None
    R.append(dict(k=k, raw=r, day=r['Date'], start=start[0] if start else None, near=split(r['NearestNeighbour']),
                  common=split(r['RecCallsRes']), loud=split(r['DepCallsRes']),
                  lists=not {r['RecCallsRes'], r['DepCallsRes']} & {'', 'NA'}, ok=r['Success'] == 'Yes',
                  flew={x for x in listed if not nobody(x)},
                  complete=bool(listed) and not any(map(nobody, listed)) and size is not None and size <= len(listed)))

# companions
named = defaultdict(set)
for r in R:
    first = split(r['raw']['FirstDepRes'])
    if r['start'] and first and first[0] != r['start'] and r['raw']['FirstResRelation'].lower() in RELATED:
        named[r['start']].add(first[0]); named[first[0]].add(r['start'])
units = [(r['day'], r['flew']) for r in R if r['complete'] and r['raw']['Notes'].lower() in UNIT]


def linked(a, day):
    return named[a] | {y for d, f in units if d != day and a in f for y in f if y != a}


def tie(a, b, day):
    fl = [r['flew'] for r in R if r['day'] != day and (a in r['flew'] or b in r['flew'])]
    return (sum(a in f and b in f for f in fl) / len(fl), len(fl)) if fl else (0., 0)


def companion(a, b, day):
    la, lb = linked(a, day), linked(b, day)
    t, n = tie(a, b, day)
    return b in la or bool(la & lb) or (n >= 3 and t >= .5)


def records(kind, complete=True):
    out = []
    for r in R:
        if not (r['start'] and r['lists'] and r['ok'] and (r['complete'] or not complete)): continue
        s = r['start']
        if kind == 'A' and s not in r['flew']: continue
        for b in (r['near'] if kind == 'A' else r['common']):
            if b == s or nobody(b) or companion(s, b, r['day']): continue
            t, n = tie(s, b, r['day'])
            callers = {x for x in r['common'] + r['loud'] if not nobody(x)} - {b, s}
            out.append(dict(r=r, b=b, day=r['day'], x=int(b in r['loud'] or (kind == 'A' and b in r['common'])),
                            y=int(b in r['flew']), t=t if n >= 3 else 0., c=math.log1p(len(callers))))
    return out


def rest(v, H): return v - H @ np.linalg.lstsq(H, v, rcond=None)[0]


def compare(z, within):
    x, y, t, c = (np.array([q[k] for q in z], float) for k in 'xytc')
    if within:
        g = np.array([q['r']['k'] for q in z])
        H = np.column_stack([t] + [(g == u).astype(float) for u in np.unique(g)])
    else: H = np.column_stack([np.ones(len(z)), c, t])
    rx, ry = rest(x, H), rest(y, H)
    days = sorted({q['day'] for q in z}); d = np.array([days.index(q['day']) for q in z])
    num, den = np.bincount(d, rx * ry), np.bincount(d, rx * rx)
    est = num.sum() / den.sum(); rng = np.random.default_rng(2755)
    n = len(days)
    if n <= 16: S = np.array([[1 - 2 * (i >> j & 1) for j in range(n)] for i in range(2 ** n)])
    else: S = rng.choice([-1, 1], (200000, n))
    p = np.mean(np.abs(S @ num) >= abs(num.sum()) - 1e-9)
    W = rng.multinomial(n, [1 / n] * n, 20000); a, b = W @ num, W @ den
    lo, hi = np.percentile(a[b > 0] / b[b > 0], [2.5, 97.5])
    # forecast, each date from the others
    B = np.column_stack([np.ones(len(z)), c, t]); F = np.column_stack([B, x]); e = np.zeros((2, len(z)))
    for i in range(n):
        o = d == i
        for j, M in enumerate((B, F)): e[j, o] = (y[o] - M[o] @ np.linalg.lstsq(M[~o], y[~o], rcond=None)[0]) ** 2
    q = np.array([np.bincount(d, v) for v in e]); g = 1 - (W @ q[1]) / (W @ q[0])
    print(f'  {len(z)} records, {n} dates, {len({q["b"] for q in z})} birds, {len({q["r"]["k"] for q in z})} departures')
    print(f'  flew: with {int(y[x == 1].sum())} of {int(x.sum())}, without {int(y[x == 0].sum())} of {int((x == 0).sum())}')
    print(f'  extra share {est:+.3f} ({lo:+.3f} to {hi:+.3f}), p {p:.4f}; error taken off {1 - q[1].sum() / q[0].sum():+.1%} ({np.percentile(g, 2.5):+.1%} to {np.percentile(g, 97.5):+.1%})')


def split_table(z):
    return ', '.join(f'{n} {sum(q["y"] for q in z if q["x"] == x)} of {sum(q["x"] == x for q in z)}' for x, n in ((1, 'with'), (0, 'without')))


if __name__ == '__main__':
    good = [r for r in R if r['start'] and r['lists'] and r['ok'] and r['complete']]
    print(f'{len(R)} attempts, {len({r["day"] for r in R})} dates; {len(good)} count, starter flew in {sum(r["start"] in r["flew"] for r in good)} by the list of fliers, {sum(r["raw"]["FocalFlight"] == "Focal" for r in good)} by the column FocalFlight')
    print('PART 1. The plan')
    A = records('A')
    print('A, starter is in the list of fliers'); compare(A, False)
    A = [q for q in A if q['r']['raw']['FocalFlight'] == 'Focal']
    print('A, starter flew by the column FocalFlight (as the program under review reads it)'); compare(A, False)
    print('B'); compare(records('B'), True)
    print('A, unnamed fliers allowed'); compare([q for q in records('A', False) if q['r']['raw']['FocalFlight'] == 'Focal'], False)

    print('PART 2. Attacks, chosen after the score')
    print('2a. Neighbours counted as no companion whom other columns of the table show to be mate or family')
    shown = defaultdict(list)
    for r in R:
        w, s = r['raw'], r['start']
        if not s: continue
        call = {x for x in r['common'] + r['loud'] if not nobody(x)} - {s}
        if w['FamilyVocalRes'] == 'Mate' and len(call) == 1:
            shown[frozenset({s} | call)].append(f'attempt {w["#"]}: the only caller, and the family caller is "Mate"')
        if r['ok'] and r['complete'] and s in r['flew'] and w['GroupSize'].isdigit() and int(w['GroupSize']) > 1 and w['Non_fam_flier'] == '0':
            for b in r['flew'] - {s}: shown[frozenset({s, b})].append(f'attempt {w["#"]}: flew together, "0" fliers from outside the family, note "{w["Notes"]}"')
    kin = lambda q: shown.get(frozenset({q['r']['start'], q['b']}), [])
    for q in A:
        if kin(q): print(f'  attempt {q["r"]["raw"]["#"]}, {"answered" if q["x"] else "silent"}, {"flew" if q["y"] else "stayed"}; ' + '; '.join(kin(q)))
    K = [q for q in A if not kin(q)]
    print('A without them'); compare(K, False)
    print('A without them, the "2 unpaired" of attempt 612 and the third bird of the "Trio" of attempt 41 (attempt 101)')
    compare([q for q in K if q['r']['raw']['#'] not in ('612', '101')], False)
    print('B without them'); compare([q for q in records('B') if not kin(q)], True)

    print('2b. Did any OTHER bird that is no companion of the starter fly? (A without the kin of 2a)')
    other = lambda q: any(not companion(q['r']['start'], b, q['day']) and frozenset({q['r']['start'], b}) not in shown for b in q['r']['flew'] - {q['b'], q['r']['start']})
    for v, n in ((True, 'yes'), (False, 'no')):
        z = [q for q in K if other(q) == v]; print(f' {n}: {len(z)} records, {split_table(z)}'); compare(z, False)
    print(' both kinds in one fit, "another unrelated bird flew" (yes or no) held equal as well')
    x, y, t, c = (np.array([q[k] for q in K], float) for k in 'xytc'); o = np.array([float(other(q)) for q in K])
    days = sorted({q['day'] for q in K}); d = np.array([days.index(q['day']) for q in K]); H = np.column_stack([np.ones(len(K)), c, t, o])
    u, v = np.bincount(d, rest(x, H) * rest(y, H)), np.bincount(d, rest(x, H) ** 2); sg = np.random.default_rng(6).choice([-1, 1], (200000, len(days)))
    print(f'  extra share {u.sum() / v.sum():+.3f}, p {np.mean(np.abs(sg @ u) >= abs(u.sum()) - 1e-9):.4f}')
    print('  starter flew all alone:', split_table([q for q in A if len(q['r']['flew']) == 1]))

    print('2c. Share of draws of k dates that show A at p < .05: dates drawn without and with putting back')
    x, y, t, c = (np.array([q[k] for q in A], float) for k in 'xytc'); H = np.column_stack([np.ones(len(A)), c, t])
    days = sorted({q['day'] for q in A}); d = np.array([days.index(q['day']) for q in A]); u = np.bincount(d, rest(x, H) * rest(y, H))
    rng = np.random.default_rng(5); sg = rng.choice([-1, 1], (4000, 30))
    for k in (5, 8, 10, 15, 21):
        out = []
        for back in (False, True):
            h = 0
            for _ in range(4000):
                w = u[rng.choice(len(u), k, replace=back)]
                h += w.sum() > 0 and (1 + np.sum(np.abs(sg[:, :k] @ w) >= abs(w.sum()) - 1e-9)) / 4001 < .05
            out.append(h / 4000)
        print(f'  {k:2d} dates: without {out[0]:.0%}, with {out[1]:.0%}')
