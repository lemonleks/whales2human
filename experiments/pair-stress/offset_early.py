"""T-5051. Post hoc comparison with the earlier groups from T-3278 / #4365."""
from bisect import bisect_left, bisect_right
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from statistics import median
import sys

HELPER = '85e276fbb01896a0378d6d88a3c1bbbb7ebe3f704acf645d4c1a11c84ecf01b6'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def ticks(row):
    t = F(row['TsTo'])
    yield t
    for k in range(1, int(row['nClicks'])):
        gap = F(row.get(f'ICI{k}') or '0')
        if gap <= 0:
            return
        t += gap
        yield t


def compare(label, pairs, model, a, b, pool):
    intercept, slope = model
    prediction = [y+intercept+slope*y for y in b]
    errors = [abs(x-t)*1000 for x, t in zip(a[1:], prediction, strict=True)]
    rivals = []
    times = [x for x, k, i in pool]
    for j, t in enumerate(prediction):
        lo = bisect_left(times, t-F(1, 10))
        hi = bisect_right(times, t+F(1, 10))
        for x, k, i in pool[lo:hi]:
            if (k, i) != (2164, j+1):
                rivals.append((j, 1000*abs(x-t)))
    old = abs(a[0]-prediction[0])*1000
    cols = []
    for limit in (5, 100):
        alternate = [j for j, err in rivals if err <= limit]
        cols.extend([sum(e <= limit for e in errors), len(alternate),
                     len(set(alternate)), alternate.count(0)])
    print(label, len(pairs), *(f'{float(e):.6f}' for e in (old, errors[0], max(errors))), *cols)


def main(root, helper):
    if not __debug__:
        raise RuntimeError('Assertions required')
    path = root/'s19a.csv'
    if sha256(path.read_bytes()).hexdigest() != S19A or sha256(helper.read_bytes()).hexdigest() != HELPER:
        raise ValueError('S19A or #4365 helper differs')
    parent = run_path(str(helper))
    groups = parent['read'](path)
    pairs = {i: parent['links'](groups[i, 'sw090a'], groups[i, 'sw090b'])[0]
             for i in range(1, 6)}
    early = pairs[1]+pairs[2]
    assert [len(pairs[i]) for i in pairs] == [35, 48, 12, 49, 31]
    assert all(a.line not in (2164, 2165) and b.line != 2452
               for group in pairs.values() for a, b in group)
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = dict(enumerate(DictReader(f), 2))
    assert all(rows[k]['REC'][6:9] == '004' for k in (2164, 2165, 2452))
    a = list(ticks(rows[2164]))
    b = list(ticks(rows[2452]))[:15]
    assert len(a) == 16 and len(b) == 15
    pool = sorted((x, k, i) for k, row in rows.items() if row['Tag'] == 'sw090a'
                  for i, x in enumerate(ticks(row)))
    print('retained row pairs by group', *(len(pairs[i]) for i in pairs))
    print('raw A marks', len(pool), 'B marks tested', len(b))
    for tag, target in [('sw090a', a), ('sw090b', b)]:
        last = max(row.time+sum(row.gaps) for i in (1, 2) for row in groups[i, tag])
        print(tag, 'seconds past last eligible early mark', f'{float(target[0]-last):.7f}')
    print('absolute errors ms, then four counts at 5 ms and 100 ms')
    print('model links A0/B0 A1/B0 max15 | shifted rival-edges rival-B rivals-B0 | same')
    compare('line', early, parent['fit'](early), a, b, pool)
    for name, linked in [('hold002', pairs[2]), ('holdboth', early)]:
        constant = median(u.time-v.time for u, v in linked)
        compare(name, linked, (constant, 0), a, b, pool)
    excerpts = sorted({c.rec for i in (1, 2) for c in groups[i, 'sw090b']})
    assert len(excerpts) == 10
    for i, excerpt in enumerate(excerpts, 1):
        reduced = [(u, v) for u, v in early if v.rec != excerpt]
        compare(f'drop{i:02}', reduced, parent['fit'](reduced), a, b, pool)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
