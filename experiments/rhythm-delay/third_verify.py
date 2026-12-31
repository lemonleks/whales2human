"""Rebuild clocks, recount third-to-nearest transitions and audit the paired intervals."""
import csv
from itertools import accumulate, combinations
import sys

import numpy as np


MS = (198, 200, 202)
LAGS = (4, 8)


def check_clocks(truth):
    seed = {12: 68430711, 500: 82756931}[len(truth)]
    patterns = [(35, 45, 55, 65), (42, 48, 52, 58)]
    orders = [seq for gaps in patterns for seq in (gaps, gaps[::-1])]
    orders += [(a, c, b, d) for a, b, c, d in orders]
    for i, stored in enumerate(truth):
        def stream(j):
            return np.random.Generator(np.random.PCG64([seed + j, i]))

        t0 = min(int(stream(1).integers(620, 681)), 871 - int(stream(3).integers(62, 248)))
        jitter = [0, *stream(2).integers(-16, 17, 3).tolist(), 0]
        for d, ms in enumerate(MS):
            for f, gaps in enumerate(orders):
                clock = [t0 + round(x * ms * 2 / 25) + j
                         for x, j in zip(accumulate(gaps, initial=0), jitter)]
                assert clock == stored[d, f].tolist()
                for lag in LAGS:
                    centers = [t0 + 16 * (lag + x) for x in (0, 41, 93, 140, 200)]
                    for k in (3, 4):
                        assert min(range(5), key=lambda p: abs(clock[k] - centers[p])) == k


def signs(clock):
    gaps = [b - a for a, b in zip(clock, clock[1:])]
    return tuple((a > b) - (a < b) for a, b in combinations(gaps, 2))


def recount(label, time, truth):
    n = len(label)
    assert label.shape == (n, 3, 2, 5, 18) and time.shape == label.shape + (5,)
    assert truth.shape == (n, 3, 8, 5) and np.isin(label, [-2, -1, 0, 1, 2, 3]).all()
    unused = np.zeros((5, 18), dtype=bool)
    unused[3, 7:14:2] = unused[4, 6:14:2] = True
    assert ((label == -2) == unused).all()
    check_clocks(truth)
    delta = np.zeros((n, 2), dtype=np.int64)
    rows = []
    for d, ms in enumerate(MS):
        ref = [[signs(t) for t in train] for train in truth[:, d, :4].tolist()]
        for l, lag in enumerate(LAGS):
            answers = label[:, d, l].tolist()
            clocks = time[:, d, l, :, 2:6].tolist()
            for first, name in ((0, 'W2'), (2, 'P5')):
                for slot in (4, 5):
                    near = slot - 1
                    totals = [0] * 6
                    for i, (lab, ts) in enumerate(zip(answers, clocks)):
                        forms = (first, first + 1)
                        for f in forms:
                            omit = 6 + 2 * f + slot - 4
                            for offset, window in ((0, omit), (2, 14 + f)):
                                old = lab[2][window] >= 0
                                new = lab[near][window] >= 0
                                totals[offset] += old and not new
                                totals[offset + 1] += new and not old
                                if offset == 0 and ms == 202 and name == 'P5':
                                    delta[i, l] += int(old) - int(new)
                        before, after = (all(lab[a][2 + f] == f and signs(ts[a][f]) == ref[i][f]
                                             for f in forms) for a in (2, near))
                        totals[4] += before and not after
                        totals[5] += after and not before
                    rows.append((ms, lag, name, slot, *totals))
                    if ms == 202 and name == 'P5' and slot == 5:
                        assert delta[:, l].sum() == sum(r[4] - r[5] for r in rows[-2:])
    return np.column_stack((delta, delta[:, 0] - delta[:, 1])), rows


def intervals(counts):
    n = len(counts)
    m = n // 2
    rng = np.random.Generator(np.random.PCG64(60524813))
    totals = np.zeros((10000, 3), dtype=np.int64)
    for stratum in (0, 1):
        draws = rng.integers(0, m, size=(10000, m))
        freq = np.stack([np.bincount(row, minlength=m) for row in draws])
        totals += freq @ counts[stratum::2]
    totals.sort(axis=0)

    def percentile(p):
        k, rem = divmod(9999 * p, 40)
        return ((40 - rem) * totals[k] + rem * totals[k + 1]) / 40

    # Four deletion windows per background, expressed in percentage points.
    summed = counts.sum(axis=0)
    omit = 25 * (summed - counts) / (n - 1)
    values = (25 * summed / n, 25 * percentile(1) / n, 25 * percentile(39) / n,
              omit.min(axis=0), omit.max(axis=0))
    for name, row in zip(('D4', 'D8', 'primary'), zip(*values)):
        print(name, *(format(v, '.12f') for v in row))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run python -B third_verify.py third-test.npz with assertions enabled')
    with np.load(sys.argv[1], allow_pickle=False) as data:
        counts, rows = recount(data['label'], data['time'], data['truth'])
    intervals(counts)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('ms lag family drop omit_clear omit_add swap_clear swap_add pair_lost pair_gain'.split())
    out.writerows(rows)
