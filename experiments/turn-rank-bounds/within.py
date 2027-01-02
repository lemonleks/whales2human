"""Same-file stress test for #5440. All scores are integer numerators."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ranks import load, CELLS


def sign(x):
    return (x > 0) - (x < 0)


def differences(rows, group, column):
    # Orient each pair from earlier to later scene in its own file.
    scene = sorted((i for i in rows if i.startswith(group)),
                   key=lambda i: F(rows[i]['time']))
    matched = []
    prior = []
    for i, j in combinations(scene, 2):
        a, b = rows[i], rows[j]
        if any(a[k] != b[k] for k in ('A', 'overlap')):
            continue
        total = int(b[column])-int(a[column])
        same = a['source'] == b['source']
        if a['B'] != b['B'] and total:
            prior.append(same)
        if not same or a['B'] != b['B']:
            continue
        assert F(a['time']) < F(b['time'])
        last = 'last'+column[1:]
        late = int(b[last])-int(a[last])
        matched.append((i, j, total-late, late))
    print(group, column, 'prior informative within/all', sum(prior), len(prior),
          'fixed B within', len(matched))
    if group == 'M':
        print('earlier later delta early delta late', matched)
    return matched


def scores(pairs, labels, q):
    weights = [1 if q is None else sign(late-q*early)
               for _, _, early, late in pairs]
    return [sum(w*(y[j]-y[i]) for w, (i, j, _, _) in zip(weights, pairs))
            for y in labels]


def main():
    rows, fixed, lone = load()
    free = sorted(rows.keys()-fixed.keys())
    labels = [fixed | dict(zip(free, bits)) for bits in product((0, 1), repeat=len(free))]
    all_ids = set(range(len(labels)))
    binding = {k for k, y in enumerate(labels) if lone.items() <= y.items()}
    print('free', *free, 'assignments', len(labels), 'binding', len(binding))
    cells = [differences(rows, *cell) for cell in CELLS]
    cuts = sorted({F(l, e) for pairs in cells for _, _, e, l in pairs if e})
    tests = [cuts[0]-1, cuts[-1]+1] + cuts + [(a+b)/2 for a, b in zip(cuts, cuts[1:])]
    print('cuts', len(cuts), *cuts)
    print('regions including ties', len(tests))

    threshold = []
    positive = all_ids.copy()
    for cell, pairs in zip(CELLS, cells):
        order, total, rate = [scores(pairs, labels, q) for q in (None, -1, F(1, 2))]
        positive &= {k for k in all_ids if total[k] > 0}
        threshold.append([max(0, a, b) for a, b in zip(order, total)])
        print(*cell, 'order total rate ranges',
              *[(min(v), max(v)) for v in (order, total, rate)],
              'no outcome contrast',
              sum(all(y[i] == y[j] for i, j, _, _ in pairs) for y in labels))
    print('positive total', len(positive), len(positive & binding))

    def wins(q):
        result = all_ids.copy()
        counts = []
        for pairs, cutoff in zip(cells, threshold):
            v = scores(pairs, labels, q)
            ok = {k for k in all_ids if v[k] > cutoff[k]}
            counts.append(len(ok))
            result &= ok
        return result, counts

    primary, count = wins(F(1, 2))
    print('rate wins per cell', count, 'joint', len(primary), len(primary & binding))
    for cell, pairs in zip(CELLS, cells):
        for q in tests:
            # Equivalent to having a non-tied prediction and label
            # on at least one pair, regardless of cancellation elsewhere.
            active = [(i, j) for i, j, e, l in pairs if l != q*e]
            missing = sum(all(y[i] == y[j] for i, j in active) for y in labels)
            if missing:
                print('unsupported', *cell, q, missing)
    print('support scan complete')
    possible = set()
    for q in sorted(tests):
        hit, _ = wins(q)
        possible |= hit
        if hit:
            print('winning', 'point' if q in cuts else 'interval sample', q,
                  len(hit), len(hit & binding),
                  'fixed', [(i, labels[min(hit)][i]) for i in free
                            if len({labels[k][i] for k in hit}) == 1])
    print('ever', len(possible), len(possible & binding))
    for name, ids in [('rate', primary), ('ever', possible)]:
        print(name, 'forced labels',
              [(i, labels[min(ids)][i]) for i in free if len({labels[k][i] for k in ids}) == 1])


if __name__ == '__main__':
    main()
