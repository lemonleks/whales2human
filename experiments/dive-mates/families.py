"""Checks made after the second agent's review.  python3 -I families.py PHOTOS FAMILIES
How whales that are not on the published family list were treated, and what it changes. Needs numpy and mates.py beside it."""
import sys, os, re, importlib.util as iu, collections as C
import numpy as np
q = iu.spec_from_file_location('mates', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mates.py')); m = iu.module_from_spec(q); q.loader.exec_module(m)
P, F = sys.argv[1:3]
listed = {r['ID#']: r['Social Unit'] for r in m.xlsx(F) if r.get('Social Unit')}
S = m.load(P, F); f = [x for x in m.table(S) if x[4]]; W = {w for x in f for w in x[1:3]}
new = {w for w in W & set(S.fam) if w not in listed}
print('1. Whales of the main set', len(W), '| on the published list', len(W & set(listed)), '| put into a family by presence', len(new), '| no family', len(W-set(S.fam)))
print('   pairs whose family rests on presence:', sum(x[8] != 'other' and not (x[1] in listed and x[2] in listed) for x in f), 'of', len(f))

def famrow(x, fam): a, b = fam.get(x[1]), fam.get(x[2]); return x[:8]+((a if a and a == b else 'other'),)
g = [famrow(x, listed) for x in f]
def span(v, w, col, B=10000):
    rng = np.random.default_rng(2); y = np.array([x[5] for x in v], float); a = np.array([x[3] for x in v]); u = {k: i for i, k in enumerate(sorted({x[col] for x in v}))}
    j = np.array([u[x[col]] for x in v]); n = len(u); k = rng.multinomial(n, np.full(n, 1/n), size=B); s = [k@np.bincount(j, w*z*t, n) for z in (a, ~a) for t in (y, 1)]
    with np.errstate(all='ignore'): e = 100*(s[0]/s[1]-s[2]/s[3])
    return '%+.1f to %+.1f' % tuple(np.quantile(e[np.isfinite(e)], [.025, .975]))
print('\n2. Ranges of A, both seen again')
for lab, w in (('each date one vote', m.weigh(f)), ('each pair of dives one vote', np.ones(len(f)))):
    print(f'   {lab}: dates drawn {span(f, w, 0)} | families drawn, as in the program {span(f, w, 8)} | families drawn, published list only {span(g, w, 8)}')

print('\n3. D, dealt again 1000 times: difference expected, p')
o = m.gap(f)[2]
class Alone(dict):
    def get(self, k, d=None): return dict.get(self, k, k)          # a whale without a family is a family of its own and never moves
def run(lab, fam):
    T = m.Sea(); T.days, T.fam = S.days, fam; z = m.dealt(T, 1000, 1)[:, 2]; z = z[np.isfinite(z)]
    print('   %s: %+.1f, p %.2f' % (lab, z.mean(), (1+(z >= o-1e-9).sum())/(1+len(z))), flush=True)
run('as in the program, all whales without a family count as one family', dict(S.fam))
run('whales without a family stay in place', Alone(S.fam))
run('published list only, all others stay in place', Alone(listed))

print('\n4. Cluster numbers split by the 15 minute rule')
by = C.defaultdict(list)
for r in m.xlsx(P):
    if r.get('Cluster'): by[int(r['Date']), r['Cluster']].append((float(r['TrueTime'])*1440, float(r['DateTime'])%1*1440))
for i, lab in ((0, 'column TrueTime (program)'), (1, 'column DateTime (second agent)')):
    d = {(k, a) for k, v in by.items() for a, b in zip(sorted(x[i] for x in v), sorted(x[i] for x in v)[1:]) if b-a > m.SPLIT}
    print(f'   {lab}:', len(d), '| under cluster number 0:', sum(float(k[1]) == 0 if re.fullmatch(r'[\d.]+', k[1]) else 0 for k, a in d), '| gaps within 0.01 minute of the limit:', sum(abs(b-a-m.SPLIT) < .01 for v in by.values() for a, b in zip(sorted(x[i] for x in v), sorted(x[i] for x in v)[1:])))
