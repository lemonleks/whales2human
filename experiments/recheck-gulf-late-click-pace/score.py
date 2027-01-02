"""Frozen T-2730 late-click pace audit. No raw audio is read."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
from io import StringIO
import json
from pathlib import Path
import random
import re
import statistics
import subprocess

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FILES = {
    "recordings.csv": "0298742a9d8c54585468bbb49485d4a1bb26ccdb903ac45aef7bacfb8353d517",
    "line_clicks.csv.gz": "f8372c0f911445c5eefbc059bd62d7361d6e36a546a360d613192966c5591747",
    "clicks.csv.gz": "a8a391b03586a9e591ee36ad821e8425e3f096f3f184872f6dbbcee08bdf1013",
}
OFFSETS = (0, -24000, -16000, -8000, 8000, 16000, 24000)
GATE = 2000
END = 300_000_000
ARCHIVE = re.compile(
    r"boem/audio/boem_ngomexpam/rockhopper/(dep\d+_s\d+)/audio/"
    r"[^/]+_(\d{8})_(\d{6})Z\.flac"
)


def records(name):
    data = subprocess.check_output(["git", "show", f"{PIN}:experiments/echo-lines/{name}"])
    if hashlib.sha256(data).hexdigest() != FILES[name]:
        raise ValueError(f"unexpected digest: {name}")
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(StringIO(data.decode("utf-8")))


def to_us(value):
    return round(Decimal(value) * 1_000_000)


def archive_inventory():
    counts = Counter()
    by_name = defaultdict(list)
    rows = list(records("recordings.csv"))
    repeats = Counter(row["md5"] for row in rows if row["md5"])
    archive_paths = Counter(row["archive_path"] for row in rows if row["archive_path"])
    for row in rows:
        by_name[row["stretch"]].append(row)
    kept = {}
    for name, copies in sorted(by_name.items()):
        if len(copies) != 1:
            counts["duplicate_stretch"] += len(copies)
            continue
        row = copies[0]
        if row["counted_here"] != "1" or row["used_for_tuning"] != "0":
            counts["outside_core"] += 1
            continue
        if row["detector_heard_in_training"] != "0":
            counts["training"] += 1
            continue
        match = ARCHIVE.fullmatch(row["archive_path"])
        if not match or name != f"{match[1]}_{match[2]}T{match[3]}":
            counts["archive_join"] += 1
            continue
        stamp = datetime.strptime(match[2] + match[3], "%Y%m%d%H%M%S")
        if stamp.hour * 3600 + stamp.minute * 60 + stamp.second > 86100:
            counts["midnight"] += 1
            continue
        if match[1].endswith("_s9") and match[2] >= "20200402":
            counts["s9_duplicate_period"] += 1
            continue
        if repeats[row["md5"]] > 1 or archive_paths[row["archive_path"]] > 1:
            counts["duplicate_archive"] += 1
            continue
        kept[name] = stamp.date().isoformat()
    return kept, counts


def read_lists(kept):
    lines = defaultdict(lambda: defaultdict(list))
    detect = defaultdict(list)
    jumps = defaultdict(list)
    invalid = set()
    for row in records("line_clicks.csv.gz"):
        name = row["stretch"]
        if name not in kept:
            continue
        try:
            time, delay = to_us(row["time_s"]), to_us(row["delay_s"])
            if not (delay > 0 and 0 <= time < time + delay < END) or not row["line"]:
                raise ValueError
            lines[name][row["line"]].append((time, delay))
        except (ValueError, ArithmeticError):
            invalid.add(name)
    for row in records("clicks.csv.gz"):
        name = row["stretch"]
        if name not in kept:
            continue
        try:
            time = to_us(row["time_s"])
            flag = row["recorder_jump"]
            if not (0 <= time < END and flag in ("0", "1")):
                raise ValueError
            detect[name].append(time)
            if flag == "1":
                jumps[name].append(time)
        except (ValueError, ArithmeticError):
            invalid.add(name)
    for name in kept:
        detect[name].sort()
        jumps[name].sort()
        arrays = [detect[name]]
        for points in lines[name].values():
            points.sort()
            arrays.append([time for time, _ in points])
        if any(len(set(arr)) != len(arr) for arr in arrays):
            invalid.add(name)
    return lines, detect, jumps, invalid


def between(values, lo, hi):
    return values[bisect_left(values, lo):bisect_right(values, hi)]


def in_gate(values, center, width=GATE):
    return between(values, center - width, center + width)


def lookups(lines):
    """Lists indexed by time, retaining the line-row and path of every point."""
    lookup = []
    for line, entries in lines.items():
        for index, (t, delay) in enumerate(entries):
            lookup.extend(((t, line, index, 0), (t + delay, line, index, 1)))
    lookup.sort()
    return [row[0] for row in lookup], lookup


def conflicts(lookup, center, line, midpoint, path, width=GATE):
    times, rows = lookup
    left = bisect_left(times, center - width)
    right = bisect_right(times, center + width)
    expected = (line, midpoint + path, 0) if path is not None else None
    middle_late = (line, midpoint, 1)
    return any(row[1:] not in (expected, middle_late) for row in rows[left:right])


def predicted(a, b, c, left_delay, right_delay):
    return round(Fraction(left_delay * (c - b) + right_delay * (b - a), c - a))


def search(a, b, c, line, index, lag, lookup, detections, width=GATE, shift=0):
    centers = tuple(b + lag + shift + offset for offset in OFFSETS)
    # Fixed physical gates even when the sensitivity narrows detector matching.
    if any(
        x-GATE-b <= 92000 or x-GATE <= b+GATE or x+GATE >= c-GATE
        or 4*(x-GATE-a-GATE) < 5*(b-a)
        for x in centers
    ):
        return "search_geometry", centers, ()
    if any(conflicts(lookup, x, line, index, None) for x in centers):
        return "competing_search", centers, ()
    hits = tuple(in_gate(detections, x, width) for x in centers)
    if any(len(h) > 1 for h in hits):
        return "multiple_late", centers, ()
    return None, centers, tuple(h[0] if h else None for h in hits)


def triples(lines, detections, jumps):
    lookup = lookups(lines)
    counts = Counter()
    eligible = []
    for line, entries in sorted(lines.items()):
        for index in range(2, len(entries) - 2):
            counts["interior"] += 1
            (a, da), (b, _), (c, dc) = entries[index-1:index+2]
            x, y = b-a, c-b
            if min(x, y) < 250000 or max(x, y) > 2500000 or 4*max(x, y) > 5*min(x, y):
                counts["reference_pace"] += 1
                continue
            if a-GATE < 0 or c+GATE >= END or between(jumps, a-GATE, c+GATE):
                counts["boundary_or_jump"] += 1
                continue
            if any(conflicts(lookup, t, line, index, k) for k, t in zip((-1, 0, 1), (a, b, c))):
                counts["competing_early"] += 1
                continue
            anchor_hits = [in_gate(detections, t) for t in (a, b, c)]
            if len(anchor_hits[0]) != 1 or len(anchor_hits[2]) != 1:
                counts["outer_anchors"] += 1
                continue
            if len(anchor_hits[1]) > 1:
                counts["multiple_early"] += 1
                continue
            lag = predicted(a, b, c, da, dc)
            failure, centers, hits = search(a, b, c, line, index, lag, lookup, detections)
            if failure:
                counts[failure] += 1
                continue
            eligible.append((c, a, b, line, index, lag, anchor_hits, centers, hits))
    last = -END
    for c, a, b, line, index, lag, anchor_hits, centers, hits in sorted(eligible):
        if a <= last + 2*GATE:
            counts["disjoint"] += 1
            continue
        last = c
        flags = []
        for width, shift in ((1500, 0), (2000, -2000), (2000, 2000)):
            failure, _, sens_hits = search(a, b, c, line, index, lag, lookup, detections, width, shift)
            flags.append(None if failure else tuple(v is not None for v in sens_hits))
        counts["retained"] += 1
        yield (a, b, c, line, index, lag, anchor_hits, centers, hits, flags)
    yield counts


def aggregate(cases, sensitivity=None, early=False):
    by_date = defaultdict(list)
    for date, sets in sorted(cases.items()):
        for rows in sets.values():
            chosen = []
            for row in rows:
                _, _, _, _, _, _, anchors, _, reports, flags = row
                if bool(anchors[1]) != early:
                    continue
                vector = tuple(v is not None for v in reports) if sensitivity is None else flags[sensitivity]
                if vector is not None:
                    chosen.append(vector)
            if chosen:
                mean = tuple(statistics.mean(items) for items in zip(*chosen))
                by_date[date].append((len(chosen), mean, tuple(map(sum, zip(*chosen)))))
    summaries = {}
    for date, stretches in by_date.items():
        summaries[date] = (
            sum(stretch[0] for stretch in stretches),
            len(stretches),
            tuple(statistics.mean(items) for items in zip(*(s[1] for s in stretches))),
            tuple(map(sum, zip(*(s[2] for s in stretches)))),
        )
    return summaries


def estimates(summary, omit=None):
    values = [v[2] for k, v in summary.items() if k != omit]
    if not values:
        return None
    rates = tuple(statistics.mean(items) for items in zip(*values))
    base = statistics.mean(rates[1:])
    return rates, base, rates[0] - base


def bootstrap(summary):
    units = [(rates[0], statistics.mean(rates[1:])) for _, _, rates, _ in summary.values()]
    if not units:
        return None
    rng = random.Random(2730)
    draws = []
    for _ in range(10000):
        a, b = map(statistics.mean, zip(*rng.choices(units, k=len(units))))
        draws.append((a, b, a-b))
    return tuple((s[249], s[9749]) for s in map(sorted, zip(*draws)))


def render(label, summary, detailed=False):
    n = sum(v[0] for v in summary.values())
    s = sum(v[1] for v in summary.values())
    if not summary:
        print(f"{label}: n=0 dates=0 stretches=0")
        return {"n": 0, "dates": 0}
    rates, base, delta = estimates(summary)
    print(f"{label}: n={n} dates={len(summary)} stretches={s} "
          f"target={rates[0]:.6f} control={base:.6f} difference={delta:+.6f}")
    outcome = dict(n=n, dates=len(summary), stretches=s, target=rates[0], control=base, delta=delta)
    if detailed:
        intervals = bootstrap(summary)
        loo = {date: e[2] for date in summary if (e := estimates(summary, omit=date)) is not None}
        support = n >= 100 and len(summary) >= 10
        hit = support and delta >= .02 and intervals[2][0] > 0 and min(loo.values()) > 0
        excludes = support and intervals[2][1] < .02
        verdict = ("POSITIVE_AUDIT" if hit else "INSUFFICIENT_SUPPORT" if not support else
                   "BELOW_TARGET" if excludes else "INCONCLUSIVE" if intervals[2][0] <= 0 else "RULE_MISSED")
        print(f"intervals target={intervals[0]} control={intervals[1]} difference={intervals[2]}")
        for date, (count, stretches, date_rates, date_hits) in summary.items():
            print(f"date {date}: triples={count} stretches={stretches} hits={date_hits} "
                  f"rates={','.join(f'{value:.6f}' for value in date_rates)} omit={loo.get(date)}")
        print("pooled hits by center", tuple(map(sum, zip(*(v[3] for v in summary.values())))))
        print("equal-date rates by center", ",".join(f"{value:.6f}" for value in rates))
        print("verdict", verdict)
        outcome.update(intervals=intervals, loo=loo, verdict=verdict, rates=rates)
    return outcome


def planted():
    a, b, c = 10_000_000, 10_500_000, 11_000_000
    lag = 250000
    lines = {"A": [(a-500000, lag), (a, lag), (b, lag), (c, lag), (c+500000, lag)]}
    for values, classification, expected in (
        ([a, b+lag, c], 0, (True, False, False, False, False, False, False)),
        ([a, b, b+lag, c], 1, (True, False, False, False, False, False, False)),
        (sorted([a, c] + [b+lag+x for x in OFFSETS]), 0, (True,)*7),
    ):
        rows = list(triples(lines, values, []))
        assert len(rows) == 2 and bool(rows[0][6][1]) == classification
        assert tuple(h is not None for h in rows[0][8]) == expected
    data = dict(lines, B=[(b+lag, 300000)])
    rows = list(triples(data, [a, b+lag, c], []))
    assert len(rows) == 1 and rows[0]["competing_search"] == 1
    print("PLANTED_PASS replacement copy no-advantage overlap")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--uniqueness", choices=("stretch", "line"), default="stretch")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    planted()
    kept, archive_counts = archive_inventory()
    print("stretches selected", len(kept), "archive exclusions", dict(sorted(archive_counts.items())))
    lines, detect, jumps, invalid = read_lists(kept)
    repeated_across_lines = set()
    for name in kept:
        reference_times = [time for points in lines[name].values() for time, _ in points]
        if len(set(reference_times)) != len(reference_times):
            repeated_across_lines.add(name)
    print(f"reference uniqueness={args.uniqueness} repeated-within-stretch={len(repeated_across_lines)}")
    counts = Counter()
    cases = defaultdict(dict)
    for name, date in kept.items():
        if name in invalid:
            counts["invalid_stretch"] += 1
            continue
        if args.uniqueness == "stretch" and name in repeated_across_lines:
            counts["repeated_reference_stretch"] += 1
            continue
        if not lines[name]:
            counts["no_published_line_stretch"] += 1
            continue
        *rows, exclusions = triples(lines[name], detect[name], jumps[name])
        counts.update(exclusions)
        if rows:
            cases[date][name] = rows
    print("coverage", dict(sorted(counts.items())))
    outcomes = {"primary": render("late-only", aggregate(cases), detailed=True)}
    outcomes["both"] = render("both-early-and-late", aggregate(cases, early=True))
    for index, label in enumerate(("gate 1.5 ms", "lag -2 ms", "lag +2 ms")):
        outcomes[label] = render(label, aggregate(cases, sensitivity=index))
    if args.summary:
        details = {date: values for date, values in aggregate(cases).items()}
        args.summary.write_text(json.dumps(dict(outcomes=outcomes, coverage=dict(counts), dates=details),
                                           indent=2) + "\n", encoding="utf-8")
    if args.cases:
        date_sizes = {date: sizes[:2] for date, sizes in aggregate(cases).items()}
        with args.cases.open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["utc_date", "stretch", "line", "middle_index", "a_us", "b_us", "c_us",
                             "interpolated_lag_us", "a_hit_us", "b_hit_us", "c_hit_us", "primary_weight"]
                            + [f"center_{offset}_us" for offset in OFFSETS]
                            + [f"hit_{offset}_us" for offset in OFFSETS])
            for date, sets in cases.items():
                for name, rows in sets.items():
                    misses = sum(not row[6][1] for row in rows)
                    for a, b, c, line, i, lag, anchors, centers, hits, _ in rows:
                        weight = 0 if anchors[1] else Fraction(1, len(date_sizes)*date_sizes[date][1]*misses)
                        writer.writerow([date, name, line, i, a, b, c, lag,
                                         *(v[0] if v else "" for v in anchors), str(weight), *centers, *hits])


if __name__ == "__main__":
    main()
