"""Rebuild the eight schedules and audit the four P5 effects by integer counts."""
from itertools import accumulate
import sys

import numpy as np


def audit_counts(labels, truth):
    n = len(labels)
    key = {12: 73164201, 500: 96273141}[n]
    assert labels.shape == (n, 3, 2, 7, 30) and truth.shape == (n, 3, 8, 5)
    assert np.isin(labels, [-2, -1, 0, 1, 2, 3]).all()
    gaps = [(35, 45, 55, 65), (42, 48, 52, 58)]
    forms = [v for g in gaps for v in (g, g[::-1])]
    forms += [(a, c, b, d) for a, b, c, d in forms]
    for i in range(n):
        def stream(j):
            return np.random.Generator(np.random.PCG64([key + j, i]))

        start = min(int(stream(1).integers(620, 681)), 871 - int(stream(3).integers(62, 248)))
        shift = [0, *stream(2).integers(-16, 17, size=3).tolist(), 0]
        for d, ms in enumerate((198, 200, 202)):
            for f, pattern in enumerate(forms):
                clock = [start + round(t * ms * 2 / 25) + jitter
                         for t, jitter in zip(accumulate(pattern, initial=0), shift)]
                assert truth[i, d, f].tolist() == clock

        reduction, residual = [], []
        for j, lag in enumerate((4, 8)):
            centers = [start + 16 * (lag + t) for t in (0, 41, 93, 140, 200)]
            before = after = 0
            for f in (2, 3):
                for k in (3, 4):
                    vacancy = int(truth[i, 2, f, k])
                    chosen = min(range(5), key=lambda p: abs(centers[p] - vacancy))
                    row = labels[i, 2, j, :, 6 + 5 * f + k].tolist()
                    assert chosen == k and min(row[:2]) >= -1
                    assert [p for p, code in enumerate(row[2:]) if code != -2] == [chosen]
                    before += row[1] >= 0
                    after += row[2 + chosen] >= 0
            reduction.append(before - after)
            residual.append(after)
        yield (*reduction, reduction[0] - reduction[1], residual[0] - residual[1])


def report(counts):
    n, m = len(counts), len(counts) // 2
    rng = np.random.Generator(np.random.PCG64(47480613))
    totals = np.zeros((10000, 4), dtype=np.int64)
    for parity in (0, 1):
        draws = rng.integers(0, m, size=(10000, m))
        freq = np.stack([np.bincount(sample, minlength=m) for sample in draws])
        totals += freq @ counts[parity::2]
    totals.sort(axis=0)

    # Linear interpolation at ranks 9999/40 and 39*9999/40, zero based.
    def endpoint(p):
        k, r = divmod(9999 * p, 40)
        return ((40 - r) * totals[k] + r * totals[k + 1]) / 40

    # Four opportunities per background, scaled to percentage points.
    summed = counts.sum(axis=0)
    leave = 25 * (summed - counts) / (n - 1)
    fields = [25 * summed / n, 25 * endpoint(1) / n, 25 * endpoint(39) / n,
              leave.min(axis=0), leave.max(axis=0)]
    for name, row in zip(('R4', 'R8', 'R4-R8', 'after4-after8'), zip(*fields)):
        print(name, *(format(v, '.12f') for v in row))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run python -B near_verify.py near-test.npz with assertions enabled')
    with np.load(sys.argv[1], allow_pickle=False) as data:
        report(np.array(list(audit_counts(data['label'], data['truth'])), dtype=np.int64))
