"""Recount nine scenarios from binomial day totals via multinomial enumeration."""
import csv
from collections import Counter
from itertools import combinations_with_replacement
from math import comb, factorial
from pathlib import Path
import sys

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('results.csv')
with source.open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == 34
for row in rows:
    for kind in ('original', 'sign'):
        parts = [float(row[name]) for name in (kind+'_pass', 'inconclusive', kind+'_retire')]
        assert min(parts) >= 0 and abs(sum(parts)-1) < 2e-11
for f in [1, 2, 3]:
    masses = Counter()
    for a in range(5):
        for b in range(5):
            masses[a-b] += comb(4, a)*f**a*(10-f)**(4-a)*comb(4, b)*9**(4-b)
    for d in [5, 9, 10]:
        old = other = total = 0
        for seq in combinations_with_replacement(range(-4, 5), d):
            weight = factorial(d)
            for k, count in Counter(seq).items():
                weight = weight // factorial(count) * masses[k]**count
            total += weight
            w = sum(v > 0 for v in seq)
            loss = sum(v < 0 for v in seq)
            if w == d:
                old += weight
            if (10*sum(seq) >= 4*d and
                    20*sum(comb(w+loss, j) for j in range(loss+1)) <= 2**(w+loss)):
                other += weight
        assert total == 10**(8*d)
        [row] = [r for r in rows if r['model'] == 'independent' and
                 int(r['dates']) == d and r['pairs_per_date'] == '4' and
                 float(r['fast_risk']) == f/10]
        for k, v in [('original_pass', old), ('sign_pass', other)]:
            assert format(v/total, '.12g') == row[k]
print('34 probability partitions and 9 independent two-rule counts passed.')
