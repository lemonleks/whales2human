"""Cross #5242's training and target screens on #5159 summaries."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple


class Case(NamedTuple):
    day: str
    tag: str
    line: int
    role: int
    screened: bool
    residual: float


def checked(path, digest):
    data = (Path(__file__).resolve().parents[1] / path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Input changed: {path}')
    return data.decode().splitlines()


def inputs():
    table = checked('still-bouts/result.txt',
                    'ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa')
    manifest = checked('still-bouts/verify.txt',
                       'f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32')
    faults = checked('s19a-rows/rows.csv',
                     'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494')
    dates = {tag: day for day, tag, *_ in (s.split()[1:] for s in table if s.startswith('tag '))}
    rows = []
    for s in table:
        if s.startswith('case ') and not s.startswith('case tag '):
            _, tag, line, role, clear, still, before, after, *_ = s.split()
            rows.append(Case(dates[tag], tag, int(line), int(role), clear == still == '1',
                             float(after) - float(before)))
    return rows, manifest, {int(r['line']) for r in csv.DictReader(faults)}


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def losses(residual, pooled, label):
    return abs(residual - pooled), abs(residual - label)


def average(pairs):
    return tuple(map(fmean, zip(*pairs)))


def score(rows, cell, *, skip=(), swap=(), target_days=None, detail=False):
    training = [r for r in rows if r.day not in skip and (cell[0] == 'A' or r.screened)]
    targets = defaultdict(list)
    for r in rows:
        if r.role == 0 and r.day not in skip and (cell[1] == 'A' or r.screened):
            if target_days is None or r.day in target_days:
                targets[r.day].append(r)
    if not targets:
        return None
    daily = []
    for day, test in sorted(targets.items()):
        train = [r for r in training if r.day != day]
        label = [r.residual for r in train if r.role == (r.day in swap)]
        if not label:
            return None
        offsets = median(r.residual for r in train), median(label)
        tags = defaultdict(list)
        for r in test:
            errors = losses(r.residual, *offsets)
            tags[r.tag].append(errors)
            if detail:
                print('case', cell, day, r.tag, r.line, fmt(errors))
        p, l = average(average(values) for values in tags.values())
        daily.append((p, l))
        if detail:
            print('date', cell, day, len(train), len(label), len(test), fmt((*offsets, p, l, p-l)))
    p, l = average(daily)
    return sum(map(len, targets.values())), len(daily), p, l, p-l


CELLS = ('AA', 'SA', 'AS', 'SS')


def independent(rows, manifest):
    # Separate grouping from the second manifest, direct weights, order statistics.
    index = {r.line: r for r in rows}
    cases = {}
    for s in manifest:
        fields = s.split()
        if len(fields) >= 2 and fields[0].startswith('sw') and fields[1] in ('0', '1'):
            tag, role, *ids = fields
            for key in map(int, ids):
                r = index[key]
                assert key not in cases and (tag, role) == ('sw' + r.day[2:4] + '_' + r.tag[2:], str(r.role))
                cases[key] = (tag[:-1], tag, role, r.screened, r.residual)
    assert len(cases) == len(rows) == 62
    for fit, test in CELLS:
        targets = [(d, t, y) for d, t, role, ok, y in cases.values() if role == '0' and (ok or test == 'A')]
        total = 0.0
        for day, tag, y in targets:
            weight = 1 / len({d for d, _, _ in targets})
            weight /= len({t for d, t, _ in targets if d == day})
            weight /= sum(t == tag for _, t, _ in targets)
            for sign, roles in [(1, '01'), (-1, '0')]:
                z = sorted(v for d, _, role, ok, v in cases.values()
                           if d != day and role in roles and (ok or fit == 'A'))
                i = len(z) // 2
                total += sign * weight * abs(y - (z[i] + z[~i]) / 2)
        yield total


def main():
    training = [Case('train', 'a', i, i // 2, True, 2 * (i // 2)) for i in range(4)]
    for y, gain in [(0, 1), (0.5, 0), (1, -1)]:
        fixture = training + [Case('test', 'b', 4, 0, True, y)]
        assert score(fixture, 'SS', target_days={'test'})[-1] == gain

    rows, manifest, faults = inputs()
    days = sorted({r.day for r in rows})
    assert len(days) == 6
    print('case cell date tag line pooled_loss label_loss')
    print('date cell date n_train n_train_label n_test pooled_shift label_shift pooled_loss label_loss gain')
    results = [score(rows, cell, detail=True) for cell in CELLS]
    for i, expected in [(0, (2.286681, 2.320551)), (3, (2.081999, 1.911665))]:
        assert all(abs(a-b) <= 1e-6 for a, b in zip(results[i][2:4], expected))
    print('cell n dates pooled_loss label_loss gain')
    for cell, (n, k, *values) in zip(CELLS, results):
        print(cell, n, k, fmt(values))
    aa, sa, at, ss = (r[-1] for r in results)
    check = list(independent(rows, manifest))
    assert all(abs(a-b) < 1e-10 for a, b in zip(check, (aa, sa, at, ss)))
    print('independent AA SA AS SS', fmt(check))
    print('interaction', fmt([ss-sa-at+aa]))
    print('gains AA SA AS SS')
    clean = [r for r in rows if r.line not in faults]
    print('suspect lines', sorted(r.line for r in rows if r.line in faults))
    for day in days + ['suspects']:
        subset, skip = (clean, ()) if day == 'suspects' else (rows, (day,))
        panel = [score(subset, cell, skip=skip) for cell in CELLS]
        print('omit', day, fmt(r[-1] for r in panel) if all(panel) else 'unsupported')
    kept = {r.day for r in rows if r.screened and r.role == 0}
    n, k, *values = score(rows, 'AA', target_days=kept)
    print('AA on SS test dates only', n, k, fmt(values))
    gains = []
    for mask in range(1 << len(days)):
        swap = {day for i, day in enumerate(days) if mask & (1 << i)}
        result = score(rows, 'SS', swap=swap)
        if result:
            gains.append(result[-1])
    print('SS swaps >= observed', sum(g >= ss-1e-10 for g in gains), 'of', len(gains),
          'supported; unsupported', 64-len(gains), 'median', fmt([median(gains)]))


if __name__ == '__main__':
    main()
