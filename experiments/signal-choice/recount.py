"""Independent scalar recount of the synthetic rhythm mixture comparison.

Pass a decision archive and redirect stdout to an ASCII CSV. For a comparison
of D2 with one candidate, an optional second path receives the minimum-rate
contrast and its two percentile limits in percentage points.
"""
from collections import Counter
import csv
import io
from itertools import combinations
from pathlib import Path
import sys

import numpy as np


MODES = ('solo198', 'solo200', 'solo202', 'lag4-198', 'lag4-200', 'lag4-202',
         'lag8-198', 'lag8-200', 'lag8-202', 'weak202', 'burst202', 'echo202')
HEADER = ('method,mode,family,pairs,forward,reverse,wrong,refused,abstain,'
          'issued_f,issued_r,right,span_ok,swap_f,swap_r,background,edges,'
          'miss1,miss2,miss3,miss4,miss5,lost,gained,RR,RC,RW,CR,CC,CW,'
          'WR,WC,WW,s12,s13,s14,s23,s24,s34').split(',')
CATEGORY = {'CC': 'pairs', 'CR': 'forward', 'RC': 'reverse', 'RR': 'refused'}


def relations(centers):
    gaps = [b-a for a, b in zip(centers, centers[1:])]
    return [(u > v)-(u < v) for u, v in combinations(gaps, 2)]


def classify(form, direction, labels, times, true_centers, tally):
    """Count one complete target and the controls for this direction."""
    tally['swap_'+direction] += int(labels[26+form] >= 0)
    for slot in range(5):
        tally['miss'+str(slot+1)] += int(labels[6+5*form+slot] >= 0)
    predicted = labels[2+form]
    if predicted < 0:
        tally['abstain'] += 1
        return 'R'
    tally['issued_'+direction] += 1
    centers = times[2+form].tolist()
    truth = true_centers[form].tolist()
    span_error = (centers[-1]-centers[0])-(truth[-1]-truth[0])
    tally['span_ok'] += int(abs(span_error) <= 8)
    correct = predicted == form
    for name, measured, actual in zip(HEADER[-6:], relations(centers), relations(truth)):
        if measured != actual:
            tally[name] += 1
            correct = False
    if correct:
        tally['right'] += 1
        return 'C'
    return 'W'


def recount(methods, labels, times, truth):
    n = len(truth)
    ref = methods.index('D2')
    paired = np.zeros((len(methods), n, 2*len(MODES)), dtype=np.int64)
    rows = []
    for m, method in enumerate(methods):
        for j, mode in enumerate(MODES):
            for family, name in enumerate(('W2', 'P5')):
                cell = 2*j+family
                counts = Counter()
                for b in range(n):
                    y = labels[m, b, j].tolist()
                    counts['background'] += int(y[0] >= 0)
                    counts['edges'] += int(y[1] >= 0)
                    states = ''.join(classify(2*family+k, side, y, times[m, b, j],
                                              truth[b, j], counts)
                                     for k, side in enumerate(('f', 'r')))
                    counts[states] += 1
                    counts[CATEGORY.get(states, 'wrong')] += 1
                    paired[m, b, cell] = int(states == 'CC')
                assert sum(counts[k] for k in HEADER[3:8]) == n
                assert counts['issued_f']+counts['issued_r']+counts['abstain'] == 2*n
                assert counts['pairs'] == counts['CC']
                rows.append((m, cell, (method, mode, name), counts))
    # Resolve changes only after all methods, regardless of archive order.
    result = []
    for m, cell, keys, counts in rows:
        for old, new in zip(paired[ref, :, cell], paired[m, :, cell]):
            if old > new:
                counts['lost'] += 1
            elif new > old:
                counts['gained'] += 1
        assert counts['pairs'] == sum(paired[ref, :, cell])-counts['lost']+counts['gained']
        result.append(list(keys)+[counts[k] for k in HEADER[3:]])
    return result, paired


def minimum_contrast(methods, paired):
    """Resample whole backgrounds. The worst cell may differ on every draw."""
    assert len(methods) == 2 and 'D2' in methods
    ref = methods.index('D2')
    base, candidate = paired[ref], paired[1-ref]
    n, cells = base.shape
    assert n > 0 and n % 2 == 0 and cells == 24
    observed = int(candidate.sum(0).min())-int(base.sum(0).min())
    rng = np.random.Generator(np.random.PCG64(51620311))
    totals = np.zeros((10000, 2*cells), dtype=np.int64)
    joined = np.column_stack((base, candidate))
    for parity in (0, 1):
        ids = rng.integers(0, n//2, (10000, n//2))
        block = joined[parity::2]
        for j, draw in enumerate(ids):
            totals[j] += np.bincount(draw, minlength=n//2) @ block
    values = sorted(int(row[cells:].min())-int(row[:cells].min()) for row in totals)

    def limit(per_thousand):
        left, fraction = divmod((len(values)-1)*per_thousand, 1000)
        return ((1000-fraction)*values[left]+fraction*values[left+1])/(10*n)

    return 100*observed/n, limit(25), limit(975)


def main():
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit('Supply a decision archive and optionally an interval output path')
    with np.load(sys.argv[1], allow_pickle=False) as data:
        methods = [v.decode('ascii') if isinstance(v, bytes) else str(v)
                   for v in data['methods'].tolist()]
        labels, times, truth = (data[key] for key in ('labels', 'times', 'truth'))
    assert len(set(methods)) == len(methods) and 'D2' in methods
    assert labels.shape == (len(methods), len(truth), len(MODES), 30)
    assert times.shape == labels.shape+(5,)
    assert truth.shape == (len(truth), len(MODES), 4, 5)
    assert np.isin(labels, (-2, -1, 0, 1, 2, 3)).all()
    rows, paired = recount(methods, labels, times, truth)
    if len(sys.argv) == 3:
        path = Path(sys.argv[2])
        assert path.resolve() != Path(sys.argv[1]).resolve()
        limits = minimum_contrast(methods, paired)
        path.write_bytes((' '.join(format(v, '.15g') for v in limits)+'\n').encode('ascii'))
    output = io.StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(HEADER)
    writer.writerows(rows)
    sys.stdout.buffer.write(output.getvalue().encode('ascii'))


if __name__ == '__main__':
    main()
