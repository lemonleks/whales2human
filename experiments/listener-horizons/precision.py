"""Post hoc numerical diagnostic. Do not replace the first 4,000 draws."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from archive import check
from panels import load
from weeks import STEPS, totals, frontier
from windows import profile


def refine(cases):
    _, net, n = totals([c.block for c in cases], profile(cases)[2])
    rng = np.random.default_rng(5591)
    batches = []
    for _ in range(100):
        index = rng.integers(len(n), size=(4000, len(n)))
        weights = np.zeros_like(index)
        np.add.at(weights, (np.arange(4000)[:, None], index), 1)
        batches.append(((weights @ net) * 100) / ((weights @ n)[:, None] * STEPS))
    all_draws = np.concatenate(batches, axis=0)
    lower, upper = np.percentile(all_draws, [2.5, 97.5], axis=0)
    a, b = np.percentile(batches, [2.5, 97.5], axis=1)
    passed = ((a > -4) & (b < 4)).sum(axis=0)
    print('seconds / pooled interval pp / batches inside of 100 / fraction <= -4')
    for j in range(11, -1, -1):
        p = np.mean(all_draws[:, j] <= -4)
        print(5*(j+1), f'{lower[j]:+.4f} {upper[j]:+.4f}', passed[j], f'{p:.6f}')
    return (lower > -4) & (upper < 4)


if __name__ == '__main__':
    check()
    ok = np.ones(12, dtype=bool)
    for name, cases in load()[0].items():
        print(name)
        ok &= refine(cases)
    print('pooled numerical check, both through', frontier(ok))
