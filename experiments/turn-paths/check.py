"""Recount from the two pinned CSVs without importing either analysis."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from functools import cache
from fractions import Fraction as F
from itertools import accumulate, combinations, product
from pathlib import Path


def load(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def clicks(record):
    yield F(record['TsTo'])
    for j in range(1, int(record['nClicks'])):
        try:
            d = F(record['ICI'+str(j)])
        except ValueError:
            return
        if d <= 0:
            return
        yield d


def incompatible(p, q, scale=1):
    a, b = p
    x, y = q
    return 1000*abs((b-y)-(a-x)) > scale*(2+3*abs((a-x)+(b-y)))


def may_check(links, ts):
    raw = [list(zip(ts[i], ts[j], strict=True)) for i, j in links]
    assert len(raw) == 7 and all(len(r) == 5 for r in raw)
    all_marks = sum(raw, [])
    alternatives = []
    a, b = links[2]
    for x, y in product(combinations(ts[a], 4), combinations(ts[b], 4)):
        alternatives.append(all_marks[:10]+list(zip(x, y))+all_marks[15:])
    singles = [all_marks[:i]+all_marks[i+1:] for i in range(35)]
    print('May series 3 lag spread in ms',
          float(1000*(max(q-p for p,q in raw[2])-min(q-p for p,q in raw[2]))))
    # Added after opening the draft to make the failing comparison explicit.
    x, y = (ts[k][4]-ts[k][3] for k in links[2])
    jump, allowance = 1000*abs(x-y), 2+3*(x+y)
    assert jump == F("61.4818") and allowance == F("3.2189042")
    print("May W, fourth to fifth, difference and limit in ms", float(jump), float(allowance))
    for scale in [1, 2]:
        print('May scale', scale, 'one path, then 3691 separate')
        for label, cases in [('intact', [all_marks]), ('omit', singles), ('rematch', alternatives)]:
            wins = [0, 0]
            for index, sample in enumerate(cases):
                for separate in range(2):
                    fits = all(not incompatible(p, q, scale)
                                          for p, q in combinations(sample, 2)
                                          if not separate or (p in raw[0]) == (q in raw[0]))
                    wins[separate] += fits
                    if label == 'omit' and fits and not separate:
                        print('delete series, ordinal (one based)', index//5+1, index%5+1)
            print(label, len(cases), wins)


def key(i):
    return tuple(rows[i][x] for x in ('Tag', 'REC', 'Bout'))


def screen(i, j):
    a, b = ts[i], ts[j]
    if len(a) != len(b) or len(a) < 3 or any(
            len(ts[l]) != int(rows[l]['nClicks']) for l in (i, j)):
        return []
    for p, q, x, y in zip(a, a[1:], b, b[1:]):
        if 1000*min(q-p, y-x) < 15 or 1000*abs((q-p)-(y-x)) > 2:
            return []
    keep = []
    for p, q in product(a, b):
        if 1000*abs((p-a[0])-(q-b[0])) > 1:
            continue
        if key(j)[0] == 'sw078c' and q >= 16346:
            continue
        if key(j)[0] == 'sw119b' and 10192 <= 10*q <= 10232:
            continue
        if key(i)[0] == 'sw091a' and p == 6432:
            continue
        if (p, i) not in shared and (q, j) not in shared:
            keep.append((p, q))
    return keep if len(keep) >= 3 else []


def graph(links, tracks):
    edges = set()
    for i, j in combinations(range(len(links)), 2):
        a, b = map(lambda l: key(l)[0], links[i])
        for (x, y), (p, q) in product(tracks[i], tracks[j]):
            if a == 'sw091a' and min(x, p) < 6432 < max(x, p):
                continue
            if b == 'sw119b' and 10*min(y, q) < 10192 < 10*max(y, q):
                continue
            if incompatible((x, y), (p, q)):
                assert i+1 == j  # specific to this pinned replay
                edges.add(i)
                break
    return edges


def answer(u, v, w):
    if any(ties[key(i), ts[i][0]] > 1 for i in (u, v, w)):
        return None
    if next_row.get(u) != v or next_row.get(v) != w:
        return None
    a, b, c = ts[u], ts[v], ts[w]
    if len(a) < 2 or len(b) < 2 or a[1] >= b[0] or b[1] >= c[0]:
        return None
    if b[0]-a[0] > 7 or c[0]-b[0] > 4:
        return None
    diff = b[1]-b[0]-a[1]+a[0]
    return None if diff == 0 else int(diff < 0)


def names(side):
    choices = set(side) | {None}
    return [(x, y) for x, y in product(choices, repeat=2) if x != y or x is None]


def recount(labels, edges, queries, witness):
    # Upper bound by allowing every renaming, including partial ones.
    # Work backwards with a remaining budget and the next two colors.
    n = len(labels)
    tables = []
    for a, b in product(*(names(side) for side in zip(*labels))):
        prices = [[(a[c] != x)+(b[c] != y) for c in (0, 1)] for x, y in labels]
        lower = [0]
        for k, pair in enumerate(prices):
            lower.append(lower[-1]+min(pair))
        tables.append((lower, prices))
    floor = min(lower[-1] for lower, _ in tables)
    # Obtain an unconstrained lower bound. The witness verifies attainability
    # across blocks except for the explicitly checked May edit.
    maximum = [-n-1]*3
    for lower, prices in tables:
        if lower[-1] > floor+2:
            continue

        @cache
        def search(i, budget, v, w):
            if budget < lower[i+1]:
                return -1000
            if i < 0:
                return 0
            scores = []
            for u in range(2):
                if i in edges and u == v:
                    continue
                gain = (v == w)-(u == w) if queries.get(i) else 0
                scores.append(gain+search(i-1, budget-prices[i][u], u, v))
            return max(scores)

        for budget in range(3):
            maximum[budget] = max(maximum[budget], search(n-1, floor+budget, -1, -1))
        search.cache_clear()
    assert maximum[0] >= -n
    assert all(witness[i] != witness[i+1] for i in edges)
    price = min(sum(p[c] for p, c in zip(prices, witness)) for _, prices in tables)
    return floor, price, maximum


def audit(witness):
    groups = defaultdict(list)
    for r in pairs:
        if r['table'] == 'S19A':
            groups[r['tag'], r['other_tag']].append((int(r['line']), int(r['other_line'])))
    blocks = defaultdict(list)
    for tags, group in groups.items():
        if tags[0][:5] == 'sw078' and tags != ('sw078a', 'sw078c'):
            continue
        counts = Counter(i for link in group for i in link)
        for i, j in group:
            if counts[i] == counts[j] == 1:
                blocks[key(i), key(j)].append((i, j))
    totals = defaultdict(Counter)
    scores = [defaultdict(lambda: [0]*3) for _ in range(3)]
    edge_list = []
    for group in blocks.values():
        links = sorted(group, key=lambda p: (ts[p[0]][0], p))
        start = links[0][0]
        day = key(start)[0][:5]
        tally = totals[day]
        tracks = [screen(*p) for p in links]
        edges = graph(links, tracks)
        edge_list.extend(links[i][0] for i in edges)
        tally['timed'] += sum(bool(r) for r in tracks)
        tally['marks'] += sum(map(len, tracks))
        truth = [(witness[start] >> i) & 1 for i in range(len(links))]
        labels = [tuple(rows[i]['Whale'] for i in p) for p in links]
        queries = {}
        for i in range(len(links)-2):
            views = [answer(*triple) for triple in zip(*links[i:i+3])]
            if None in views or views[0] != views[1]:
                continue
            queries[i] = views[0]
            w = truth[i+2]
            tally['n'] += 1
            tally['hits'] += truth[i+views[0]] == w
            tally['U'] += truth[i] == w
            tally['V'] += truth[i+1] == w
            if day == 'sw133':
                print('May decision', links[i:i+3], 'choose', 'UV'[views[0]],
                      'colors', truth[i:i+3])
        if start == 3691:
            assert len(set(labels)) == 1 and truth == [0, 1, 1, 1, 1, 1, 1]
            may_check(links, ts)
        for k, (constraints, q) in enumerate([(edges, queries), (set(), queries),
                (edges, {i: x for i, x in queries.items() if all(tracks[i:i+3])})]):
            floor, cost, gains = recount(labels, constraints, q, truth)
            if k == 0:
                tally['floor'] += floor
                tally['paid'] += cost
                assert cost-floor == 2*(start == 3691)
            old = scores[k][day]
            scores[k][day] = [max(old[j]+gains[m-j] for j in range(m+1)) for m in range(3)]
            if k == 2:
                tally['full'] += len(q)
    print('conflict starts', sorted(edge_list))
    for day, c in sorted(totals.items()):
        print(day, dict(c))
    for k, table in enumerate(scores):
        denom = 'full' if k == 2 else 'n'
        days = [d for d in totals if totals[d][denom]]
        for budget in (0, 2):
            best = max(sum(F(table[d][x], totals[d][denom]) for d, x in zip(days, split))
                       for split in product(range(budget+1), repeat=len(days))
                       if sum(split) == budget)/len(days)
            print(['primary', 'no constraints', 'timed'][k], budget, best)
            if budget == 2:
                assert best == (F(-19, 180) if k == 2 else F(1543, 15950))
    gain = [sum(F(c['hits']-c[b], c['n']) for c in totals.values())/len(totals)
            for b in ('U', 'V')]
    assert gain == [F(1543, 15950), F(2236, 7975)]
    print('verified witness', *gain)


if __name__ == '__main__':
    rows = dict(enumerate(load(Path(sys.argv[1]),
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'), 2))
    pairs = load(Path(__file__).resolve().parents[2]/'tools/coda-pairs.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    ts = {i: list(accumulate(clicks(r))) for i, r in rows.items()}
    ties = Counter((key(i), t[0]) for i, t in ts.items())
    shared = set()
    next_row = {}
    local, tags = defaultdict(list), defaultdict(list)
    for i, times in ts.items():
        local[key(i)].append((times[0], i))
        tags[key(i)[0]].extend((t, i) for t in times)
    for group in local.values():
        ids = [i for _, i in sorted(group)]
        next_row.update(zip(ids, ids[1:]))
    for seq in tags.values():
        seq.sort()
        for k, (t, i) in enumerate(seq):
            j = k-1
            while j >= 0 and 1000*(t-seq[j][0]) <= 1:
                if i != seq[j][1]:
                    shared.update(((t, i), seq[j]))
                j -= 1
    lines = Path(__file__).with_name('output.txt').read_text().splitlines()
    line = next(i for i, t in enumerate(lines) if t.startswith('witness ('))
    audit(dict(tuple(map(int, x.split(':'))) for x in lines[line+1].split()))
