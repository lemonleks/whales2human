"""What the measure does where NOBODY was lost. Opens no company within two years of a loss in the family itself.
Usage: python3 -I blind.py PHOTOS.xlsx REPORT.txt"""
import collections as C, datetime as D, importlib.util, math, os, random, sys
sp = importlib.util.spec_from_file_location('loss', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loss.py'))
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
s = L.Data(*L.load(sys.argv[1], sys.argv[2]))
nf = C.defaultdict(list)
for d, spot, ids, _ in s.enc:
    k = len({s.of[i] for i in ids if i in s.of})
    if k:
        nf[spot, (D.date.fromordinal(d).year - 2003) // 4 * 4 + 2003].append(k)
for k, v in sorted(nf.items()):
    print(k, 'encounters', len(v), 'with two families or more %.2f' % (sum(x > 1 for x in v) / len(v)))
lo, hi = s.enc[0][0] + L.W, s.enc[-1][0] - L.W
for name, value in (('number of other families', L.others), ('any other family', L.company)):
    got, level = {}, []
    for f in s.fam:
        t = lo
        while t <= hi:
            if not any(t - L.W < x <= t + L.W for x in s.losses[f]):
                x, why = s.case(f, t, t, value)
                if x is not None:
                    got.setdefault(f, []).append(x)
                    w = s.window(f, s.refs(f, t, t), t - L.W, t, value)
                    level += [sum(map(sum, w.values())) / sum(map(len, w.values()))]
            t += 91
    print('\n' + name)
    for f, x in got.items():
        print('  ', f, 'dates', len(x), 'mean %+.2f, root mean square %.2f' % (sum(x) / len(x), math.sqrt(sum(b * b for b in x) / len(x))))
    a = [b for x in got.values() for b in x]
    fam = [sum(b * b for b in x) / len(x) for x in got.values()]
    print('   families', len(got), 'dates', len(a), 'level %.2f' % (sum(level) / len(level)),
          'root mean square: dates %.3f, families equal %.3f' % (math.sqrt(sum(b * b for b in a) / len(a)), math.sqrt(sum(fam) / len(fam))))
