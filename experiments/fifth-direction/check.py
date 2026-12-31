"""Independent recount from CSV and run.py stdout, using Decimal clocks."""
import csv
from collections import Counter
from decimal import Decimal as D
from itertools import accumulate
from math import log
from pathlib import Path
import sys

lines = Path(sys.argv[2]).read_text().splitlines()
reported = {int(s[3]): s for s in map(str.split, lines) if s[0] == 'pair'}
days = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a'.split()
r = {n: row for n, row in enumerate(csv.DictReader(Path(sys.argv[1]).read_text().splitlines()), 2)
     if row['REC'][2:6] in days}
clock, gap = {}, {}
for n, row in r.items():
    g = []
    if n not in {52, 129, 3514}:
        for j in range(1, min(5, int(row['nClicks']))):
            v = D(row['ICI'+str(j)])
            if v < D('.015'):
                break
            g.append(v)
    gap[n] = list(map(float, g))
    clock[n] = list(accumulate([D(row['TsTo'])]+g))


def forecast_error(n, train):
    # Median in log space equals log of geometric mean of middle two.
    def key(k):
        return sum(log(gap[n][j]/gap[k][j])**2 for j in range(3)), k
    v = sorted(gap[k][3] for k in sorted(train, key=key)[:24])
    return gap[n][3]/(v[11]*v[12])**.5


found = set()
checked = set()
for rec in sorted({v['REC'] for v in r.values()}):
    ids = [i for i in r if r[i]['REC'] == rec]
    t = {i: clock[i][0] for i in ids}
    unique = Counter(t.values())
    for b in ids:
        earlier = [i for i in ids if t[i] < t[b]]
        if not earlier or len(clock[b]) != 5:
            continue
        a = max(earlier, key=t.get)
        if unique[t[a]]+unique[t[b]] != 2 or t[b]-t[a] > 5 or r[a]['Whale'] == r[b]['Whale']:
            continue
        if len(clock[a]) != 5 or clock[a][-1]+D('.05') > clock[b][3]:
            continue
        if any(abs(x-y) <= D('.002') for x in clock[a] for y in clock[b][:4]):
            continue
        history = {r[k]['Whale']: k for k in sorted(ids, key=lambda i: clock[i][-1])
                   if len(clock[k]) == 5 and clock[k][-1] < t[a]}
        if not all(r[k]['Whale'] in history for k in (a, b)):
            continue
        pa, pb = (history[r[k]['Whale']] for k in (a, b))
        assert list(map(int, reported[b][2:6])) == [a, b, pa, pb]
        found.add(b)
        day = rec[2:6]
        if day in checked:
            continue
        train = [k for k in r if len(clock[k]) == 5 and r[k]['REC'][2:6] in days[:7]
                 and r[k]['REC'][2:6] != day]
        u, v, w, z = [forecast_error(k, train) for k in (a, b, pa, pb)]
        errors = [1000*gap[b][3]*abs(1-(z*f)**.5/v) for f in (1, u, w)]
        assert all(abs(x-float(y)) < .000051 for x, y in zip(errors, reported[b][7:10]))
        checked.add(day)
assert found == set(reported) and len(checked) == 13
print(len(found), 'scored pairs, histories agree,', len(checked), 'forecast triples checked')
