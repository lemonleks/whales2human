"""Independent replay using manifest groups, explicit weights and order statistics."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent / 'still-bouts'
cases = {r[2]: r for line in (root/'result.txt').read_text().splitlines()
         if (r := line.split()) and r[0] == 'case'}
groups = {}
for line in (root/'verify.txt').read_text().splitlines():
    tag, flag, *ids = line.split()
    if tag.startswith('sw') and flag in ('0', '1'):
        for key in ids:
            row = cases[key]
            groups[key] = tag[:-1], tag, flag, float(row[7])-float(row[6])

for strict in (False, True):
    records = [v for k, v in groups.items() if not strict or cases[k][4:6] == ['1','1']]
    test = [v for v in records if v[2] == '0']
    dates = {v[0] for v in test}
    scores = [0., 0., 0.]
    for d, t, _, y in test:
        weight = 1 / len(dates) / len({b for a,b,_,_ in test if a == d})
        weight /= sum(b == t for _,b,_,_ in test)
        scores[0] += weight * abs(y)
        for i, flags in enumerate(('01', '0'), start=1):
            z = sorted(r for a,_,f,r in records if a != d and f in flags)
            mid = len(z)//2
            scores[i] += weight * abs(y - (z[mid]+z[~mid])/2)
    print(len(test), len(dates), *(round(s, 6) for s in scores))
