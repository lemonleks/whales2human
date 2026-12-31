"""T-5051. Exact pointwise count on the two target domains only."""
import csv
import io
import sys
from bisect import bisect_left, bisect_right
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

R = F(50, 1_000_000)
H = F(20_000, 1500-5) + (2+R)/2  # ms at B0
PINS = {
    's19a.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    's01.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494',
    'experiments/s19a-rows/mend.py': 'ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17',
}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def versions(root):
    """Just T-4592. Reconstruct appended parent numbers from the cut list."""
    for rel, digest in PINS.items():
        if sha256((root/rel).read_bytes()).hexdigest() != digest:
            raise ValueError(rel)
    source = root/'s19a.csv'
    repair = root/'experiments/s19a-rows'
    mend = run_path(str(repair/'mend.py'))['main']
    original = read(source)
    base = list(range(2, 2+len(original)))
    late = sorted(int(row['line']) for row in read(repair/'rows.csv')
                  for _ in row['clicks'].split()[1:])
    yield 'original', original, base
    for name, s01 in [('sum', None), ('s01', root/'s01.csv')]:
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/'rows.csv'
            with redirect_stdout(io.StringIO()):
                mend(source, out, s01=s01)
            rows = read(out)
        assert len(rows) == len(base+late)
        for row, parent in zip(rows, base+late, strict=True):
            assert label(row) == label(original[parent-2])
        yield name, rows, base+late


def label(row):
    return row['Tag'], row['REC'], row['Bout']


def marks(row):
    x = 1000*F(row['TsTo'])
    yield x
    for i in range(1, int(row['nClicks'])):
        gap = F(row.get(f'ICI{i}') or '0')
        if gap <= 0:
            return
        x += 1000*gap
        yield x


def screen(rows, parents, veto):
    """Mask against the entire deployment, including the two omitted sides."""
    by_row = {k: list(marks(row)) for k, row in enumerate(rows, 2)
              if row['Tag'] in ('sw090a', 'sw090b')}
    seed = label(rows[2460-2])
    assert seed[0] == 'sw090b'
    if veto:
        for tag in ('sw090a', 'sw090b'):
            full = sorted((t, k) for k, times in by_row.items()
                          if rows[k-2]['Tag'] == tag for t in times)
            times = [t for t, k in full]
            for k in by_row:
                if rows[k-2]['Tag'] == tag:
                    by_row[k] = [t for t in by_row[k] if all(
                        owner == k for _, owner in full[
                            bisect_left(times, t-1):bisect_right(times, t+1)])]
    a = sorted(x for k, xs in by_row.items() if rows[k-2]['Tag'] == 'sw090a'
               and parents[k-2] not in (2164, 2165) for x in xs)
    b = [ys for k, ys in by_row.items()
         if label(rows[k-2]) == seed and parents[k-2] != 2452]
    return a, b


def restricted(a, b, y0, lo, hi, h=H, r=R):
    """Try the left boundary and each possible first contact. Never merge intervals."""
    probes = {lo}
    tests = []
    for row, yy in enumerate(b):
        for y in yy:
            radius = h+r*abs(y-y0)
            first = bisect_left(a, y+lo-radius)
            stop = bisect_right(a, y+hi+radius)
            for x in a[first:stop]:
                probes.add(max(lo, x-y-radius))
                tests.append((row, x-y, radius))
    assert all(lo <= u <= hi for u in probes)
    scores = {u: len({row for row, d, w in tests if abs(u-d) <= w})
              for u in probes}
    peak = max(scores.values())
    first = min(u for u in scores if scores[u] == peak)
    return peak, first, len(tests), len(probes)


def examples():
    # One start exactly at another end and on the domain edge.
    assert restricted([0], [[0], [2]], 0, -2, -1, 1, 0)[:2] == (2, -1)
    # Two contacts in a single row count once. Two separated maxima tie.
    assert restricted([0, 8], [[0, 0]], 0, -2, 10, 1, 0)[:2] == (1, -1)
    assert restricted([0], [[0]], 0, 2, 4, 1, 0)[:2] == (0, 2)
    # U(-20000)=U(20000)=1 ms, U(0)=0. Both slopes attain 50 ppm.
    a, b = [-19999, 20001], [[-20000], [20000]]
    assert restricted(a, b, 0, 0, 0, 0, R)[0] == 2
    assert restricted(a, b, 0, 0, 0, 0, 0)[0] == 0


def main(root):
    if not __debug__:
        raise RuntimeError('Assertions required')
    examples()
    versions_by_name = {k: (rows, parent) for k, rows, parent in versions(root)}
    target = versions_by_name['sum'][0]
    ax = list(marks(target[2164-2]))
    by = list(marks(target[2452-2]))
    x0, x1, y0 = ax[0], ax[1], by[0]
    h0 = H-R/2
    print('primary half-width at B0, exact ms', H)
    print('calibration veto A-marks B-rows B-marks target contacts probes peak missed first-ms')
    for name, (rows, parents) in versions_by_name.items():
        if name != 'original':
            assert list(marks(rows[2164-2])) == ax
            assert list(marks(rows[2452-2])) == by
        for veto in (False, True):
            a, b = screen(rows, parents, veto)
            for i, x in enumerate([x0, x1]):
                n, u, count, size = restricted(a, b, y0, x-y0-H, x-y0+H)
                print(name, int(veto), len(a), len(b), sum(map(len, b)),
                      f'A{i}/B0', count, size, n, len(b)-n, u)
            # Confirm a lower bound inside the alternative domain with a fixed offset.
            n, u, _, _ = restricted(a, b, y0, x1-y0-h0, x1-y0+h0, h0, 0)
            hits = sum(abs(x-y-u) <= h0 for x, y in zip(ax[1:], by, strict=True))
            print('fixed within A1/B0', name, int(veto), 'score', n, 'shifted', hits, 'ms', u)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
