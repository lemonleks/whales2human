"""Paired uncertainty and deletion checks. The group is the resampling unit. MIT."""
from dataclasses import dataclass
import numpy as np


def differences(flags):
    soft, loud = flags.astype(int).transpose(2, 0, 1)
    return (soft-loud).sum(1)


def paired(flags):
    soft, loud = flags.transpose(2, 0, 1)
    values = (soft & loud, soft & ~loud, ~soft & loud, ~soft & ~loud)
    return tuple(int(f.sum()) for f in values)


def draws(n):
    return np.random.Generator(np.random.PCG64(721999)).integers(n, size=(4000, n))


@dataclass(frozen=True)
class Estimate:
    value: float
    lower: float
    upper: float
    without_min: float
    without_max: float
    dominant: int


def estimate(flags, sample):
    n, trials, arms = flags.shape
    if n < 2 or arms != 2 or sample.shape[1] != n:
        raise ValueError("Incomplete paired sample")
    delta = differences(flags)
    point = delta.sum()/(n*trials)
    loo = (delta.sum()-delta)/((n-1)*trials)
    # First group wins ties in absolute influence, using integer arithmetic.
    influential = np.argmax(abs(n*delta - delta.sum()))
    simulated = delta[sample].sum(1)/(n*trials)
    lower, upper = np.percentile(simulated, (2.5, 97.5), method="linear")
    return Estimate(point, lower, upper, loo.min(), loo.max(), int(influential))


if __name__ == "__main__":
    example = np.array([[[1, 0], [1, 1]], [[0, 1], [1, 0]]], dtype=bool)
    got = estimate(example, np.array([[0, 0], [1, 1], [1, 0]]))
    assert paired(example) == (1, 2, 1, 0)
    assert got.value == .25 and (got.without_min, got.without_max) == (0, .5)
    assert got.dominant == 0
