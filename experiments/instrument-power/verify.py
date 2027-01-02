"""Second implementation. Evaluate every individual observation, no count shortcut."""

import numpy as np
from pathlib import Path
from statistics import NormalDist


def direct(q, conditions):
    # Generate the same uniforms separately. Recompute only the alternative.
    rng = np.random.default_rng(195000 + q)
    p1, p2, margin = {
        143: (0.4, 0.6, 0.001),
        144: (0.4, 0.6, 2.5),
        145: (0.1, 0.2, 0.001),
        146: (0.25, 0.4, 0.001),
    }[q]
    u, v, t, d, s, o = [rng.random((2000, 84, 24)) for i in range(6)]
    bundle = conditions == "aids"
    clock = 14 / 101
    drop = (131 / 290) ** (1 + int(bundle))
    reject = {
        143: 0,
        144: 0,
        145: 0.21 if bundle else 0.42,
        146: 16 / 512 if bundle else 498 / 512,
    }[q]
    result = 0
    for start in range(0, 2000, 100):
        z = slice(start, start + 100)
        valid = (t[z] >= clock) & (d[z] >= drop) & (o[z] >= reject)
        swap = s[z] < (0 if bundle else 60 / 290)
        low = u[z] < p1
        high = v[z] < p2
        y = np.stack([np.where(swap, high, low), np.where(swap, low, high)], axis=-1)
        valid &= valid.sum(-1, keepdims=True) >= 4
        train = valid[:, :20]
        p = (0.5 + (y[:, :20] * train[:, :, :, None]).sum((1, 2))) / (
            1 + train.sum((1, 2))[:, None]
        )
        b = (0.5 + (y[:, :20] * train[:, :, :, None]).sum((1, 2, 3))) / (
            1 + train.sum((1, 2)) * 2
        )

        def loss(prob):
            future = y[:, 20:]
            if q in (143, 146):
                return -np.log(
                    np.where(future, prob, (1 - prob) / (3 if q == 146 else 1))
                )
            return ((future - prob) * (50 if q == 144 else 1)) ** 2

        difference = loss(b[:, None, None, None]) - loss(p[:, None, None, :])
        scored = valid[:, 20:]
        votes = (difference.mean(axis=3) * scored).sum(2) > margin * scored.sum(2)
        result += np.count_nonzero(
            (votes.sum(1) >= 42) & (scored.any(2).sum(1) >= 52) & (p[:, 0] < p[:, 1])
        )
    return result


def main():
    rows = Path(__file__).with_name("scores.txt").read_text().splitlines()
    for q in range(143, 147):
        for name in ["aid_clock", "aids"]:
            n = direct(q, name)
            r = next(s for s in rows if s.startswith(f"{name} {q} "))
            assert n == int(r.split()[8])
            # Equivalent Wilson lower-bound test by inverting the score test of p=.8.
            cleared = n / 2000 - 0.8 >= NormalDist().inv_cdf(0.975) * np.sqrt(
                0.8 * 0.2 / 2000
            )
            assert int(cleared) == int(r.split()[-1])
            print(q, name, n, "power clears", cleared)


if __name__ == "__main__":
    main()
