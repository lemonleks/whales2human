"""Post hoc check of the borderline primary result. No new observations."""

from contextlib import redirect_stdout
from io import StringIO
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def main(table, links):
    with redirect_stdout(StringIO()):
        obs, days, targets, pools, chunks = run.prepare(table, links)
        truth, edits = run.simulate(obs, days, targets, pools, chunks)
    date_ids = [np.nonzero(days == i)[0] for i in range(len(run.DAYS))]
    cut = np.mean(list(run.direct(obs[:, 0], days, targets)))
    n = len(pools)
    sizes = np.array([len(p) for p in pools])
    drawn = np.array([np.pad(p, (0, max(sizes) - len(p))) for p in pools])
    delta = obs[:, 0] - obs[:, 1]
    # Generate only the independent truth and zero-shared scenario.
    # Consume the planned copy uniforms so permutation states stay aligned.
    scores = []
    for base in range(189000, 210000, 1000):
        batch = np.empty((1000, 3, n), int)
        for k in range(1000):
            rng = np.random.Generator(np.random.PCG64(base + k))
            x = drawn[np.arange(n), rng.integers(sizes)]
            rng.random(len(targets))
            moved = np.zeros(n, int)
            for ii in date_ids:
                moved[ii] = delta[rng.permutation(ii)]
            batch[k] = [x, x + delta, x + moved]
            assert batch[k].min() > 0
            if base == 189000:
                assert np.array_equal(x, truth[0, k]) and np.array_equal(
                    moved, edits[0, 1, k]
                )
        v = run.scores(batch.reshape(-1, n), days, targets).mean(1).reshape(1000, 3)
        if base == 189000:
            slow = np.array(
                [
                    [np.mean(list(run.direct(z, days, targets))) for z in a]
                    for a in batch
                ]
            )
            np.testing.assert_allclose(slow, v, atol=1e-12, rtol=0)
            print("direct recount of 3000 primary series passed")
        scores.append(v)
    for name, y in [("planned", scores[0]), ("extra", np.vstack(scores[1:]))]:
        rates = (y >= cut).mean(0)
        diff = y[:, 1] - y[:, 2]
        print(
            name,
            len(y),
            "clean/placed/relocated >= observed",
            (y >= cut).sum(0).tolist(),
        )
        print(
            "fractions",
            rates.round(7).tolist(),
            "binomial MC SE",
            np.sqrt(rates * (1 - rates) / len(y)).round(7).tolist(),
        )
        print(
            "paired delta p05/p50/p95",
            np.percentile(diff, [5, 50, 95]).round(7).tolist(),
        )
        print(
            "placement-minus-clean median",
            round(float(np.median(y[:, 1] - y[:, 0])), 7),
        )
        print(
            "of",
            len(y) // 1000,
            "consecutive 1000-trial batches, rate >= .05 and median delta > 0",
            sum(
                bool(
                    (v[:, 1] >= cut).mean() >= 0.05 and np.median(v[:, 1] - v[:, 2]) > 0
                )
                for v in np.split(y, len(y) // 1000)
            ),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
