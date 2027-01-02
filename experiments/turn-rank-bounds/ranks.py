"""Exact shared-label completions of T-3401. Python 3.11+, standard library."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
from itertools import combinations, product
from pathlib import Path

DIGEST = '1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c'
CELLS = list(product('DM', ('n25', 'n80')))


def load():
    path = Path(__file__).resolve().parents[1]/'turn-window'/'anchors.csv'
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Unexpected turn-window table')
    rows = list(csv.DictReader(io.StringIO(data.decode('utf8'))))
    assert len(set(r['id'] for r in rows)) == len(rows) == 35
    keep, agreed, single, flow = {}, {}, {}, Counter()
    binary = {'0', '1'}
    for r in rows:
        i = r['id']
        if r['flag'] == 'roles':
            flow[i[0], 'roles'] += 1
            continue
        if any(r[k] not in binary for k in ('A','B','overlap')):
            flow[i[0], 'visual'] += 1
            continue
        assert all(r[k].isdigit() for k in ('n25','n80'))
        keep[i] = r
        votes = [int(r[k]) for k in ('judge1','judge2') if r[k] in binary]
        if len(votes) == 2 and votes[0] == votes[1]:
            agreed[i] = votes[0]
        elif len(votes) == 1:
            single[i] = votes[0]
        flow[i[0], 'fixed' if i in agreed else 'free'] += 1
    print('flow', sorted(flow.items()))
    return keep, agreed, single


def rank(rows, ids, cell, condition):
    # Each positive label earns one point per lower count and loses
    # one per higher count in its stratum. Same-label terms cancel.
    group, column = cell
    strata = defaultdict(list)
    for i in sorted(ids):
        if i[0] == group:
            r = rows[i]
            strata[r['A'], r['overlap'], r['B'] if condition else None].append(i)
    pairs, weight, support = 0, {}, []
    for members in strata.values():
        n = len(members)
        pairs += n*(n-1)//2
        counts = {i:int(rows[i][column]) for i in members}
        if len(set(counts.values())) > 1:
            support.append(members)
        for i, c in counts.items():
            weight[i] = sum((c > d)-(c < d) for d in counts.values())

    def score(labels):
        informative = any(len({labels[i] for i in s}) > 1 for s in support)
        return sum(w*labels[i] for i,w in weight.items()), informative
    return pairs, score


def classify(values):
    if 'fail' in values:
        return 'fail'
    return 'open' if 'open' in values else 'pass'


def audit(rows, fixed, free, condition):
    ids = set(fixed).union(free)
    prior = {i:int(rows[i]['B']) for i in ids}
    votes = list(product((0,1), repeat=len(free)))
    verdicts = {v:[] for v in votes}
    print('fixed B' if condition else 'parent', len(ids), 'free', *free)
    for cell in CELLS:
        pairs, score = rank(rows, ids, cell, condition)
        p, ok = score(prior)
        future = []
        for v in votes:
            f, supported = score(fixed | dict(zip(free,v)))
            future.append(f)
            result = 'pass' if f > max(p,0) else 'fail'
            if not supported or (not ok and not condition):
                result = 'open'
            verdicts[v].append(result)
        print(*cell, 'pairs', pairs, 'prior', p, 'future', min(future), max(future),
              'delta', min(future)-p, max(future)-p,
              sorted(Counter(s[-1] for s in verdicts.values()).items()))
    final = {v:classify(states) for v,states in verdicts.items()}
    print('joint', sorted(Counter(final.values()).items()))
    if not free:
        return
    for j, name in enumerate(free):
        print('toggle', name, sum(final[v] != final[v[:j]+(1,)+v[j+1:]]
                                  for v in votes if v[j] == 0))
    for target in sorted(set(final.values())):
        for size in range(len(free)+1):
            witnesses = []
            for subset in combinations(range(len(free)), size):
                possible = defaultdict(set)
                for v, result in final.items():
                    possible[tuple(v[j] for j in subset)].add(result)
                for bits, choices in possible.items():
                    if choices == {target}:
                        witnesses.append([f'{free[j]}={b}' for j,b in zip(subset,bits)])
            if witnesses:
                print('force', target, 'size', size, 'ways', len(witnesses), witnesses)
                break


if __name__ == '__main__':
    rows, fixed, single = load()
    assert (len(rows),len(fixed),len(single)) == (22,15,5)
    for condition in (False,True):
        audit(rows, fixed, [], condition)
        for labels in (fixed, fixed | single):
            audit(rows, labels, sorted(rows.keys()-labels.keys()), condition)
