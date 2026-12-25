"""Second reader: does the stated power depend on every loss adding a further rise?
Uses the invented worlds of loss.py, unchanged except for WHEN the rise is present.
python3 -I check_power.py PHOTOS.xlsx report.txt ROUNDS"""
import importlib.util, os, random, sys, math, collections as C
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loss.py')).read()
OLD = 'effect * sum(d > a for a in eps[f])'
assert src.count(OLD) == 1
KINDS = {'each loss adds a further rise (as in synthetic.txt)': OLD,
         'one step at the first loss, then stays': 'effect * any(d > a for a in eps[f])',
         'a rise that lasts two years after each loss': 'effect * any(a < d <= b + W for a, b, _ in s.episodes(f))'}
for size in (0.7, 1.1):
    for name, new in KINDS.items():
        L = {'__name__': 'loss'}; exec(compile(src.replace(OLD, new), 'loss.py', 'exec'), L)
        s = L['Data'](*L['load'](sys.argv[1], sys.argv[2])); rng = random.Random('check'); got = C.Counter(); m = []
        for _ in range(int(sys.argv[3])):
            x = L['world'](s, rng, sd=1.0, effect=size)
            v, b = L['vote'](L['table'](x, L['others'])), L['vote'](L['table'](x, L['others'], L['W']))
            got[L['verdict'](v, b)] += 1; m.append(v[0])
        n = sum(got.values())
        print('strength %.1f | %-52s | mean before correction %+.2f | MORE, both kinds %2.0f%% | NO LARGE RISE %2.0f%% | undecided %2.0f%%' % (
            size, name, sum(m) / n, 100 * (got['MORE'] + got['MORE, REASON OPEN']) / n, 100 * got['NO LARGE RISE'] / n, 100 * got['UNDECIDED'] / n), flush=True)
