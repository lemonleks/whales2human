"""Post-score control. Never wrap a label from the end to the start."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def compare(cases):
    e = score.evaluate(cases)[0]
    previous = {}
    by_day = defaultdict(list)
    for c, row in zip(cases, e):
        if c.tag in previous:
            old = previous[c.tag]
            # Only disagreements contribute to the previous minus current loss.
            base, cue, _, always, prior = row.T
            diff = (int(c.slow)-int(old))*(base-always)
            np.testing.assert_allclose(prior-cue, diff, rtol=0, atol=1e-12)
            by_day[c.tag[:3]].append((c.slow != old, np.stack([base, cue, prior])))
        else:
            print('first, previous minus cue', c.tag, *c.lines, round(float((row[:, 4]-row[:, 1]).mean()), 8))
        previous[c.tag] = c.slow
    print('first omitted', *sorted(previous))
    print('day N switches history cue previous')
    means = {}
    for day, rows in by_day.items():
        switches, values = zip(*rows)
        means[day] = np.mean(values, axis=0)
        print(day, len(rows), sum(switches), *means[day].mean(1).round(8))
    avg = np.mean(list(means.values()), axis=0)
    print('phase history cue previous')
    for p, values in enumerate(avg.T):
        print(p, *values.round(8))
    print('mean', *avg.mean(1).round(8))
    for omit in means:
        other = [v for k, v in means.items() if k != omit]
        print('omit', omit, *np.mean(other, axis=(0, 2)).round(8))


if __name__ == '__main__':
    full = score.roster(Path(sys.argv[1]))
    print('full')
    compare(full)
    print('screened')
    compare([c for c in full if not c.flags])
