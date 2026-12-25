"""Numerical examples for the finite-baseline delay inequality."""

import numpy as np


def needed(a, b, rho):
    ratio = np.exp(rho)
    return np.maximum(0, (np.maximum(a, b) - ratio * np.minimum(a, b)) / (1 + ratio))


def simulate():
    n = 100000
    rng = np.random.default_rng(2795)
    h = rng.uniform(50, 2000, n)
    z = rng.uniform(1, 2000, n)
    horizontal = np.exp(rng.uniform(0, np.log(10000), n))
    direction = rng.standard_normal((n, 3))
    direction /= np.linalg.norm(direction, axis=1)[:, None]
    lengths = rng.uniform(0, 10, n)
    x = np.zeros((n, 3))
    x[:, 2] = h
    y = x + lengths[:, None] * direction
    source = np.column_stack((horizontal, np.zeros(n), z))
    reflected = source * [1, 1, -1]
    delays = []
    for loc in (x, y):
        direct = loc - source
        image = loc - reflected
        r = np.linalg.norm(direct, axis=1)
        s = np.linalg.norm(image, axis=1)
        delta = 4 * loc[:, 2] * z / (s + r)
        assert abs(s - r - delta).max() <= 1e-8
        delays.append(delta)
        grad = image / s[:, None] - direct / r[:, None]
        residual = abs((grad**2).sum(1) - (4 * z * z - delta**2) / (r * s))
        assert max(residual) <= 1e-9
    a, b = delays
    bound = lengths / np.minimum(h, y[:, 2])
    ratio = abs(np.log(a / b))
    assert max(ratio - bound) <= 1e-9
    print(
        n,
        "valid. largest fraction of permitted log change",
        f"{max(ratio / bound):.6f}",
    )
    # Force an excess of 10% beyond the allowable ratio.
    alt = 1.1 * a * np.exp(bound)
    e = needed(a, alt, bound)
    assert np.all(e > 0)
    assert max(abs((alt - e) / (a + e) - np.exp(bound))) <= 1e-9
    print(
        "restored at minimum error",
        sum((alt - 0.999 * e) / (a + 0.999 * e) > np.exp(bound)),
    )


if __name__ == "__main__":
    simulate()
