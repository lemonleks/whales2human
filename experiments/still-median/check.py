"""Replay T-5072 from the two published summaries. Standard library only."""
from collections import defaultdict, namedtuple
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean, median


def read(name, digest):
    data = (Path(__file__).resolve().parent.parent / 'still-bouts' / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return [line.split() for line in data.decode().splitlines() if line.strip()]


table = read('result.txt', 'ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa')
manifest = read('verify.txt', 'f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32')
dates = {r[2]: r[1] for r in table if r[0] == 'tag'}
Case = namedtuple('Case', 'day tag line role clean residual')
rows = [Case(dates[r[1]], r[1], r[2], int(r[3]), r[4:6] == ['1', '1'],
             Decimal(r[7]) - Decimal(r[6]))
        for r in table if r[0] == 'case' and r[1] != 'tag']
days = sorted({x.day for x in rows})
index = {line: (tag, role) for tag, role, *ids in manifest
         if tag.startswith('sw') and role in ('0', '1') for line in ids}
assert len(rows) == len(index) == 62 and len(days) == 6
for x in rows:
    assert index[x.line] == ('sw' + x.day[2:4] + '_' + x.tag[2:], str(x.role))


def fit(values):
    # Independently find the endpoints minimizing total absolute deviation.
    costs = {a: sum(abs(a-b) for b in values) for a in set(values)}
    best = min(costs.values())
    opt = [a for a in costs if costs[a] == best]
    assert median(values) == (min(opt) + max(opt)) / 2
    return median(values)


def losses(r, pooled, specific):
    return abs(r), abs(r-pooled), abs(r-specific)


def averages(groups):
    return tuple(map(mean, zip(*groups)))


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def score(sample, mask=0, detail=False, targets=days):
    scores = []
    for day in targets:
        test = [x for x in sample if x.day == day and x.role == 0]
        if not test:
            continue
        train = [x for x in sample if x.day != day]
        chosen = [x.residual for x in train if x.role == (mask >> days.index(x.day)) & 1]
        if not chosen:
            return None
        pooled = fit([x.residual for x in train])
        specific = fit(chosen)
        tags = defaultdict(list)
        for x in test:
            loss = losses(x.residual, pooled, specific)
            tags[x.tag].append(loss)
            if detail:
                print('case', x.tag, x.line, x.residual, fmt(loss))
        result = averages([averages(g) for g in tags.values()])
        scores.append(result)
        if detail:
            print('day', day, len(test), fmt([pooled, specific]), fmt(result),
                  'gain', fmt([result[1]-result[2]]))
    return averages(scores) if scores else None


for other in (2, 0):
    toy = [Case(days[1], 'a', '', role, True, Decimal(other*role))
           for role in (0, 0, 1, 1)] + [Case(days[0], 'b', '', 0, True, Decimal(0))]
    assert score(toy, targets=days[:1]) == (0, other/2, 0)

print('case tag line residual MAE(trend pooled specific)')
print('day date n offsets(pooled specific) MAEs gain_vs_pooled')
base = score(rows, detail=True)
print('all', fmt(base))
for day in days:
    print('omit', day, fmt(score([x for x in rows if x.day != day])))
clean = [x for x in rows if x.clean]
print('restricted', len(clean), 'targets', sum(x.role == 0 for x in clean))
print('restricted MAEs', fmt(score(clean, detail=True)))
control = [s[2] for m in range(64) if (s := score(rows, m))]
print('supported', len(control), 'as good or better',
      sum(v <= base[2]+Decimal('1e-10') for v in control),
      'min median max', fmt([min(control), median(control), max(control)]))
