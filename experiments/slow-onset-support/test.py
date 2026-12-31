"""Check edge cases and keep the target's own count out of its forecast."""
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score


def geometry():
    grid = list(product(range(3), repeat=2))
    tested = 0
    for size in range(1, len(grid)+1):
        for points in combinations(grid, size):
            refs = [(*p, i) for i, p in enumerate(points)]
            for p in grid:
                assert check.supported(p, refs) == score.supported(p, np.array(refs))
                tested += 1
    print(tested, 'geometry checks including points, lines and edges')


def later_counts():
    cases = score.data()
    earlier = []
    for year in (2022, 2024):
        score.history(cases[year], year, False, earlier)
    tested = 0
    for c, _, refs, sham, common in earlier:
        for t, r in ((c.cue, refs), (c.cue, common), (sham, common)):
            if not len(r):
                continue
            altered = t.copy()
            altered[2] += 140  # four bins at the count cap
            assert score.supported(t, r) == score.supported(altered, r)
            assert score.forecast(t, r) == score.forecast(altered, r)
            tested += 1
    print(tested, 'target mutations with labels, times and reference sets fixed')


if __name__ == '__main__':
    geometry()
    later_counts()
