"""Test the three frozen rules at a shift of 0.45. See transfer-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import NEW, OLD
from choice import choose, cosine, projection, restore
from common import eligible
from rms import scores
from upper import BLOCK, BLOCKS, REPEATS, losses, report


FIRST = 1708623936
SHIFT = np.array([np.sqrt(3)*.45, 0., 0.])


def block(first, size=BLOCK, batch=4096, shift=SHIFT):
    chol = projection()[2]
    screen, residual, fresh = [np.random.default_rng([seed, first, 25])
                               for seed in (5135, 5290, 5143)]
    count = 0
    parts = []
    for i in range(0, size, batch):
        d = chol @ screen.standard_normal((min(batch, size-i), 2, 3))
        # The same shift must enter both the early screen and the restored samples.
        c = cosine(d, shift)
        idx = np.flatnonzero(c < .5)
        count += len(idx)
        if not len(idx):
            continue
        x = restore(d[idx], residual.standard_normal((len(idx), 4*OLD, 3)), shift)
        gaps, recent, full = scores(x)
        g = gaps[:, 1]
        k = np.flatnonzero(eligible(g, c[idx]))
        if not len(k):
            continue
        high = choose(g[k])
        # The full history spends 30 of its 40 seconds in the older segment.
        delta = (full[k]-recent[k])/.75
        u = fresh.standard_normal((len(k), REPEATS, NEW, 3))
        loss = losses(u, x[k, -1], recent[k], delta, high)
        parts.append(np.column_stack((first+i+idx[k], g[k], c[idx[k]], loss)))
    return count, np.concatenate(parts) if parts else np.empty((0, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=Path)
    path = parser.parse_args().records
    if path and path.exists():
        parser.error("choose a new records path")
    starts = range(FIRST, FIRST+BLOCK*BLOCKS, BLOCK)
    with ProcessPoolExecutor(max_workers=4) as pool:
        angles, parts = zip(*pool.map(block, starts))
    sizes = np.array([len(part) for part in parts])
    rows = np.concatenate(parts)
    del parts
    print("candidates", BLOCK*BLOCKS, "angle", sum(angles), "eligible", len(rows))
    # Reuse the block positions of #5333 for the bootstrap only.
    report(rows, sizes, starts)
    if path:
        with path.open("x", encoding="utf-8", newline="\n") as f:
            np.savetxt(f, rows, fmt=["%d"]+["%.15f"]*5, comments="",
                       header="id gap cosine mse_C mse_F mse_U")


if __name__ == "__main__":
    main()
