"""Recount T01 #14 timing capacity. See link-plan.md. Python 3.10+."""
from bisect import bisect_left
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import floor
from pathlib import Path
import sys

S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
TAGS = ('106ab', '114ab', '119ab', '061b', '078abc', '085a', '090ab')
END = {'119a': 33440, '119b': 31580, '078a': 35570, '078c': 36143,
       '090a': 36851, '090b': 32480}
VIEWS = {(3517, 3422), (1350, 1501), (2156, 2441), (2171, 2456),
         (2182, 2470), (2210, 2498)}


def rows(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected version of {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(DictReader(stream))


def openings(source):
    tags = {d[:3]+c for d in TAGS for c in d[3:]}
    marks, calls = defaultdict(list), {}
    for i, row in enumerate(source, 2):
        tag = row['REC'][2:6]
        if tag not in tags:
            continue
        gaps = [float(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))]
        times = list(accumulate(gaps, initial=float(row['TsTo'])))
        marks[tag].extend((t, i) for t in times)
        if len(gaps) >= 4 and min(gaps[:4]) > 0:
            calls[i] = (tag, row['Whale'] == '1', gaps[:4], times[:5])
    contested = set()
    for points in marks.values():
        points.sort()
        for i, (t, key) in enumerate(points):
            j = i + 1
            while j < len(points) and points[j][0] - t < .002:
                if points[j][1] != key:
                    # Only the first five marks on the candidate side matter.
                    for mark, k in (points[i], points[j]):
                        if k in calls and mark in calls[k][3]:
                            contested.add(k)
                j += 1
    return calls, contested


def link(calls):
    by_tag = defaultdict(list)
    for k, (tag, _, gaps, times) in calls.items():
        by_tag[tag].append((k, gaps, times[0]))
    pairs = set()
    for d in TAGS:
        for a, b in combinations(d[3:], 2):
            bins = defaultdict(list)
            for x, y in product(by_tag[d[:3]+a], by_tag[d[:3]+b]):
                if all(abs(i-j) < .002 for i, j in zip(x[1], y[1])):
                    bins[round(y[2]-x[2])].append((x[0], y[0]))
            ranked = sorted(bins.values(), key=len, reverse=True)
            if ranked and len(ranked[0]) >= 5 and (len(ranked) == 1 or len(ranked[0]) > len(ranked[1])):
                pairs.update(ranked[0])
    return pairs


def listed(source):
    clean, all_links = set(), set()
    for r in source:
        if r['table'] != 'dialogues' or {r['tag'][2:], r['other_tag'][2:]} not in (
                {'119a','119b'}, {'078a','078c'}, {'090a','090b'}):
            continue
        key = (int(r['line']), int(r['other_line']))
        all_links.add(key)
        if not int(r['part']) and not int(r['click_twice'] or 0):
            clean.add(key)
    return all_links, clean


def directed(label, pairs, calls, contested, allow=False, clean=None):
    counts, result = Counter(), set()
    usage = Counter(i for link in pairs for i in link)
    for i, j in pairs:
        if i not in calls or j not in calls:
            counts['short'] += 1
        elif clean is not None and (i,j) not in clean:
            counts['part/repeat'] += 1
        elif not allow and max(usage[i], usage[j]) > 1:
            counts['multiple'] += 1
        elif calls[i][1] == calls[j][1]:
            counts['both' if calls[i][1] else 'neither'] += 1
        elif (sum(calls[i][2]) < .5) != (sum(calls[j][2]) < .5):
            counts['tempo'] += 1
        elif not allow and {i,j} & contested:
            counts['competing'] += 1
        else:
            result.add((i,j) if calls[i][1] else (j,i))
    assert len(result) + sum(counts.values()) == len(pairs)
    print(label, 'linked', len(pairs), 'excluded', dict(sorted(counts.items())), 'kept', len(result))
    return result


def cutoff(panel, calls):
    kept, lost = set(), Counter()
    for a,b in panel:
        (x,_,_,ta), (y,_,_,tb) = calls[a], calls[b]
        ends = {x: floor(10*ta[0]), y: floor(10*tb[4])+350}
        if floor(10*min(ta[0],tb[0])) < 154:
            lost['history'] += 1
        elif any(v >= 10*END[k] for k,v in ends.items()):
            lost['tag_end'] += 1
        elif ends.get('078c', 0) >= 163460:
            lost['clock'] += 1
        else:
            kept.add((a,b))
    print('cutoffs', dict(sorted(lost.items())), 'retained', len(kept))
    return kept


def capacity(graph):
    # A matching is a lower certificate. An equal-sized vertex cover proves optimality.
    mate = {}
    def place(f, seen):
        for s in sorted(graph[f]):
            if s not in seen:
                seen.add(s)
                if s not in mate or place(mate[s], seen):
                    mate[s] = f
                    return True
        return False
    for f in sorted(graph):
        place(f, set())
    left, right = set(graph) - set(mate.values()), set()
    todo = list(left)
    while todo:
        for s in graph[todo.pop()]:
            if s not in right:
                right.add(s)
                if mate[s] not in left:
                    left.add(mate[s])
                    todo.append(mate[s])
    assert len(set(mate.values())) == len(mate)
    assert all(s in graph[f] for s,f in mate.items())
    assert all(f not in left or adj <= right for f,adj in graph.items())
    assert len(mate) == len(graph) - len(left) + len(right)
    return len(mate)


def spacing(times):
    ordered = sorted(times)
    last, n, dp = -float('inf'), 0, [0]
    for j,t in enumerate(ordered):
        if t - last > 35:
            last, n = t, n+1
        k = bisect_left(ordered, t-35, 0, j)
        dp.append(max(dp[-1], 1+dp[k]))
    assert dp[-1] == n
    return n


def eligible(t, u):
    first, second = sorted((t, u))
    return 35 < second[2]-first[2] <= 900


def show(label, panel, calls):
    print(label, 'directed', len(panel), 'six retained', len(panel & VIEWS),
          'missing views', sorted(VIEWS-panel))
    print('sha256', sha256(''.join(f'{a},{b}\n' for a,b in sorted(panel)).encode()).hexdigest())
    groups = defaultdict(list)
    for a,b in sorted(panel):
        groups[calls[a][0],calls[b][0]].append((a,b))
    print('A B fast slow edges matching spaced_fast spaced_slow cap')
    dates = Counter({'119': 0, '078': 0, '090': 0})
    for x,y in sorted(groups):
        fast, slow = {}, {}
        for a,b in groups[x,y]:
            _,_,gaps,t = calls[b]
            (fast if sum(gaps) < .5 else slow)[a,b] = (t[0], b, t[4])
        graph = {f:{s for s in slow if eligible(fast[f],slow[s])} for f in fast}
        m = capacity(graph)
        u = spacing(fast[f][2] for f,v in graph.items() if v)
        v = spacing(slow[s][2] for s in set().union(*graph.values()))
        bound = min(m,u,v)
        print(x, y, len(fast), len(slow), sum(map(len, graph.values())), m,u,v,bound)
        dates[x[:3]] += bound
    print('by date', dict(dates), 'total', sum(dates.values()),
          'dates with capacity', sum(n>0 for n in dates.values()))
    for day,n in dates.items():
        if n == max(dates.values()):
            print('without', day, 'pairs at most', sum(dates.values())-n,
                  'dates at most', sum(v>0 for k,v in dates.items() if k != day))


def main(path, filename):
    calls, contested = openings(rows(path, S01))
    original = link(calls)
    a = directed('14', original, calls, contested)
    assert len(original) == 273 and len(a) == 97 and VIEWS <= a
    assert sum(sum(calls[b][2]) < .5 for _,b in a) == 25
    full, clean = listed(rows(filename, PAIRS))
    b = directed('3074', full, calls, contested, clean=clean)
    c = a | directed('3074 relaxed', full, calls, contested, allow=True)
    print('shared A and B', len(a & b), 'A only', len(a-b), 'B only', len(b-a))
    show('14 historical', a, calls)
    for title, links in [('14',a), ('3074',b), ('union',c)]:
        show(title, cutoff(links,calls), calls)


if __name__ == '__main__':
    assert spacing([0,35,35.125,70.125]) == 2
    assert not eligible((0,1,1),(35,2,36)) and eligible((0,1,1),(900,2,901))
    assert not eligible((0,1,1),(900,2,901.001))
    assert capacity({1:{3,4}, 2:{3}}) == 2
    if len(sys.argv) not in (2,3):
        raise SystemExit('Pass S01 dialogue CSV and optionally the pinned coda-pairs.csv')
    root = Path(__file__).resolve().parents[2]
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)==3 else root/'tools/coda-pairs.csv')
