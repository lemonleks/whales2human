"""Post hoc. How many marks had a candidate before any grouping or pruning?"""

import sys
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split
import windows


def matching(t, p, r):
    # Greedy earliest admissible pair maximizes cardinality on a line.
    i = j = hits = 0
    while i < len(t) and j < len(p):
        if p[j] < t[i] - r:
            j += 1
        elif t[i] < p[j] - r:
            i += 1
        else:
            i += 1
            j += 1
            hits += 1
    return hits


def main(root):
    counts = defaultdict(Counter)
    for panel, _, _, x, fs, t, g in windows.samples(root):
        if not g.max():
            continue
        _, e = split.prepare(x, fs)
        q = split.detect(e, fs)
        hits = matching(t, q, round(0.002 * fs))
        # Deliberately grant the true TOTAL number of marks. No label assignment.
        top = np.sort(q[np.argsort(-e[q], kind="stable")[: len(t)]])
        c = counts[panel]
        c.update(
            windows=1,
            marks=len(t),
            picks=len(q),
            matched=hits,
            complete=int(hits == len(t)),
            extras=len(q) - hits,
            complete_top_count=int(matching(t, top, round(0.002 * fs)) == len(t)),
        )
    for panel, c in counts.items():
        print(panel, dict(c))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
