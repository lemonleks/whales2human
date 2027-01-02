"""Second count for weeks.py, by another method, and one check made after the score. Standard library only.

  python3 -I check.py

No draws for the ranges: the error of a difference of two ratio means follows from the block sums (linearised),
and the end is the estimate less 1.96 errors. It reads the table itself and imports nothing.
Post hoc: are neighbouring weeks alike? The 14-day error beside that of weeks of one recorder paired at random.
"""
import csv
import datetime as dt
import gzip
import math
import pathlib
import random
from collections import defaultdict

TABLE = pathlib.Path(__file__).resolve().parent.parent / "day-pace-canada" / "recordings.csv.gz"
EAST = dict(zip("386 507 376 504 377 506 384 510 383 505 385 509".split(),
                (-54.19047, -54.19012, -53.46022, -53.46050, -49.19638, -49.19592, -53.27441, -53.27477, -48.73373, -48.73358, -49.38087, -46.52543)))
LINE, PAIRINGS = math.log(0.965), 2000


def read():
    """By the published column `use`: what counts for pace and for company. Values less their usual, with time and side."""
    points = {"pace": defaultdict(dict), "second whale": defaultdict(dict)}
    with gzip.open(TABLE, "rt") as lines:
        for r in csv.DictReader(lines):
            if r["use"] in points:
                t = dt.datetime.strptime(r["recording"].split(".")[2], "%Y%m%dT%H%M%SZ") + dt.timedelta(seconds=339)
                value = float(r["pace"]) if r["use"] == "pace" else int(r["second_minutes"]) / int(r["asked_minutes"])
                points[r["use"]][r["deployment"]][int((t - dt.datetime(2016, 1, 1)).total_seconds())] = value
    out = []
    for per in points.values():
        rows = []
        for device, at in per.items():
            for t, v in at.items():
                hour = (t / 3600 + EAST[device] / 15) % 24
                if 6 <= hour < 15 or hour >= 18:
                    near = [w for s, w in at.items() if abs(s - t) < 648000]
                    rows.append((device, t, hour < 15, v - sum(near) / len(near)))
        out.append(rows)
    return out


def influence(rows):
    """The estimate, and what each recording adds to its error."""
    n = [sum(r[2] == s for r in rows) for s in (False, True)]
    m = [sum(r[3] for r in rows if r[2] == s) / n[s] for s in (False, True)]
    return m[1] - m[0], [(d, t, (v - m[s]) / n[s] * (1 if s else -1)) for d, t, s, v in rows]


def blocks(parts, days, shift):
    b = defaultdict(float)
    for d, t, x in parts:
        b[d, (t - 86400 * shift) // (86400 * days)] += x
    return b


def error(sums):
    return math.sqrt(sum(x * x for x in sums))


if __name__ == "__main__":
    pace, company = map(influence, read())
    print(f"pace {pace[0]:+.6f}, company {company[0]:+.6f}")
    for days in (7, 14):
        rooms = []
        for shift in range(days):
            low = [e - 1.96 * error(blocks(x, days, shift).values()) for e, x in (pace, company)]
            rooms.append(low[0] + min(0, 0.18 * low[1]) - 0.0032 - LINE)
        print(f"blocks of {days:2d} days: room {min(rooms):+.6f} to {max(rooms):+.6f}, above the line at {sum(r > 0 for r in rooms)} of {days} boundaries")

    print("\nPost hoc: error of the pace with 14-day blocks, beside weeks of one recorder paired at random")
    rng, higher, below = random.Random(0), [], []
    for shift in range(14):
        real = error(blocks(pace[1], 14, shift).values())
        by = defaultdict(list)
        for (d, _), x in blocks(pace[1], 7, shift).items():
            by[d].append(x)
        made = []
        for _ in range(PAIRINGS):
            sums = []
            for xs in by.values():
                rng.shuffle(xs)
                sums += [sum(xs[i:i + 2]) for i in range(0, len(xs), 2)]
            made.append(error(sums))
        made.sort()
        limit = pace[0] + min(0, 0.18 * (company[0] - 1.96 * error(blocks(company[1], 14, shift).values()))) - 0.0032 - LINE
        below.append(sum(limit - 1.96 * x < 0 for x in made) / PAIRINGS)
        higher.append(sum(x >= real for x in made) / PAIRINGS)
        print(f"  boundary {shift:2d}: 14 days {real:.6f}, paired at random {made[PAIRINGS // 2]:.6f} (95% {made[PAIRINGS // 40]:.6f} to {made[-PAIRINGS // 40]:.6f}), as large by chance {100 * higher[-1]:.1f}%, random pairs below the line {100 * below[-1]:.0f}%")
    print(f"  as large by chance, over the 14 boundaries: {100 * min(higher):.1f} to {100 * max(higher):.1f}%")
    print(f"  random pairs below the line, over the 14 boundaries: {100 * min(below):.0f} to {100 * max(below):.0f}%")
