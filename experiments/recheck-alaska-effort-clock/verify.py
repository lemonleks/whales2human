"""Independently count T-5177 opportunities and paired losses.

Enumerate calendar dates, then pivot hours and train by subtracting each held
year's sufficient statistics from the full roster. Do not import check.py.
"""

import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import fsum, log
from pathlib import Path
import re
import subprocess

PATH = Path(__file__).resolve().parent
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
SCHEDULES = ((11, 10, 5, 4), (9, 8, 7, 6), (11, 9, 7, 5), (10, 8, 6, 4))


def source():
    collected = defaultdict(lambda: defaultdict(list))
    pins = re.findall(r"^\| ([A-Z0-9-]+\.csv) \| `([a-f\d]{64})` \|$",
                      PATH.joinpath("plan.md").read_text(encoding="utf-8"), re.M)
    if len(pins) != 6:
        raise ValueError("Expected six pinned source files")
    total = 0
    for filename, digest in pins:
        site = filename.split(".")[0].split("-")[0]
        raw = subprocess.check_output([
            "git", "show", f"{BASE}:experiments/killer-whale-visits/hourly/{filename}"
        ], cwd=PATH.parents[1])
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Changed source: {filename}")
        for row in csv.DictReader(raw.decode().splitlines()):
            date_part, time_part = row["tbin"].split()
            month, day, year = map(int, date_part.split("/"))
            hour, minute = map(int, time_part.split(":"))
            if minute == 0:
                key = site, date(year, month, day)
                collected[key][hour].append(row)
            total += 1
    if total != 85576:
        raise ValueError("Unexpected source row count")
    return collected


def calendar(hourly):
    totals = defaultdict(Counter)
    data = []
    sites = sorted({key[0] for key in hourly})
    first, last = min(d for _, d in hourly), max(d for _, d in hourly)
    for offset in range((last - first).days + 1):
        day = first + timedelta(days=offset)
        tally = totals[day.year]
        for site in sites:
            by_hour = hourly.get((site, day), {})
            if 12 not in by_hour:
                continue
            tally["candidate"] += 1
            expected = [by_hour.get(hour, []) for hour in range(4, 13)]
            if any(len(rows) != 1 for rows in expected):
                continue
            rows = [entries[0] for entries in expected]
            if any(int(r["Effort_Bin"]) != 12 or int(r["Effort_Sec"]) != 3600 for r in rows):
                continue
            tally["eligible"] += 1
            present = {h for h, r in zip(range(4, 13), rows) if int(r["Count_Bin"]) > 0}
            hit = int(12 in present)
            for hours in SCHEDULES:
                ranks = [position for position, hour in enumerate(hours) if hour in present]
                if ranks:
                    last_hit = ranks[0]
                    group = site, (day.month - 1) // 3, len(ranks), last_hit
                    data.append((day, group, hours[last_hit] >= 9, hit))
                else:
                    tally["no_hit"] += 1
    return totals, data


def independent_counts(records, years):
    totals = Counter()
    own_year = Counter()
    distinct = Counter()
    distinct_year = Counter()
    for day, cell, short, hit in records:
        for key in ((cell, None), (cell, short)):
            totals[key, hit] += 1
            own_year[day.year, key, hit] += 1
    for day, cell, short in set((day, cell, short) for day, cell, short, _ in records):
        distinct[cell, short] += 1
        distinct_year[day.year, cell, short] += 1

    losses = defaultdict(list)
    labels = {}
    for day, cell, short, hit in records:
        year = day.year
        if min(distinct[cell, flag] - distinct_year[year, cell, flag] for flag in (0, 1)) < 20:
            continue
        a, b = (totals[(cell, None), bit] - own_year[year, (cell, None), bit] for bit in (0, 1))
        c, d = (totals[(cell, short), bit] - own_year[year, (cell, short), bit] for bit in (0, 1))
        p = (b + 0.5) / (a + b + 1)
        q = (d + 20 * p) / (c + d + 20)
        key = cell[0], day
        losses[key].append((-log(p if hit else 1 - p), -log(q if hit else 1 - q)))
        labels[key] = hit

    grouped = defaultdict(list)
    for key, scores in losses.items():
        site, day = key
        grouped[day.year].append((len(scores), labels[key], *(fsum(x) / len(scores) for x in zip(*scores))))
    yearly = []
    for year in years:
        days = grouped[year]
        if not days:
            yield year, 0, 0, 0, None, None
            continue
        views, hits, a, b = map(fsum, zip(*days))
        yearly.append((a / len(days), b / len(days)))
        yield year, len(days), int(hits), int(views), *yearly[-1]


def run():
    tallies, records = calendar(source())
    estimates = []
    for year, days, hits, views, effort, elapsed in independent_counts(records, sorted(tallies)):
        tally = tallies[year]
        results = "effort=NA elapsed=NA gain=NA"
        if effort is not None:
            results = f"effort={effort:.6f} elapsed={elapsed:.6f} gain={effort - elapsed:+.6f}"
            estimates.append((effort, elapsed))
        print(f"verified year {year} candidate_days={tally['candidate']} eligible_days={tally['eligible']} "
              f"no_hit_views={tally['no_hit']} scored_days={days} positive_days={hits} views={views} {results}")
    if estimates:
        a, b = (fsum(x) / len(estimates) for x in zip(*estimates))
        print(f"verified held effort={a:.6f} elapsed={b:.6f} gain={a - b:+.6f}")


if __name__ == "__main__":
    run()
