"""Test missing times around ten-second boundaries in S120."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

import openpyxl

SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
S, F = "systematic", "first"
TARGET = date(2015, 3, 31)
UNIT = 10**21
STEP = UNIT // 10
MS = UNIT // 1000
PERIOD = UNIT * 10


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S120 workbook")
    files = {S: defaultdict(set), F: defaultdict(set)}
    days = defaultdict(set)
    rows, repeats, strings = Counter(), Counter(), Counter()
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for sheet in book:
        cells = sheet.values
        assert next(cells)[:5] == ("Year", "Recording", "Date", "Name", "TOA")
        for yr, section, stamp, name, value, *_ in cells:
            kind = {"1st clicks": F, "systematic recordings": S}[section.strip().lower()]
            key = name.strip()
            assert key and stamp.year == yr
            days[key].add(stamp.date())
            t = D(str(value)) * UNIT
            assert t.is_finite() and t >= 0 and t == int(t)
            rows[kind] += 1
            strings[kind] += int(isinstance(value, str))
            repeats[kind] += int(int(t) in files[kind][key])
            files[kind][key].add(int(t))
    book.close()
    for kind in (S, F):
        print(kind, "rows, text numbers, duplicate marks, files",
              rows[kind], strings[kind], repeats[kind], len(files[kind]))
    print("Shared names", len(files[S].keys() & files[F].keys()))
    print("Mixed dates", sorted(k for k, d in days.items() if len(d) != 1))
    return files, {k: next(iter(d)) for k, d in days.items() if len(d) == 1}


def whole(times):
    """Cycles [10j-5, 10j+5) fully between file extrema, j >= 1."""
    half = PERIOD // 2
    first = max(1, -(-(min(times)+half)//PERIOD))
    last = (max(times)-half)//PERIOD
    return [t for t in times if first*PERIOD-half <= t < last*PERIOD+half]


def phases(times, ms):
    """At most one of the 100 phases can qualify, even for radius 50 ms."""
    assert 0 < ms <= 50
    counts = [0]*100
    ties = 0
    for t in times:
        phase = t % PERIOD
        ties += int(min(phase, PERIOD-phase) == ms*MS)
        index, distance = divmod(phase, STEP)
        if 2*distance > STEP:
            index += 1
            distance = STEP-distance
        if distance < ms*MS:
            counts[index % 100] += 1
    return counts, ties


def combine(vectors):
    return [sum(row) for row in zip(*vectors)]


def reduction(v):
    return 1 - 99*v[0]/sum(v[1:]) if sum(v[1:]) else float("nan")


def summary(group, ms):
    observations = [phases(v, ms) for v in group.values()]
    counts = combine(a for a, _ in observations)
    labels = [len(group), sum(map(len, group.values())), sum(a[0]>0 for a, _ in observations),
              counts[0], sum(eq for _, eq in observations), min(counts[1:]),
              round(sum(counts[1:])/99, 3), counts[1], counts[99], counts[10], counts[50]]
    return counts, labels


def report(kind, files, days):
    inner = {k: v for k, t in files.items() if (v := whole(t))}
    print(kind)
    print("ms scope files marks files_hitting hits ties min mean +0.1 -0.1 +1 +5")
    for ms in (42, 50, 25, 10):
        print(ms, "all", *summary(files, ms)[1])
        total, fields = summary(inner, ms)
        print(ms, "inner", *fields)
        if ms not in (42, 50):
            continue
        by_day = defaultdict(list)
        for k, v in inner.items():
            if k in days:
                by_day[days[k]].extend(v)
        pct = {}
        for day in sorted(by_day):
            values = by_day[day]
            pct[day] = [100*n/len(values) for n in phases(values, ms)[0]]
        sums = combine(pct.values())
        mean = [x/len(pct) for x in sums]
        loo = [reduction([a-b for a, b in zip(sums, row)]) for row in pct.values()]
        print("  dated days, marks, mean hit %, min and mean control %, reduction, worst omission",
              len(pct), sum(map(len, by_day.values())), *[round(x, 6) for x in
              (mean[0], min(mean[1:]), sum(mean[1:])/99, reduction(mean), min(loo))])
        passes = (len(pct) >= 10 and fields[1] >= 10000 and min(loo) >= .8 and
                  all(v[0] < min(v[1:]) and reduction(v) >= .9 for v in (total, mean)))
        for year in sorted({d.year for d in pct}):
            subset = [d for d in pct if d.year == year]
            events, row = summary({d: by_day[d] for d in subset}, ms)
            equal = combine(pct[d] for d in subset)
            print("  year, days, marks, hits, min, mean, reduction event, date",
                  year, len(subset), row[1], row[3], row[5], row[6],
                  round(reduction(events), 5), round(reduction(equal), 5))
            if len(subset) >= 5 and row[1] >= 5000:
                passes &= reduction(events) >= .8 and reduction(equal) >= .8
        if kind == S:
            if ms == 42:
                print("  primary rule passes", passes)
            target = {k: v for k, v in inner.items() if days.get(k) == TARGET}
            print(ms, TARGET, *summary(target, ms)[1])
            for k in sorted(target):
                if k.endswith(("195623", "165950")):
                    print(ms, k, *summary({k: target[k]}, ms)[1])


def main(path):
    files, days = read(path)
    report(S, files[S], days)
    report(F, files[F], days)
    report("first-exclusive", {k: v for k, v in files[F].items() if k not in files[S]}, days)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
