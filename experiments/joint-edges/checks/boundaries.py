"""Exact boundary checks on constructed arrays. No panel access or fitting."""
from run import best_two, options, decide, LENGTH
from score import assess
import numpy as np
import reader_check
import recount


def main():
    # The fourth strongest left candidate must remain available.
    peak = np.zeros((1, LENGTH))
    stamps = [650, 1210, 1930, 2810, 3850]
    peak[0, stamps] = 6.
    peak[0, [600, 625, 725]] = 7.
    times, raw, valid, _ = options(peak)
    assert set(times[0, :, 0, 0]) == {0, 600, 625, 650, 725}
    assert ((times[0, :, 0] == stamps).all(-1) & valid[0, :, 0]).any()
    peak[0, [600, 625, 725]] = 0.
    y, t, _, _ = next(decide(peak, [4.]))
    assert y[0] == 0 and list(t[0]) == stamps

    # Equal maxima on opposite sides of an interior click invalidate order 0.
    peak[0, 1210] = 0.
    peak[0, [1199, 1221]] = 6.
    times, raw, valid, _ = options(peak)
    assert not valid[0, :, 0].any()
    peak[0, 1221] = 5.
    peak[0, 650] = 3.5
    bank = options(peak)
    relative = np.sort(bank[1], axis=-1)[..., 2]*.4
    _, _, form, t, _ = best_two(bank, bank[1], 3.5, relative)
    assert form[0] == 0 and t[0, 0] == 650 and t[0, 1] == 1199
    _, _, form, t, _ = best_two(bank, bank[1], 3.50000001, relative)
    assert form[0] == 0 and t[0, 0] == -1
    peak[0, 650] = 0.
    y, t, slot, _ = next(decide(peak, [4.]))
    assert y[0] == -2 and slot[0] == 1 and t[0, 0] == -1

    for gap, label in ((0., -1), (.74999999, -1), (.75, 0)):
        scores = {(0, tuple(stamps)): (30., 6.), (1, tuple(stamps)): (30.-gap, 6.)}
        assert reader_check._winner(scores)[0] == label

    # Both directions complete. Deletion 1 exactly on the 2% boundary.
    y = np.full((400, 30), -1, dtype=int)
    t = np.zeros((400, 30, 5), dtype=int)
    truth = np.broadcast_to(stamps, (400, 4, 5))
    y[:360, 2:4] = [0, 1]
    t[:360, 2:4] = stamps
    y[:16, 6] = 0
    q = (y >= 0).astype(float)*4
    for extra in (0, 1):
        if extra:
            y[16, 6] = 0
        counts, pairs, failures = recount.audit(y, t, truth, 0)
        assert pairs.sum() == 360 and failures == (['miss1'] if extra else [])
        assert sorted(assess(counts, 400)[1]) == failures
        if not extra:
            assert recount.match(y, t, q, truth, 0, 15)[1] == 0
            assert recount.match(y, t, q, truth, 0, 16)[1] == 16
    print('Boundary assertions passed')


if __name__ == '__main__':
    main()
