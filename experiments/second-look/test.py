"""Boundary checks for the guarded detector and paired edits."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from center import Picks, supported, detect, separated, FS
from run import edit, outcome, select, taper, check


def picks(times):
    rows = np.zeros((len(times), 10), "f4")
    rows[:, 1] = 18
    rows[:, 7] = .75
    return Picks(np.array(times, int), np.tile([1., 0., 0.], (len(times), 1)), rows)


def main():
    check()
    v = np.array([1., 0., 0.])
    assert supported(38400, v, picks([0, 19200]))
    assert supported(11200, v, picks([0, 5600]))
    assert supported(17600, v, picks([0, 8000]))
    assert not supported(17601, v, picks([0, 8000]))
    assert not supported(17600, v, picks([0, 8000, 12000]))
    assert not supported(17600, -v, picks([0, 8000]))
    assert not supported(17600, v, picks([8000]))
    assert outcome(64, v, picks([128]), picks([0]), [True]) == "11"
    assert outcome(64, v, picks([]), picks([0, 128]), [False, True]) == "33"
    assert outcome(64, -v, picks([]), picks([0]), [False]) == "20"
    assert outcome(65, v, picks([]), picks([0]), [True]) == "00"
    guarded = picks([320, 321, 2400, 2401, 5000, 7400, 9801])
    assert separated(picks([0]), guarded).tolist() == [False]*6+[True]
    guarded = picks([320, 641])
    guarded.u[0] *= -1
    assert separated(picks([0]), guarded).tolist() == [False, False]
    assert separated(picks([]), guarded).tolist() == [True, True]
    assert separated(picks([0]), picks([2401])).tolist() == [True]
    p = 8*FS
    assert list(select(picks([p, p+320, p+1000, p+48000, p+49000]))) == [2, 4]
    x = np.zeros((4, 16*FS), "f4")
    x[:, p] = 1
    x[:, p+7*FS] = .25
    a = picks([p])
    power, noise = np.full(x.shape[1], 10**1.6), np.ones(16)
    for arm in ("sham", "pulse", "split", "stagger"):
        y = edit(x, a, power, noise, arm)
        assert np.array_equal(y[:, :p-640], x[:, :p-640])
        assert np.array_equal(y[:, p+640:], x[:, p+640:])
        target = np.zeros((4, 129))
        target[0 if arm in ("pulse", "sham") else 3:, 64] = .25
        if arm in ("pulse", "stagger"):
            for i in range(4):
                target[i, 64+(16*i if arm == "stagger" else 0)] += 1
        assert np.array_equal(y[:, p-64:p+65], target)
    x[:, p] = np.arange(1, 5)
    assert np.array_equal(edit(x, a, power, noise, "common")[:, p], [1., 1., 1., 1.25])
    assert np.array_equal(taper(4, 2)[:5], [0., .5, 1., 1., 1.])
    assert not any(len(m.t) for m in detect(np.zeros_like(x), {"T": np.eye(3)}))
    print("History, boundary, collision, edit, empty signal and input checks passed")


if __name__ == "__main__":
    assert __debug__
    main()
