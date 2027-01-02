"""Use nested symmetric windows on one common collection of series."""
from math import ceil, floor
import numpy as np


def full(case):
    return floor(case.start / 5) >= 12 and 5 * (ceil(case.start / 5) + 12) <= case.seconds


def trace(case, align=round, erase=False):
    pos = align(case.start / 5)
    if pos < 12 or pos + 12 > len(case.counts):
        raise ValueError(f'incomplete window in {case.file}')
    before = [int(x, 36) >= 2 for x in case.counts[pos - 12:pos]][::-1]
    after = [int(x, 36) >= 2 for x in case.counts[pos:pos + 12]]
    if erase:
        after[:3] = [False] * 3
    return before, after


def profile(cases, align=round, erase=False):
    values = np.asarray([trace(c, align, erase) for c in cases], dtype=int)
    pre, post = np.cumsum(values, axis=2).transpose(1, 0, 2)
    return pre, post, post - pre
