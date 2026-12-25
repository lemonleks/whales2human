"""No recordings needed. Verify integer conditioning against direct small examples."""
from itertools import permutations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trend import adjacency, choices, conditional, ranks, residual, sphere, tail


def main():
    rng = np.random.default_rng(42)
    for x in ([2, 1, 4, 3], [1, 3, 2, 3, 7, 4], [3, 2, 4, 1, 5, 7, 6]):
        r = ranks(x)
        i = np.arange(len(r))
        for ends in [False, True]:
            want = [p for p in set(permutations(r)) if i @ p == i @ r
                    and (not ends or (p[0], p[-1]) == (r[0], r[-1]))]
            pool = r[next(choices(r, ends))]
            assert set(map(tuple, pool)) == set(want)
            s, e, orders = conditional(r, rng, 100, ends)
            np.testing.assert_allclose(e, adjacency(np.array(want)).mean(), atol=1e-14)
            np.testing.assert_allclose(s, adjacency(orders))
            assert np.all(orders @ i == r @ i)
        line = sphere(np.array(x), rng, 100)
        np.testing.assert_allclose(line.mean(1), np.mean(x))
        np.testing.assert_allclose(line @ i, i @ x)
        np.testing.assert_allclose(line.std(1), np.std(x))
    for r in (ranks(range(8)), ranks([1]*8)):
        assert tail(conditional(r, rng, 99)[0]) == (1, 1)
        assert residual(r) == 0
    for n in (11, 17):
        r = ranks(rng.permutation(n))
        other = ranks(rng.permutation(n))
        for q in (None, other):
            pools = list(choices(r, paired=q))
            orders = np.array([np.concatenate(v) for v in product(*pools)])
            obs, expected, _ = conditional(r, rng, 20, paired=q)
            exact = adjacency(r[orders])
            if q is not None:
                exact -= adjacency(q[orders])
            np.testing.assert_allclose(expected, exact.mean(), atol=1e-14)
            assert np.any(np.isclose(obs[0], exact))
    print("OK")


if __name__ == "__main__":
    main()
