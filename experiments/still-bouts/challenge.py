"""Hindsight only. Never feed an optimized schedule into a forecast."""
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as sc


def optimum(rows, k, value):
    """Prefix table and an independent suffix recursion. Exact cardinality k."""
    impossible = (-math.inf, ())
    dp = [[(0., ())] + [impossible] * k]
    for i, c in enumerate(rows):
        j = i
        while j and c.mark.t - rows[j-1].mark.t < 60:
            j -= 1
        col = dp[-1].copy()
        for size in range(1, k+1):
            v, path = dp[j][size-1]
            col[size] = max(col[size], (v + value(c), path + (c.mark.line,)))
        dp.append(col)

    @lru_cache(None)
    def back(i, need):
        if not need:
            return 0.
        if len(rows)-i < need:
            return -math.inf
        skip = back(i+1, need)
        j = next((h for h in range(i+1, len(rows))
                  if rows[h].mark.t - rows[i].mark.t >= 60), len(rows))
        return max(skip, value(rows[i]) + back(j, need-1))

    best, lines = dp[-1][k]
    chosen = [x for x in rows if x.mark.line in lines]
    assert len(chosen) == k and list(sc.spaced([x.mark for x in chosen])) == [x.mark for x in chosen]
    assert math.isclose(best, back(0, k), abs_tol=1e-10)
    assert math.isclose(best, sum(map(value, chosen)), abs_tol=1e-10)
    return best / k, lines


def triple(cases):
    edges = [(a, b) for a in cases if a.mark.role == 0 for b in cases
             if b.mark.role == 1 and abs(a.depth-b.depth) <= 20
             and abs(a.mark.t-b.mark.t) >= 60]
    print('061b edges', len(edges))
    for group in combinations(edges, 3):
        times = sorted(x.mark.t for edge in group for x in edge)
        if all(v-u >= 60 for u, v in zip(times, times[1:])):
            print('061b witness', *(f'{a.mark.line}/{b.mark.line}' for a, b in group))
            return 16
    return 15


def main(folder):
    paths = sc.sources(folder)
    bounds = {r['tag']: r for r in sc.table(sc.ROOT/'experiments/behaviour-labels/deployments.csv')}
    marks = defaultdict(list)
    for line, row in enumerate(sc.table(paths.pop('codas')), 2):
        if row['Tag'] in paths and float(row['nClicks']) >= 3 and row['Focal']:
            u = float(row['TsTo'])
            marks[row['Tag']].append(sc.Mark(line, u, u+float(row['Duration']), int(float(row['Focal']))))
    saved = Counter()
    for r in Path(__file__).with_name('result.txt').read_text().splitlines():
        if r.startswith('case sw') and r.split()[3] == '0':
            saved[r.split()[1]] += 1
    assert sum(saved.values()) == 38
    per_day = defaultdict(lambda: defaultdict(list))
    for tag, file in sorted(paths.items()):
        key = sc.s06.tag_of(file)
        track = sc.Track(file, bounds[key])
        rows = []
        for m in sorted(marks[tag], key=lambda x: (x.t, x.line)):
            t = m.t
            if track.history(t) == 'still' and track.covered(t, t+30):
                z = track.at(t)
                rows.append(sc.Case(key[:-1], tag, m, z, z-track.at(t-30),
                                    track.at(t+30)-z, False, False))
        if tag == 'sw061b':
            print('sharp ceiling', triple(rows))
        group = [c for c in rows if c.mark.role == 0]
        if not saved[tag]:
            assert not group
            continue
        print(tag, 'covered', len(group), 'keep', saved[tag])
        for name, value in [('gain', lambda c: c.gain), ('positive', lambda c: c.residual > 0)]:
            v, witness = optimum(group, saved[tag], value)
            per_day[name][key[:-1]].append(v)
            print(name, f'{v:.9f}', *witness)
    for name, groups in per_day.items():
        z = {d: mean(vals) for d, vals in groups.items()}
        print(name, 'maximum', f'{mean(z.values()):.9f}')
        for d in sorted(z):
            print(d, f'{z[d]:.9f}', 'omit', f'{mean(x for day,x in z.items() if day!=d):.9f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
