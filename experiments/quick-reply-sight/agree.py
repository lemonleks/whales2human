"""Do the published programs score planted seas as sight.py does? Follows plan.md, "Checks".

    python3 -IB experiments/quick-reply-sight/agree.py D

For every setting of plan.md one sea and two of its slides go through pause_phase.score
(#1447) and switch_distribution.extreme (#2649). Same seeds as sight.py, first sea of each.
"""
import math
import sys
from bisect import bisect_left
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sight  # noqa: E402  (puts experiments/ on the path)
import pause_phase as phase  # noqa: E402
import shared_pause as parent  # noqa: E402
import switch_distribution as spread  # noqa: E402

root = Path(sys.argv[1]).resolve()
sample = sight.Sample(root)
known = {t["line"]: t for t in parent.load(root)[0]}
lines = [line for run in sample.runs for line in run.lines[2:]]
one = (sample.y == 1) & sample.single
tables, worst, dates, peaks, few = 0, 0.0, 0, 0, 0

for s, (kind, delay, share, _) in enumerate(sight.settings()):
    starts, _, rng = sight.planted(sample, kind, delay, share, (sight.SEED, s, 0))
    slid = [np.concatenate([t[None], run.slide(t, 2, rng)]) for run, t in zip(sample.runs, starts)]
    now, before = sample.table(slid)
    mine = sight.gains(sample, now, before)
    for i in range(3):
        rows = [dict(known[line], p=float(now[i, j]),
                     x=known[line]["x"][:-1] + [math.log1p(before[i, j])])
                for j, line in enumerate(lines)]
        order = {t["line"]: k for k, t in enumerate(known.values())}
        rows.sort(key=lambda t: order[t["line"]])
        gains, short = phase.score(rows)
        got = {d: g for d, g in zip(sample.days, mine[i]) if not np.isnan(g)}
        if got.keys() != gains.keys() or short != int((now[i, sample.y == 1] < sight.CUT).sum()):
            raise SystemExit(f"dates or short changes differ: {kind} {delay} {share} table {i}")
        worst = max([worst, *(abs(got[d] - gains[d]) for d in got)])
        tables, dates, few = tables + 1, dates + len(got), few + (len(got) < 6)
    count = [sorted(map(float, row)) for row in now[:, one]]
    pool = sorted(x for row in count for x in row)
    largest = sight.largest(now[:, one])
    for i, row in enumerate(count):
        if abs(spread.extreme(row, pool, len(count))[0] / len(count) - largest[i]) > 1e-9:
            raise SystemExit(f"largest difference differs: {kind} {delay} {share} table {i}")
        peaks += 1
    assert all(bisect_left(row, sight.CUT) == (now[i, one] < sight.CUT).sum()
               for i, row in enumerate(count))

print(tables, "tables,", few, "of them with fewer than six scored dates,", dates, "gains by date, largest difference", "%.1e" % worst)
print(peaks, "largest differences over all cutoffs agree")
