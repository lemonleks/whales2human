"""Rebuild windows and solve centered ridge equations by Cholesky."""
from collections import Counter, defaultdict
from decimal import Decimal as D
import itertools
import math
from pathlib import Path
import runpy
import statistics
import sys

primary = runpy.run_path(str(Path(__file__).with_name("score.py")))


def independently_select(records, retagged, span, no_other):
    for rec, rows in records.items():
        rows = sorted(rows, key=lambda row: (row.start, row.row))

        def bout_for(row):
            if rec not in primary["MIXED"]:
                return 0
            candidates = [(abs(row.start - t), b, suspect)
                          for t, b, suspect in retagged[rec[:6]]]
            close = [item for item in candidates if item[0] <= D(".002")]
            if not close or any(suspect for _, _, suspect in close):
                return None
            nearest = min(item[0] for item in close)
            labels = {b for gap, b, _ in close if gap == nearest}
            return labels.pop() if len(labels) == 1 else None

        for label, same_bout in itertools.groupby(rows, key=bout_for):
            if label is None:
                continue
            sequence = tuple(same_bout)
            for j, anchor in enumerate(sequence):
                if anchor.role != 1:
                    continue
                origin, cutoff = anchor.start, anchor.start + 2
                early = [row for row in sequence[:j] if row.start >= origin - 16]
                last_wearer = next((row for row in reversed(early) if row.role == 1), None)
                if last_wearer is None or any(row.end > origin for row in sequence[:j]):
                    continue
                if last_wearer.end >= origin:
                    continue
                cue_candidates = [row for row in sequence[j+1:] if row.start <= cutoff]
                if len(cue_candidates) != 1:
                    continue
                cue, = cue_candidates
                if (cue.role == 1 or cue.opening is None or cue.start <= anchor.end + span
                        or cue.end >= cutoff - span):
                    continue
                later = [row for row in sequence if cutoff < row.start <= cutoff + 16 and row.role == 1]
                if len(later) < 2:
                    continue
                first, second = later[:2]
                if first.start > cutoff + 8 or first.start <= cutoff + span or first.end >= second.start:
                    continue
                block = [row for row in sequence if origin - 16 <= row.start <= second.start]
                if any(row.blocked for row in block) or len({row.start for row in block}) < len(block):
                    continue
                if no_other and any(first.start < row.start < second.start for row in sequence):
                    continue
                other = [row for row in early if row.role != 1]
                past_openings = [row.opening for row in other if row.end <= origin and row.opening is not None]
                median = math.log(.5 / float(statistics.median(past_openings))) if past_openings else 0
                yield primary["Case"](
                    primary["DAYS"][rec[:6]],
                    (last_wearer.row, anchor.row, cue.row, first.row, second.row),
                    (float(origin-last_wearer.start), float(anchor.end-origin),
                     float(cue.start-origin), len(other), median, not past_openings),
                    math.log(.5/float(cue.opening)),
                    tuple(float(row.start-cutoff) for row in (first, second)),
                )


def cholesky(matrix, rhs):
    size = len(rhs)
    low = [[0.] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            value = matrix[i][j] - math.fsum(low[i][k] * low[j][k] for k in range(j))
            low[i][j] = math.sqrt(value) if i == j else value / low[j][j]
    forward = []
    for i, y in enumerate(rhs):
        forward.append((y - math.fsum(a*b for a, b in zip(low[i], forward))) / low[i][i])
    result = [0.] * size
    for i in reversed(range(size)):
        result[i] = (forward[i] - math.fsum(low[j][i]*result[j] for j in range(i+1, size))) / low[i][i]
    return result


def independent_fit(cases):
    dates = Counter(case.day for case in cases)
    prediction = {}
    for left_out in sorted(dates):
        train = [case for case in cases if case.day != left_out]
        test = [case for case in cases if case.day == left_out]
        weights = [1 / (len(dates) - 1) / dates[case.day] for case in train]

        def mean(values):
            return math.fsum(w*x for w, x in zip(weights, values))

        def transform(values):
            average = mean(values)
            sd = math.sqrt(mean((x-average)**2 for x in values)) if min(values) != max(values) else 0
            return lambda x: (x-average)/sd if sd else 0

        dimensions = [transform(col) for col in zip(*(case.features for case in train))]
        transform_cue = transform([case.cue for case in train])

        def feature(case):
            return [f(x) for f, x in zip(dimensions, case.features)]

        design = list(zip(*(feature(case) for case in train)))
        cov = [[mean(a*b for a, b in zip(left, right)) + (.01 if i == j else 0)
                for j, right in enumerate(design)] for i, left in enumerate(design)]
        offset = [mean(case.result[h] for case in train) for h in range(2)]
        step = [
            cholesky(cov, [mean(x * (case.result[h]-offset[h]) for x, case in zip(col, train))
                           for col in design]) for h in range(2)
        ]

        def remaining(case):
            vector = feature(case)
            return [case.result[h] - offset[h] - math.fsum(a*b for a, b in zip(vector, step[h]))
                    for h in range(2)]

        z = [transform_cue(case.cue) for case in train]
        variance = mean(v*v for v in z)
        cross = [mean(x * y for x, y in zip(z, col)) for col in zip(*(remaining(case) for case in train))]
        profiles = (0, 1, 2)
        slopes = [min(0, (cross[0]+k*cross[1])/(variance*(1+k*k))) if variance else 0
                  for k in profiles]
        by_model = defaultdict(list)
        for case in test:
            first, second = remaining(case)
            by_model[0].append((first**2 + second**2)/2)
            for i, (k, slope) in enumerate(zip(profiles, slopes), 1):
                shift = slope * transform_cue(case.cue)
                by_model[i].append(((first-shift)**2 + (second-k*shift)**2)/2)
        prediction[left_out] = (len(test), tuple(statistics.mean(series) for series in by_model.values()),
                                tuple(slopes))
    return prediction


def near(left, right):
    return all(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10) for a, b in zip(left, right))


def main(dialogues, retagged):
    records, bouts = primary["inputs"](dialogues, retagged)
    for margin, alone in ((D(".04"), False), (D(".10"), False), (D(".04"), True)):
        cases = list(independently_select(records, bouts, margin, alone))
        expected, _ = primary["collect"](records, bouts, margin, alone)
        assert sorted(cases, key=lambda row: row.key) == sorted(expected, key=lambda row: row.key)
        dates = Counter(case.day for case in cases)
        largest = min(dates, key=lambda day: (-dates[day], day)) if dates else None
        if len(dates) >= 3:
            for cohort in (cases, [case for case in cases if case.day != largest]):
                independent = independent_fit(cohort)
                values, aggregate = primary["evaluate"](cohort)
                for day, (n, loss, slopes) in independent.items():
                    assert values[day][0] == n
                    assert near(values[day][1], loss) and near(values[day][2], slopes)
                assert near(aggregate, tuple(statistics.mean(x) for x in zip(
                    *(entry[1] for entry in independent.values()))))
        print(f"Independent agreement {margin}, isolated={alone}: {len(cases)} cases on {len(dates)} dates")


if __name__ == "__main__":
    main(*sys.argv[1:])
