"""T-5051. Optional, post hoc source audit. No selection or model fitting."""
import csv
import statistics
import sys
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from openpyxl import load_workbook
from scipy.io import loadmat, whosmat


def pinned(root, filename, digest):
    path = root/filename
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
    return path


def table(*args):
    with pinned(*args).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ipi(row, first, n):
    return [F(row[f'IPI{i}']) for i in range(first+1, first+n+1)]


def compare_ipi(a, b, c):
    # Ordinals are zero based. Compare A and B after specifying the pairing.
    for name, r, j, k, n in [('A0/B0', a, 0, 0, 1),
                              ('shifted', a, 1, 0, 15),
                              ('following', b, 0, 15, 8)]:
        d = [abs(x-y) for x, y in zip(ipi(r, j, n), ipi(c, k, n), strict=True)]
        print(name, 'n', n, 'median absolute IPI difference ms',
              f'{float(statistics.median(d)):.7f}', 'above 1 ms', sum(x > 1 for x in d))


def dialogues(root, rows):
    source = table(root, 's01.csv', '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    # Source line, S19A line, zero-based position in that original row.
    parts = [(2198, 2164, 0), (2199, 2165, 0), (2486, 2452, 0), (2487, 2452, 15)]
    deviations, sizes = [], []
    for line, parent, j in parts:
        x, y = rows[parent], source[line-2]
        assert x['REC'] == y['REC'] and x['Whale'] == y['Whale']
        sizes.append(int(y['nClicks']))
        for k in range(1, sizes[-1]):
            assert F(x[f'ICI{j+k}']) == F(y[f'ICI{k}'])
        start = F(x['TsTo'])+sum(F(x[f'ICI{i}']) for i in range(1, j+1))
        deviations.append(abs(start-F(y['TsTo'])))
    print('S01 A/B sizes', sizes[:2], sizes[2:], 'identical within-part gaps',
          sum(sizes)-len(sizes), 'maximum onset difference us', 1_000_000*max(deviations))


def source_overlap(extra, target):
    for name, digest in [
        ('codamd.csv', 'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899'),
        ('codasp.csv', '770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b'),
        ('focal-coarticulation-metadata.csv', '2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22')
    ]:
        t = table(extra, name, digest)
        cols = ['codanum'] + (['prevcodanum'] if 'prevcodanum' in t[0] else [])
        ids = {int(row[field]) for row in t for field in cols}
        print('S58B', name, len(t), 'rows', *cols, 'target keys present', len(target.keys() & ids))

    path = pinned(extra, 'Results.xlsx', 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29')
    wb = load_workbook(path, read_only=True, data_only=True)
    data = wb['allcodas'].values
    headers = next(data)
    index = headers.index('codaNUM2018')
    found = set()
    gaps = pulse = 0
    for values in data:
        key = values[index]
        if key not in target:
            continue
        assert key not in found
        found.add(key)
        x, y = target[key], dict(zip(headers, values, strict=True))
        assert all(x[k] == y[k] for k in ['Tag', 'REC'])
        n = int(x['nClicks'])
        fields = (['TsTo', 'nClicks', 'Focal', 'Whale', 'Bout'] +
                  [f'ICI{i}' for i in range(1, n)] + [f'IPI{i}' for i in range(1, n+1)])
        assert all(F(x[k]) == F(str(y[k])) for k in fields)
        gaps += n-1
        pulse += n
    wb.close()
    assert found == target.keys()
    print('S82R matched rows', len(found), 'equal ICIs', gaps, 'equal IPIs', pulse)


def sensor(root):
    for name, digest in [
        ('sw15_090aprh10.mat', '3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371'),
        ('sw15_090bprh10.mat', '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')
    ]:
        path = pinned(root, name, digest)
        fs = loadmat(path, variable_names=['fs'])['fs'].item()
        print('S06', name, 'Hz', int(fs), 'fields', *sorted(k for k, _, _ in whosmat(path)))


def main(root, extra):
    if not __debug__:
        raise RuntimeError('Assertions required')
    t = table(root, 's19a.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    rows = {i: t[i-2] for i in (2164, 2165, 2452)}
    target = {int(row['codaNUM2018']): row for row in rows.values()}
    assert len(target) == 3 and all(F(r['Focal']) == 0 for r in rows.values())
    print('S19A distinct target keys', len(target), 'all nonfocal')
    compare_ipi(*rows.values())
    dialogues(root, rows)
    source_overlap(extra, target)
    sensor(root)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
