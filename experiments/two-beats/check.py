"""Second implementation using array masks and exhaustive matching."""
from collections import Counter
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beats


def outcome(ts, t, run, origin, shift):
    if t < run[0] or t >= run[1]:
        return "outside"
    rel = ts - 1000*(t-origin)
    past = rel[(rel >= 1000*(run[0]-t)) & (rel < 0)][-6:]
    if len(past) != 6:
        return "short"
    intervals = np.diff(past)
    if any(not 300000 <= d <= 2000000 for d in intervals):
        return "irregular"
    period = median(intervals)
    if -past[-1] > period:
        return "overdue"
    deadline = past[-1] + 2.5*period
    if shift == -5000 and deadline >= 5000000:
        return "late-deadline"
    future = rel[rel >= 0]
    if len(future) < 2 or future[-1] <= deadline:
        return "follow"
    due = np.count_nonzero(future <= deadline-period) > 0
    late = np.count_nonzero(future <= deadline) < 2
    return int(due and late), int(due), int(late)


def enumerate_totals(options):
    results = {(frozenset(), 0, 0)}
    for choices in options:
        results |= {(used | {k}, y+a, z+b) for used, y, z in results
                    for k, a, b in choices if k not in used}
    n = max(len(used) for used, _, _ in results)
    pairs = sorted({(y, z) for used, y, z in results if len(used) == n})
    differences = [y-z for y, z in pairs]
    return (n, min(differences), max(differences)), pairs


def main(click_file, archive):
    audio, depths, graphs, clocks = beats.inputs(click_file, archive)
    arrays = {k: np.array(v, dtype=np.int64) for k, v in clocks.items()}
    for b, times in arrays.items():
        print("tag", b, len(times))
    for shift in beats.SHIFTS:
        for group, graph in graphs.items():
            if not graph:
                continue
            options = []
            counts = Counter()
            for (a, b, rank, j, _), candidates in graph.items():
                choices = []
                runs = audio[b][3]
                t = audio[a][2][rank-1]+shift
                zero = depths[b][2]

                def result(m):
                    start, end = runs[m-1]
                    issue = t + start-runs[j-1][0]
                    value = outcome(arrays[b], issue, (start, end), zero, shift)
                    assert value == beats.inspect(clocks[b], (start, end), zero, issue, shift)
                    return value

                if shift == 0 and b == "199a":
                    rel = arrays[b] - 1000*(t-zero)
                    print("coverage", b, j, bool(rel[0] <= 0 <= rel[-1]),
                          np.count_nonzero((rel >= 1000*(runs[j-1][0]-t)) & (rel < 0)),
                          np.count_nonzero((rel >= -15000000) & (rel < 0)),
                          bool(np.any((rel >= 0) & (rel <= 15000000))))
                case = result(j)
                counts[b, str(case) if isinstance(case, str) else "valid"] += 1
                for (tag, k), *_ in candidates:
                    control = result(k)
                    if shift == 0 and (b, j, k) in (("199c", 153, 104), ("182a", 12, 11)):
                        for m in (j, k):
                            issue = t + runs[m-1][0]-runs[j-1][0]
                            rel = arrays[b] - 1000*(issue-zero)
                            past = rel[rel < 0][-6:]
                            period = median(np.diff(past))
                            delay = (rel[rel >= 0][:2]-past[-1])/period
                            print("lateness", b, m, "%.2f %.2f" %
                                  (delay[0]-1.5, delay[1]-2.5))
                    if isinstance(case, tuple) and isinstance(control, tuple):
                        choices.append(((tag, k), case[0], control[0]))
                options.append(choices)
            bounds, pairs = enumerate_totals(options)
            edges, _ = beats.panel(audio, depths, clocks, graph, shift)
            assert bounds == beats.bounds(edges)
            print(shift, group, dict(counts), bounds, "case/control totals", pairs)


if __name__ == "__main__":
    main(*sys.argv[1:])
