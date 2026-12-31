"""Descriptive checks added after viewing T-5146 shift totals."""
from pathlib import Path
import csv
import numpy as np
import independent
import shift
import shift_audit

HERE = Path(__file__).resolve().parent


def main():
    with np.load(HERE/'shift-dev.npz', allow_pickle=False) as data:
        assert str(data['versions']) == shift.versions()
        y, t, d, h, truth = (data[k] for k in ('y', 't', 'missing', 'owners', 'truth'))
    n = len(truth)
    rows = list(csv.DictReader((HERE/'shift-counts.txt').read_text(encoding='ascii').splitlines()))
    print('shift method false_f false_r label_f_on_false_f fourth_within_4')
    for j, s in enumerate(shift.SHIFTS):
        center = truth[:, 2, 0]+2304+s
        for m, (letter, floor) in enumerate(shift.REQUEST):
            z = y[m, :, j]
            issued = z[:, 19] >= 0
            f = int(issued.sum())
            r = int((z[:, 24] >= 0).sum())
            direct = z[:, 19] == 2
            near = direct & (abs(t[m, :, j, 19, 3]-center) <= 4)
            assert sum(int(row[19]) >= 0 for row in z) == f
            table = next(a for a in rows if a['method'][0] == letter and
                         int(a['shift']) == s and a['family'] == 'P5')
            assert f+r == int(table['miss4'])
            print(s, letter, f, r, int(direct.sum()), int(near.sum()))
    # Check every B fourth-slot flag in the primary displaced condition.
    # This counterfactual is only an accounting check on a frozen reader.
    key = shift.SPLITS['dev'][0]
    flagged = np.flatnonzero(d[0, :, 4, 4] == 4)
    gains = exact = 0
    for i in flagged:
        raw, ref = shift_audit.rebuild(int(i), key, 64)
        assert np.array_equal(ref, truth[i])
        x = raw[4]
        peaks = independent._peaks(x)
        alt = independent._competitors(peaks)
        owner = alt[0][2] if alt else ()
        assert tuple(sorted(int(v) for v in h[0, i, 4, 4] if v)) == owner
        for m, method in enumerate(('B', 'A')):
            label, stamps, slot, _ = independent.read(x, method, 4.25)
            assert (label, stamps, slot) == (y[m, i, 4, 4], tuple(t[m, i, 4, 4]), d[m, i, 4, 4])
        gains += int(label == 2)
        exact += int(label == 2 and stamps[3] in owner)
    print('B +64 forward flags, A forward labels there, same fourth peak assigned to competitor',
          len(flagged), gains, exact)
    # Check the displaced pulse and reported time in all forward omissions at -16.
    tally = np.zeros(3, dtype=int)
    for i in range(n):
        raw, ref = shift_audit.rebuild(i, key, -16)
        label, stamps, slot, _ = independent.read(raw[19], 'B', 4.25)
        assert (label, stamps, slot) == (y[0, i, 2, 19], tuple(t[0, i, 2, 19]), d[0, i, 2, 19])
        target = int(ref[2, 0])+2288
        tally += [label >= 0, label == 2, label == 2 and abs(stamps[3]-target) <= 4]
    print('independent forward omission tally at -16', tally.tolist())


if __name__ == '__main__':
    assert __debug__
    main()
