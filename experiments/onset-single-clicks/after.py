"""Two counts made after both pipeline checks had failed. Committed tables only.

No click of the release is read and no listener is involved:

1. How many published bouts of T-2038 (experiments/slow-listeners/<year>-bouts.csv)
   have a committed slow row of T-2986 (experiments/whale-minutes/slow/<year>.csv.gz)
   in the same recording that begins within 2 s, and within 0.1 s.
2. Where in the hour the rows begin that caller screen 1 of plan version 2 calls
   the echosounder: scatter < 0.01 and |gap - 6.00| <= 0.02.

Standard library only. Run from the repository root:

    python3 -I -B experiments/onset-single-clicks/after.py
"""

import csv
import gzip
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLISHED = ROOT / "experiments" / "slow-listeners"
SLOW = ROOT / "experiments" / "whale-minutes" / "slow"
SPENT = ("2022", "2023", "2024")
NEAR = 2.0
SAME = 0.1
SOUNDER_SCATTER = 0.01
SOUNDER_GAP = 6.00
SOUNDER_ROOM = 0.02


def committed(deployment):
    rows = defaultdict(list)
    with gzip.open(SLOW / f"{deployment}.csv.gz", "rt", newline="") as handle:
        for row in csv.DictReader(handle):
            rows[row["recording"]].append(row)
    return rows


def published(year):
    rows = defaultdict(list)
    with open(PUBLISHED / f"{year}-bouts.csv", newline="") as handle:
        for row in csv.DictReader(handle):
            # "AMAR370.20240515T170124Z" -> "20240515T170124Z"
            rows[row["recording"].split(".", 1)[1]].append(float(row["begin"]))
    return rows


def minute_of_hour(stamp, begin):
    """Minutes after the full hour at which a row begins, from the recording stamp."""
    minutes, seconds = int(stamp[11:13]), int(stamp[13:15])
    return ((minutes * 60 + seconds + begin) / 60.0) % 60.0


def bouts_against_rows():
    print("== 1. Published bouts of T-2038 against the committed slow rows of T-2986")
    total = near_total = 0
    for year in SPENT:
        pub, com = published(year), committed(year)
        bouts = sum(len(v) for v in pub.values())
        rows = sum(len(v) for v in com.values())
        near = same = 0
        for stamp, begins in pub.items():
            others = [float(row["begin"]) for row in com.get(stamp, [])]
            for begin in begins:
                gap = min((abs(begin - other) for other in others), default=None)
                if gap is not None and gap <= NEAR:
                    near += 1
                if gap is not None and gap <= SAME:
                    same += 1
        total += bouts
        near_total += near
        print(
            f"deployment={year} published_bouts={bouts} committed_rows={rows} "
            f"published_with_row_within_2s={near} within_0.1s={same}"
        )
    print(f"all published_bouts={total} published_with_row_within_2s={near_total}")


def sounder_rows():
    print("== 2. Rows that caller screen 1 calls the echosounder, by the minute of the hour they begin in")
    marked = []
    tables = 0
    rows_all = 0
    for path in sorted(SLOW.glob("*.csv.gz")):
        tables += 1
        deployment = path.name[: -len(".csv.gz")]
        for stamp, rows in committed(deployment).items():
            for row in rows:
                rows_all += 1
                if (
                    float(row["scatter"]) < SOUNDER_SCATTER
                    and abs(float(row["gap"]) - SOUNDER_GAP) <= SOUNDER_ROOM
                ):
                    marked.append((deployment, minute_of_hour(stamp, float(row["begin"]))))
    by_deployment = defaultdict(list)
    for deployment, minute in marked:
        by_deployment[deployment].append(minute)
    for deployment in sorted(by_deployment):
        minutes = sorted(by_deployment[deployment])
        print(
            f"deployment={deployment} marked={len(minutes)} "
            f"first_minute={minutes[0]:.1f} last_minute={minutes[-1]:.1f}"
        )
    minutes = sorted(minute for _, minute in marked)
    in_first_ten = sum(1 for minute in minutes if minute < 10.0)
    in_listed_window = sum(1 for minute in minutes if 47.0 <= minute < 59.0)
    print(
        f"all tables={tables} rows={rows_all} marked={len(minutes)} "
        f"earliest_minute={minutes[0]:.1f} latest_minute={minutes[-1]:.1f} "
        f"within_10_min_after_the_hour={in_first_ten} in_minutes_47_to_58={in_listed_window}"
    )


if __name__ == "__main__":
    bouts_against_rows()
    sounder_rows()
