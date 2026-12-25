"""Checks made AFTER the score and AFTER the review of 25 December 2026. python3 -I after_review.py PHOTOS FAMILIES. Needs numpy and neighbour.py beside it."""
import sys, os, re, importlib.util, collections as C
import numpy as np
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('neighbour', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neighbour.py')); m = importlib.util.module_from_spec(_s); _s.loader.exec_module(m)
PATHS = sys.argv[1:3]; N = 400; T = m.xlsx(PATHS[1]); X = m.Data(*PATHS)

print('A. What the table of families says about the 23 added whales')
used = {w for d in X.days for c in X.day[d] for w in c[0]}; two = {}
for r in T:
    if '_' in r['ID#'] and r.get('Social Unit'):
        for w in re.findall(r'\d{4,5}', r['ID#']):
            if w in used and w not in X.listed: two.setdefault(w, set()).add(r['Social Unit'])
print('grown whales used', len(used), 'listed alone', len(used & X.listed), 'more named in a two-whale sample with a family', len(two))
print({w: ''.join(sorted(f))+(' as in rule 3' if f == {X.fam[w]} else ', rule 3 said '+X.fam[w]) for w, f in sorted(two.items())})
print('in the table with an empty family, yet given one by rule 3:', {r['ID#']: X.fam[r['ID#']] for r in T if not r.get('Social Unit') and r['ID#'] in used})
with_ = C.defaultdict(C.Counter)
for d in X.days:
    for c in X.day[d]:
        for w in ('5973', '6069', '6087', '5742'):
            if w in c[0]:
                for f in {X.fam[v] for v in c[0] if v in X.listed}: with_[w][f] += 1
print('clusters shared with whales listed alone, by family:', {w: dict(v) for w, v in with_.items()})

def rule(lab, drop=(), fam=None):
    Y = m.Data(*PATHS); Y.fam.update(fam or {}); Y.day = {d: [[c[0]-set(drop), *c[1:]] for c in L if c[0]-set(drop)] for d, L in Y.day.items()}; Y.days = sorted(Y.day)
    print('\n'+lab, flush=True); m.show(m.rule(m.parts(Y.day, Y), m.deals(Y, N, 1), 10000))

male = sorted(r['ID#'] for r in T if r.get('Sex') == 'Male' and r['ID#'] in used)
print('\nmales among the grown whales', male)
rule('B. The whole rule without the grown whales that the table calls male', male)
rule('C. The whole rule with families F and U as one, as they became by 2009', fam={w: 'F' for w, f in X.fam.items() if f == 'U'})

print('\nD. A yardstick for the forecast: error taken off when company is made up, mean and middle 80% of 40 seas')
for sea in ('deal', 'fixed:0.5', 'fixed:1', 'fixed:2'):
    R = C.defaultdict(list)
    for i in range(40):
        t = m.tables(m.world(X, sea, np.random.default_rng([6, i])), X.times, X.fam)
        for k, w in m.WINDOWS.items():
            for a, v in m.skill(t, *w, np.random.default_rng(0), 20)[0].items(): R[k, a].append(100*v[0])
    for k in m.WINDOWS: print(f'{sea}, {k}: '+' | '.join('%s %+.1f%% (%+.1f to %+.1f)' % (a, np.mean(R[k, a]), *np.quantile(R[k, a], [.1, .9])) for a in ('base -> near', 'base -> past', 'past -> both')), flush=True)
