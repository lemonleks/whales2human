"""T-5355. Python 3.9+. Run with DIR [local-events.csv] or --test."""
import csv
import hashlib
import sys
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path
from random import Random

# File suffix, first UTC day, complete file days before terminal midnight,
# first included day offset, number of weeks, SHA-256.
FILES = [
    ("2015_W", "2015-06-26", 122, 6, 16,
     "4deb4d883791d056f9ee037a94c9baeee4a8dd3dee2bec560956ab8b97dbcb19"),
    ("2016_S", "2016-09-11", 142, 1, 20,
     "78f251fd12adb971aa357458b36bdd11fd4f451d89b9d89017a6c6216df6672a"),
]


def read(directory, name, origin, days, digest):
    path = directory / f"Daily_activity_{name}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name}: wrong release")
    counts = []
    with path.open(newline="") as stream:
        for value, stamp in csv.reader(stream):
            expected = origin + timedelta(minutes=len(counts))
            if stamp.strip() != expected.strftime("%Y%m%d%H%M"):
                raise ValueError(f"Missing or duplicate minute at {expected}")
            counts.append(int(value))
    if len(counts) != days * 1440 + 1 or min(counts) < 0:
        raise ValueError(f"{name}: invalid count series")
    return counts


def outage_minutes(counts):
    bad = set()
    pos = 0
    for zero, run in groupby(counts, key=lambda n: n == 0):
        end = pos + sum(1 for _ in run)
        if zero and end - pos > 720:
            bad.update(range(pos, end))
        pos = end
    return bad


def starts(day):
    active = [n >= 3 for n in day]
    return {t for t in range(5, 1438)
            if all(active[t:t+3]) and not any(active[t-5:t])}


def hits(t, onsets):
    return tuple(int(any(u in onsets for u in range(t+k-5, t+k+6)))
                 for k in (34, 54, 74))


def totals(rows):
    rows = list(rows)
    return (len(rows), *(sum(row[i] for row in rows) for i in range(3)))


def gain(n, early, middle, late):
    return 50 * (2 * middle - early - late) / n if n else float("nan")


def estimate(weeks):
    # Each row holds a count and twice the number of excess central hits.
    blocks = [(n, 2*m-e-l) for n, e, m, l in weeks]
    rng = Random(5419)
    draws = []
    for _ in range(10000):
        sample = [blocks[rng.randrange(len(blocks))] for _ in blocks]
        size = sum(n for n, _ in sample)
        if not size:
            return None
        draws.append(50 * sum(diff for _, diff in sample) / size)
    draws.sort()
    return draws[249], draws[9749]


def score(counts, offset, n_weeks, origin, events=None, verbose=True):
    bad = outage_minutes(counts)
    days = [starts(counts[d*1440:(d+1)*1440])
            for d in range(offset, offset + 7*n_weeks)]
    real, shifted, screened, weeks = [], [], [], []
    excluded = 0
    for i, onsets in enumerate(days):
        d = offset + i
        date = (origin + timedelta(days=d)).date()
        decoy = days[i - i % 7 + (i+3) % 7]
        daily = []
        for t in sorted(onsets):
            if t + 81 > 1439:
                excluded += 1
                if events:
                    events.writerow([date, t] + [""] * 7)
                continue
            actual, control = hits(t, onsets), hits(t, decoy)
            keep = bad.isdisjoint(range(d*1440+t-5, d*1440+t+82))
            daily.append(actual)
            shifted.append(control)
            if keep:
                screened.append(actual)
            if events:
                events.writerow([date, t, *actual, *control, int(keep)])
        if i % 7 == 0:
            first = len(real)
        real.extend(daily)
        if verbose:
            print(date, len(onsets) - len(daily), *totals(daily))
        if i % 7 == 6:
            weeks.append(totals(real[first:]))

    n, e, m, l = totals(real)
    delta = gain(n, e, m, l)
    clock = gain(*totals(shifted))
    clean = gain(*totals(screened))
    interval = estimate(weeks)
    supported = sum(w[0] > 0 for w in weeks)
    omit = [gain(n-a, e-b, m-c, l-d) for a, b, c, d in weeks]
    verdict = "unresolved"
    if n >= 200 and supported >= 12 and interval:
        low, high = interval
        if high < 3:
            verdict = "failed"
        elif (delta >= 3 and low > 0 and m > max(e, l) and delta > clock
              and min(omit) > 0 and clean > 0):
            verdict = "held"
    if verbose:
        print("dates with forecasts", sum(any(t <= 1358 for t in s) for s in days),
              "late exclusions", excluded, "weeks", supported)
        for i, w in enumerate(weeks, 1):
            print(f"week {i:02}", *w, f"gain {gain(*w):+.4f} omit {omit[i-1]:+.4f}")
        for label, rows in (("real", real), ("shifted", shifted), ("screened", screened)):
            print(label, *totals(rows), f"gain {gain(*totals(rows)):+.4f}")
        print("95% pp", interval, verdict)
    return verdict


def test():
    assert outage_minutes([0]*720 + [1] + [0]*721) == set(range(721, 1442))
    assert hits(100, {129, 159, 180}) == (1, 1, 0)
    for spacing, expected in [(54, "held"), (90, "failed")]:
        counts = [1] * (16*7*1440)
        for d in range(16*7):
            t = d*1440 + 10 + 100*(d % 7)
            for u in (t, t + spacing):
                counts[u:u+3] = [3]*3
        result = score(counts, 0, 16, datetime(2015, 7, 2), verbose=False)
        assert result == expected
        print(spacing, result)


def run(directory, events=None):
    if events:
        events.writerow("date t early center late dayEarly dayCenter dayLate keep".split())
    results = []
    for name, start, length, offset, weeks, digest in FILES:
        origin = datetime.fromisoformat(start)
        print(name, "date excluded eligible early center late")
        values = read(directory, name, origin, length, digest)
        results.append(score(values, offset, weeks, origin, events))
    print("joint", "failed" if "failed" in results else
          "held" if results == ["held", "held"] else "unresolved")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) == 3:
        with open(sys.argv[2], "x", newline="") as output:
            run(Path(sys.argv[1]), csv.writer(output))
    else:
        run(Path(sys.argv[1]))
