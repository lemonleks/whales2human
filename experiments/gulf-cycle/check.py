"""Independent recount from UTC keys, plus a post-score exact bootstrap tail."""
import csv
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from random import Random


def exact_tail(weeks):
    # Gain >= 3 pp iff the sum of these integer margins is nonnegative.
    margins = [50 * diff - 3 * n for n, diff in weeks]
    ways = {0: 1}
    for _ in weeks:
        updated = defaultdict(int)
        for total, count in ways.items():
            for margin in margins:
                updated[total + margin] += count
        ways = updated
    assert sum(ways.values()) == len(weeks) ** len(weeks)
    return sum(v for k, v in ways.items() if k >= 0) / sum(ways.values())


def recount(path, start, length, saved):
    # Rebuild days from the recorded timestamps, without using file offsets.
    by_time = {}
    with path.open() as stream:
        for line in stream:
            n, stamp = line.strip().split(",")
            by_time[stamp.strip()] = int(n)
    stamps = sorted(by_time)
    values = [by_time[s] for s in stamps]
    zeros = "".join("Z" if v == 0 else "." for v in values)
    missing = {stamps[i] for m in re.finditer("Z{721,}", zeros)
               for i in range(m.start(), m.end())}
    dates = [start + timedelta(days=i) for i in range(length)]
    keys = [[f"{d:%Y%m%d}{t//60:02}{t%60:02}" for t in range(1440)] for d in dates]
    starts = []
    for day in keys:
        flags = "".join("A" if by_time[k] > 2 else "-" for k in day)
        starts.append([m.end()-3 for m in re.finditer("-----AAA", flags)])

    def compare(i, t):
        lags = [u-t for u in starts[i]]
        return [int(any(a <= lag <= a+10 for lag in lags)) for a in (29, 49, 69)]

    weeks = []
    total = late = 0
    for k in range(0, length, 7):
        scores = []
        for i, other in zip(range(k, k+7), [k+3, k+4, k+5, k+6, k, k+1, k+2]):
            for t in starts[i]:
                total += 1
                row = next(saved)
                assert row[:2] == [str(dates[i]), str(t)]
                if t >= 1359:
                    assert row[2:] == [""]*7
                    late += 1
                    continue
                a, b, c = compare(i, t)
                keep = int(not missing.intersection(keys[i][t-5:t+82]))
                assert list(map(int, row[2:])) == [a, b, c, *compare(other, t), keep]
                scores.append(b-a + b-c)
        assert scores
        weeks.append((len(scores), sum(scores)))

    gen = Random(5419)
    gains = []
    for _ in range(10000):
        n = diff = 0
        for _ in weeks:
            size, change = gen.choice(weeks)
            n += size
            diff += change
        gains.append(diff * 50 / n)
    gains.sort()
    print(path.name, total, "starts matched,", late, "late")
    print("95% pp", gains[249], gains[9749])
    print("fraction >= 3 pp, sampled", sum(g >= 3 for g in gains)/10000,
          "exact", exact_tail(weeks))


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    with open(sys.argv[2], newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        recount(directory / "Daily_activity_2015_W.csv", date(2015, 7, 2), 112, rows)
        recount(directory / "Daily_activity_2016_S.csv", date(2016, 9, 12), 140, rows)
        assert next(rows, None) is None
