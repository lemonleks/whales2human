"""Rejoin starting at each track and recompute percentile endpoints via integer sums."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import calendar
from collections import Counter
import csv
from fractions import Fraction
import time
import numpy as np

HERE = Path(__file__).resolve().parent.parent


def read(name):
    with (HERE / name).open() as f:
        parser = csv.reader(f)
        next(parser)
        yield from parser


def independent(interior):
    if interior:
        for unit, name, seconds, t, _, _, role, bearing, _, digits in read('slow-listeners-gulf/cases.csv'):
            centisec = int(Fraction(t) * 100)
            if role == 'listener' and 6000 <= centisec <= int(seconds)*100 - 6000:
                yield name, centisec, bearing, digits
        return
    for season in [2024, 2022]:
        stem = f'slow-listeners/{season}-'
        limit = {f: int(sec)*100 for f, sec, *_ in read(stem + 'recordings.csv')}
        onsets = {}
        for f, t, *_ in read(stem + 'bouts.csv'):
            onsets.setdefault(f, []).append(int(Fraction(t)*100))
        for f, role, angle, digits, _ in read(stem + 'listeners.csv'):
            if role != 'listener':
                continue
            for t in onsets.get(f, []):
                if min(t, limit[f] - t) < 6000:
                    continue
                if any(0 < t - earlier <= 9000 for earlier in onsets[f]):
                    continue
                yield f, t, angle, digits


def scan(record):
    name, t, angle, digits = record
    block = calendar.timegm(time.strptime(name[-16:], '%Y%m%dT%H%M%SZ')) // 604800
    # Round centiseconds to even in integer arithmetic.
    i, rem = divmod(t, 500)
    i += (rem > 250 or (rem == 250 and i % 2 == 1))
    seq = [int(x not in '01') for x in digits]
    assert i >= 12 and len(seq) >= i+12
    a = tuple(sum(seq[i-k:i]) for k in range(1,13))
    b = tuple(sum(seq[i:i+k]) for k in range(1,13))
    return (block, name, t, angle, a, b)


def ranks(x):
    # With 4000 draws, positions are 99.975 and 3899.025 (zero based).
    y = sorted(x)
    return [(y[99] + 39*y[100])/40, (39*y[3899] + y[3900])/40]


def verify(panels):
    from windows import profile
    from weeks import resample
    for label, cases in panels.items():
        rows = [scan(x) for x in independent(label == 'interior')]
        a, b, delta = profile(cases)
        expected = Counter((c.block, c.file, round(c.start*100), c.direction, tuple(x), tuple(y))
                           for c, x, y in zip(cases, a, b))
        assert Counter(rows) == expected
        ids = [row[0] for row in rows]
        blocks = sorted(set(ids))
        raw = np.array([[1] + [post - pre for pre, post in zip(row[-2], row[-1])]
                        for row in rows])
        sums = np.array([raw[np.array(ids) == g].sum(0) for g in blocks])
        ix = np.random.default_rng(0).choice(len(blocks), size=(4000, len(blocks)))
        replicas = sums[ix].sum(axis=1)
        ci, _ = resample([c.block for c in cases], delta)
        for k in range(1, 13):
            ratios = [Fraction(int(r[k]) * 100, int(r[0])*k) for r in replicas]
            pair = np.array([float(v) for v in ranks(ratios)])
            np.testing.assert_allclose(ci[k-1], pair, atol=1e-12, rtol=0)
        print(label, len(rows), 'rows checked,', len(rows)*24,
              'window counts, 24 interval endpoints agree')


if __name__ == '__main__':
    from archive import check
    from panels import load
    check()
    verify(load()[0])
