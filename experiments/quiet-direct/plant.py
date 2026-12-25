"""Check the two-gap prediction against direct distances, including missed coverage."""

import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pressure import BROAD, lead, latest


def run(step, after):
    rng = np.random.default_rng(419)
    n = 100000
    water, h, z, c = [rng.uniform(a, b, n) for a, b in (*BROAD[:3], BROAD[-1])]
    depth = rng.uniform(1, water - 1, n)
    x = rng.uniform(200, 9000, n)
    off = rng.uniform(-15, 15, n)
    mask = np.hypot(off, z) <= BROAD[3]
    images = np.stack([2 * water - depth, -depth])
    shallow = np.hypot(x, h - images) / c
    deep = np.hypot(x - off, h + z - images) / c
    direct = np.hypot(x, h - depth) / c
    actual = shallow[0] - direct
    shape = (mask.sum() if after else n, 4)
    noise = rng.uniform(-0.000125, 0.000125, shape)
    observed = np.vstack([shallow, deep]).T[mask] + (noise if after else noise[mask])
    tested = errors = 0
    for row, true, arrival in zip(observed, actual[mask], direct[mask]):
        b, s, y, t = map(F, row)
        span = lead(s - b, t - y, F(125, 1000000), BROAD, step)
        if span is not None:
            tested += 1
            valid = float(span[0]) <= true <= float(span[1])
            if step == 3:
                valid &= arrival <= float(latest(b, s, t - y, F(125, 1000000), BROAD))
            errors += int(not valid)
    print(
        "step",
        step,
        "errors after mask",
        after,
        "draws",
        n,
        "out of box",
        n - mask.sum(),
        "abstentions",
        mask.sum() - tested,
        "tested",
        tested,
        "misses",
        errors,
    )
    assert errors == 0 and tested > 0


if __name__ == "__main__":
    for step in (0, 1, 2, 3):
        run(step, False)
    run(0, True)
