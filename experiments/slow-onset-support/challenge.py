"""Post hoc checks specified in challenge.md after seeing the paired scores."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import RECENT, data, forecast, history, show, supported


def partition(rows):
    # Unchanged earlier-only controls (not the smaller shared reference set).
    for inside in (True, False):
        weeks = defaultdict(float)
        clipped = recent = 0
        negative = 0
        for c, where, refs, _, _ in rows:
            if (where == 'joint') != inside:
                continue
            y = c.cue[2]
            f = forecast(c.cue, refs)
            weeks[c.wk] += f-y
            negative += int(f < 0)
            clipped += max(0, f)-y
            recent += forecast(c.cue, refs, RECENT)-y
        total = sum(weeks.values())
        print('joint', inside, 'negative forecasts', negative)
        show('shortfall: original, clipped, recent', [total, clipped, recent])
        show('week deletion range', [total-max(weeks.values()), total-min(weeks.values())])

    c, _, refs, _, _ = min((r for r in rows if r[1] == 'box only'),
                           key=lambda r: (r[0].name, r[0].start, float(r[0].listener)))
    print('range example', c.name, c.start/100, c.listener, 'references', len(refs))
    print('E L', c.cue[1::-1], 'totals of earlier pairs', sorted(set(map(int, refs[:, :2].sum(1)))))


def compare(rows):
    # For this comparison, both targets again have exactly the same references.
    cells = defaultdict(lambda: defaultdict(list))
    for c, _, _, sham, common in rows:
        if len(common) and not c.mix:
            targets = (c.cue, sham)
            cell = tuple(supported(t, common) for t in targets)
            cells[cell][c.wk].append([forecast(t, common)-t[2] for t in targets])
    print('joint support at real / false, count, weeks, mean shortfalls, difference, 95% interval')
    for cell, weeks in sorted(cells.items()):
        blocks = np.array([[len(x), *np.sum(x, axis=0)] for _, x in sorted(weeks.items())])
        n, a, b = blocks.sum(0)
        m = len(weeks)
        idx = np.random.default_rng(394629).integers(m, size=(9999, m))
        size, real, false = blocks[idx].sum(1).T
        limits = np.percentile((real-false)/size, [2.5, 97.5])
        show(f'{cell} {int(n)} {m}', [a/n, b/n, (a-b)/n, *limits])


if __name__ == '__main__':
    cases = data()
    rows = []
    for year in (2022, 2024):
        history(cases[year], year, False, rows)
    partition(rows)
    compare(rows)
