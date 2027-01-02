"""Retain the sign of depth changes separately from the benchmark threshold."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrast
from influence import evaluate
from votes import paths, persistence, streak, panel


def transitions(path, outcome):
    """Integer lags at which the state switches between correct and wrong."""
    return [k for k in range(len(path)) if (k == 0 and path[k] != outcome)
            or (k > 0 and path[k] != path[k - 1])]


def report(rows):
    contrast.describe(rows, 'direction')
    print(evaluate(rows, 'direction', verbose=True))
    persistence(rows, 'direction')
    print('row | last continuously correct speed lag | speed errors start/end | direction errors start/end')
    for r in sorted(rows, key=lambda x: x.anchor.row):
        bad = transitions(r.speed, r.away)
        signs = transitions(r.direction, r.away)
        if bad or signs:
            print(r.anchor.row, streak(r.speed, r.away), bad, signs)


if __name__ == '__main__':
    data = Path(sys.argv[1])
    report(paths(data, panel.inventory(data))[0][0])
