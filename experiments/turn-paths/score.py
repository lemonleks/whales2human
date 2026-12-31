"""Audit the T-3445 answer key. Standard library, Python 3.11+."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/turn-consensus'))
sys.dont_write_bytecode = True
import windows

MS = D('.001')
MODES = ('none', 'primary', 'delete', 'double', 'tail')


def marks(row):
    times = [D(row['TsTo'])]
    for k in range(1, int(row['nClicks'])):
        try:
            gap = D(row[f'ICI{k}'])
        except ArithmeticError:
            break
        if not gap.is_finite() or gap <= 0:
            break
        times.append(times[-1] + gap)
    return times


def shared(rows, times):
    by_tag = defaultdict(list)
    for i, series in times.items():
        by_tag[rows[i]['Tag']].extend((t, i) for t in series)
    bad = set()
    for seq in by_tag.values():
        seq.sort()
        for k, (t, i) in enumerate(seq):
            for m in range(k+1, len(seq)):
                u, j = seq[m]
                if u-t > MS:
                    break
                if i != j:
                    bad.update(((i, t), (j, u)))
    return bad


def segment(tag, t):
    if tag == 'sw078c' and t >= 16346:
        return None
    if tag == 'sw119b':
        return None if D('1019.2') <= t <= D('1023.2') else int(t > 1023)
    if tag == 'sw091a':
        return None if t == 6432 else int(t > 6432)
    return 0


def align(pair, rows, times, bad, counts):
    a, b = [times[i] for i in pair]
    if len(a) != len(b) or len(a) < 3 or any(
            len(times[i]) != int(rows[i]['nClicks']) for i in pair):
        counts['count'] += 1
        return []
    for k in range(1, len(a)):
        x, y = a[k]-a[k-1], b[k]-b[k-1]
        if min(x, y) < 15*MS or abs(x-y) > 2*MS:
            counts['gaps'] += 1
            return []
    # Gaps >=15 ms make each +/-1 ms match unique, bidirectionally.
    points = []
    counts['candidate_clicks'] += len(a)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if abs((x-a[0]) - (y-b[0])) > MS:
                continue
            seg = tuple(segment(rows[p]['Tag'], t) for p, t in zip(pair, (x, y)))
            if None in seg:
                counts['masked_marks'] += 1
            elif (pair[0], x) in bad or (pair[1], y) in bad:
                counts['shared_marks'] += 1
            else:
                points.append(((x+y)/2, y-x, seg, min(i, j) >= 2))
    if len(points) < 3:
        counts['few'] += 1
        return []
    counts['series'] += 1
    counts['points'] += len(points)
    return points


def conflicts(series, mode):
    if mode == 'none':
        return ()
    if mode == 'tail':
        series = [[p for p in s if p[3]] for s in series]
        series = [s if len(s) >= 2 else [] for s in series]
    factor = 2 if mode == 'double' else 1
    edges = []
    for i, j in combinations(range(len(series)), 2):
        violations = [(k, l) for k, (t, y, seg, _) in enumerate(series[i])
                      for l, (u, z, other, _) in enumerate(series[j])
                      if seg == other and abs(y-z) > factor*(6*MS*abs(t-u)+2*MS)]
        if violations and (mode != 'delete' or
                           all(len(set(side)) > 1 for side in zip(*violations))):
            edges.append((i, j))
    # Within a series all included lags lie within 1 ms of its opening lag.
    return tuple(edges)


def mappings(labels):
    values = sorted(set(labels))
    if len(values) == 1:
        values.append(None)
    # A partial map can always be extended without increasing cost.
    return permutations(values, 2)


def gains(x, y, z, cue, control):
    u, v = x == z, y == z
    hit = u if cue > 0 else v
    return hit-u, hit-v, hit-(u if control > 0 else v)


@lru_cache(None)
def optimize(left, right, edges, queries, axis, sign):
    """For every cost within two edits, plus no cap, keep an attaining history."""
    n = len(left)
    # Sweep the graph. Retain the last two bits and any earlier bit still
    # needed for an edge crossing the cut. Histories use high bits for later calls.
    before = [0]*n
    keep = [0]*n
    for i, j in edges:
        before[j] |= 1 << i
        for k in range(i, j):
            keep[k] |= 1 << i
    decisions = dict(queries)
    result = {}
    bound = 2*n
    for mapping in [None, *product(mappings(left), mappings(right))]:
        costs = [tuple(sum(m[c] != label for m, label in zip(mapping, pair))
                       if mapping else 0 for c in (0, 1)) for pair in zip(left, right)]
        lower = [0]*(n+1)
        for i in reversed(range(n)):
            lower[i] = lower[i+1] + min(costs[i])
        if lower[0] > bound+2:
            continue
        states = {(0, 0): (0, 0, 0)}
        for i in range(n):
            new = {}
            for (_, paid), (score, second, bits) in states.items():
                for c in (0, 1):
                    price = paid + costs[i][c]
                    if price + lower[i+1] > bound + 2:
                        continue
                    if bits & before[i] != (0 if c else before[i]):
                        continue
                    total, tie = score, second
                    if i in decisions:
                        g = gains(bits >> (i-2) & 1, bits >> (i-1) & 1,
                                  c, *decisions[i])
                        total += sign*g[axis]
                        tie += g[1]
                    history = bits | (c << i)
                    key = (history & (keep[i] | (3 << i >> 1)), price)
                    new[key] = max(new.get(key, (-n-1, 0, 0)), (total, tie, history))
            states = new
        for (_, paid), value in states.items():
            key = paid if mapping else None
            result[key] = max(result.get(key, (-n-1, 0, 0)), value)
            if mapping:
                bound = min(bound, paid)
    if None not in result:
        raise ValueError('Two paths impossible')
    return bound, {k-bound if k is not None else None: v for k, v in result.items()
                   if k is None or k <= bound+2}


def aggregate(items, pooled=False):
    """Combine blocks with a single shared extra-edit budget."""
    sizes = Counter()
    for day, size, _, _ in items:
        sizes[day] += size
    weights = {d: Fraction(1, sum(sizes.values()) if pooled else
                           sizes[d]*sum(bool(v) for v in sizes.values()))
               for d in sizes if sizes[d]}
    if not weights:
        return None
    best = {0: (0, 0, ()), None: (0, 0, ())}
    for day, _, start, local in items:
        new = {}
        for (used, (s, t, path)), (cost, (u, v, bits)) in product(best.items(), local.items()):
            if (used is None) != (cost is None):
                continue
            budget = None if used is None else used+cost
            if budget is not None and budget > 2:
                continue
            w = weights.get(day, 0)
            value = (s+w*u, t+w*v, path+((start, cost, bits),))
            new[budget] = max(new.get(budget, (-2, 0, ())), value)
        best = new
    return best[0], max(v for k, v in best.items() if k is not None), best[None]


def guess(u, v):
    """Position at V click two. Ignore any subsequent marks."""
    first, second = u[1]-u[0], v[1]-v[0]
    return int(second > first) - int(second < first)


def prepare(path):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp/'s19a.csv').write_bytes(path.read_bytes())
        (tmp/'pairs.csv').write_bytes((ROOT/'tools/coda-pairs.csv').read_bytes())
        panel = list(windows.blocks(tmp, True))
        with (tmp/'s19a.csv').open(newline='') as f:
            rows = dict(enumerate(csv.DictReader(f), 2))
    times = {i: marks(row) for i, row in rows.items()}
    bad = shared(rows, times)
    shared_rows = {i for i, _ in bad}
    counts = defaultdict(Counter)
    blocks = []
    for key, links, left, right, candidates in panel:
        day = key[0][:5]
        tally = counts[day]
        series = [align(pair, rows, times, bad, tally) for pair in links]
        graphs = {mode: conflicts(series, mode) for mode in MODES}
        queries, clean = {}, {}
        for j, cue in windows.issues(candidates).items():
            for u, v, w in zip(*links[j-2:j+1]):
                assert guess(times[u], times[v]) == cue
                assert guess(times[u][:2], times[v][:2]) == cue
                assert times[v][1] < times[w][0]
            control = 1
            if j >= 3:
                t, u = (times[links[k][0]] for k in (j-3, j-2))
                if len(t) >= 2 and t[1] < u[0] and t[1]-t[0] < u[1]-u[0]:
                    control = -1
            queries[j] = cue, control
            if not any(shared_rows.intersection(p) for p in links[j-2:j+1]):
                clean[j] = cue, control
            raw = []
            for side, labels in enumerate((left, right)):
                hit = labels[j-2 if cue > 0 else j-1] == labels[j]
                raw.append(hit)
                tally[f'hits{side}'] += hit
                tally[f'U{side}'] += labels[j-2] == labels[j]
                tally[f'V{side}'] += labels[j-1] == labels[j]
            tally['disagree'] += raw[0] != raw[1]
        tally['clean'] += len(clean)
        tally['timed_triples'] += sum(all(series[j-2:j+1]) for j in queries)
        tally['positions'] += len(links)
        for i, j in graphs['primary']:
            touched = [links[k][0] for k in queries if k-2 <= i <= k or k-2 <= j <= k]
            print('conflict', links[i], links[j], 'same', left[i] == left[j],
                  right[i] == right[j], 'adjacent', j == i+1, 'touches W lines', touched,
                  'survives', [m for m in MODES[2:] if (i, j) in graphs[m]])
        timed = {j: v for j, v in queries.items() if all(series[j-2:j+1])}
        blocks.append((day, links[0][0], left, right, graphs,
                       {'all': queries, 'clean': clean, 'timed': timed}))
    for day, c in counts.items():
        print(day, dict(c))
    return blocks


def run(blocks, mode, panel='all'):
    tables = defaultdict(list)
    cost = Counter()
    for day, start, left, right, graphs, panels in blocks:
        q = tuple(panels[panel].items())
        for axis, sign in product(range(3), (-1, 1)):
            minimum, results = optimize(left, right, graphs[mode], q, axis, sign)
            tables[axis, sign].append((day, len(q), start, results))
        cost[day] += minimum
    print('\n' + mode, panel, 'edits', sum(cost.values()), dict(cost))
    print('percentage points: min/max vs U,V,T at minimum, +2, unrestricted')
    groups = {'equal': set(), 'pool': set(), **{'omit'+d: {d} for d in cost},
              'adjacent': {'sw090', 'sw091'}, 'singletons': {'sw078', 'sw133'},
              **{d: set(cost)-{d} for d in cost}}
    for name, omit in groups.items():
        outputs = []
        for (axis, sign), items in tables.items():
            out = aggregate([item for item in items if item[0] not in omit], name == 'pool')
            if not out:
                break
            outputs.append([float(100*sign*v[0]) for v in out])
            if name == 'equal' and (axis, sign) == (0, 1):
                u, v, history = out[1]
                print('best +2 vs U and paired gain vs V', u, v)
                print('extra edits at block starts', [(s, k) for s, k, _ in history if k])
                if mode == 'primary' and panel == 'all':
                    print('witness (first left line : integer, earliest bit lowest)')
                    print(' '.join(f'{s}:{bits}' for s, _, bits in history))
        if outputs:
            print(name, *(' '.join(f'{x:.4f}' for x in col) for col in zip(*outputs)))


if __name__ == '__main__':
    data = prepare(Path(sys.argv[1]))
    for variant in MODES:
        run(data, variant)
    run(data, 'primary', 'clean')
    for variant in ('none', 'primary'):
        run(data, variant, 'timed')
