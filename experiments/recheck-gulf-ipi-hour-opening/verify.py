"""Independently construct the selected hours and paired estimates with SQLite."""

import argparse
import csv
import gzip
import math
import sqlite3
import subprocess
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path


def read(name):
    revision = "6c6ff7689021c54df0a56fc9f8f7b45845eff8bd"
    spec = f"{revision}:experiments/whale-minutes/{name}"
    blob = subprocess.run(["git", "show", spec], check=True, capture_output=True).stdout
    content = gzip.decompress(blob) if name.endswith(".gz") else blob
    return list(csv.DictReader(content.decode("utf-8").splitlines()))


def monday(stamp):
    day = date.fromisoformat(stamp[:8])
    return (day - timedelta(days=day.weekday())).isoformat()


def season(stamp):
    return "Aug-Oct" if 8 <= date.fromisoformat(stamp).month <= 10 else "Nov-Jul"


def load(db):
    db.create_function("monday", 1, monday)
    db.create_function("season", 1, season)
    db.executescript("""
        CREATE TABLE hours (recorder, hour, recordings INTEGER, listened INTEGER);
        CREATE TABLE files (recorder, stamp, seconds REAL, noise REAL, fit REAL);
        CREATE TABLE tracks (recorder, stamp, whale, uneven REAL);
        CREATE TABLE lay (recorder PRIMARY KEY, first, last);
        CREATE TABLE days (recorder, day, kind);
        CREATE TABLE beat (recorder, stamp, whale, power REAL);
        CREATE TABLE peaks (recorder, stamp, whale, ordinal INTEGER, ms REAL,
                           height REAL, hydrophones INTEGER, halves INTEGER);
        CREATE TABLE strict (recorder, stamp, whale, ms REAL);
    """)
    ids = ("2022", "2023", "2024")
    for recorder in ids:
        for table, columns in (
            ("hours", ("hour", "recordings", "listened")),
            ("files", ("recording", "seconds", "noise", "fit")),
            ("tracks", ("recording", "whale", "uneven")),
        ):
            folder = {"files": "recordings", "tracks": "whales"}.get(table, table)
            records = read(f"{folder}/{recorder}.csv.gz")
            placeholders = ",".join("?" for _ in range(len(columns) + 1))
            db.executemany(f"INSERT INTO {table} VALUES ({placeholders})", [
                (recorder, *(r[k] or None for k in columns)) for r in records
            ])
    for table, path, columns in (
        ("lay", "lays.csv", ("recorder", "water_from", "water_until")),
        ("days", "days.csv", ("recorder", "day", "kind")),
        ("beat", "beats.csv.gz", ("recorder", "recording", "whale", "power")),
        ("strict", "peaks.csv.gz", ("recorder", "recording", "whale", "by_2310")),
    ):
        placeholders = ",".join("?" for _ in columns)
        db.executemany(f"INSERT INTO {table} VALUES ({placeholders})", [
            tuple(r[k] if r[k] or k == "kind" else None for k in columns)
            for r in read(path) if r["recorder"] in ids
        ])
    db.executemany("INSERT INTO peaks VALUES (?,?,?,?,?,?,?,?)", [
        (r["recorder"], r["recording"], r["whale"], ordinal, *peak.split("/"))
        for r in read("peaks.csv.gz") if r["recorder"] in ids
        for ordinal, peak in enumerate(r["peaks"].split())
    ])


CORE = """
CREATE TEMP VIEW opportunities AS
WITH recorded AS (
    SELECT *, substr(stamp,1,11) AS hour, monday(stamp) AS week,
           season(date(monday(stamp))) AS period
    FROM files
), full_hours AS (
    SELECT f.recorder, f.hour
    FROM recorded f
    JOIN hours h USING (recorder,hour)
    JOIN lay l USING (recorder)
    WHERE h.recordings=3 AND h.listened=3
    GROUP BY f.recorder, f.hour
    HAVING count(*)=3 AND count(DISTINCT f.stamp)=3
       AND sum(f.stamp BETWEEN l.first AND l.last AND seconds>=270 AND noise<=-40)=3
)
SELECT f.*, row_number() OVER (PARTITION BY f.recorder,f.hour ORDER BY f.stamp) AS slot
FROM recorded f JOIN full_hours h USING (recorder,hour)
WHERE season(date(f.week,'+6 days'))=f.period;

CREATE TEMP VIEW readings AS
WITH ranked AS (
    SELECT *, row_number() OVER (PARTITION BY recorder,stamp,whale ORDER BY ordinal) AS rank
    FROM peaks WHERE ms>4.3 AND ms<9 AND height>=6 AND hydrophones>=3 AND halves=2
), qualified AS (
    SELECT recorder,stamp,whale,ms,'tallest' AS rule FROM ranked WHERE rank=1
    UNION ALL
    SELECT recorder,stamp,whale,ms,'strict' AS rule FROM strict WHERE ms>4.3 AND ms<9
), ordered AS (
    SELECT o.recorder,o.stamp,q.rule,q.ms,
           row_number() OVER (PARTITION BY o.recorder,o.stamp,q.rule ORDER BY q.ms) AS rank,
           count(*) OVER (PARTITION BY o.recorder,o.stamp,q.rule) AS n
    FROM opportunities o
    JOIN tracks t USING (recorder,stamp)
    JOIN beat b USING (recorder,stamp,whale)
    JOIN qualified q USING (recorder,stamp,whale)
    JOIN days d ON d.recorder=o.recorder AND d.day=substr(o.stamp,1,8)
    WHERE o.fit>=70 AND d.kind<>'other' AND NOT (t.uneven>=8 AND b.power>=6)
)
SELECT recorder,stamp,rule,avg(ms) AS value
FROM ordered WHERE rank BETWEEN (n+1)/2 AND (n+2)/2
GROUP BY recorder,stamp,rule;
"""

ROLLUP = """
WITH paired AS (
    SELECT o.recorder,o.period,o.week,o.hour,
           max(CASE WHEN o.slot=1 THEN r.value END) AS opening,
           avg(CASE WHEN o.slot>1 THEN r.value END) AS later
    FROM opportunities o LEFT JOIN readings r
         ON o.recorder=r.recorder AND o.stamp=r.stamp AND r.rule=?
    GROUP BY o.recorder,o.period,o.week,o.hour
    HAVING opening IS NOT NULL AND count(r.value)>=?
), daily AS (
    SELECT recorder,period,week,substr(hour,1,8) AS day,
           avg(opening) AS o,avg(later) AS l,count(*) AS hours
    FROM paired GROUP BY recorder,period,week,day
), weekly AS (
    SELECT recorder,period,week,avg(o) AS o,avg(l) AS l,sum(hours) AS hours
    FROM daily GROUP BY recorder,period,week
)
SELECT recorder,period,avg(o),avg(l),sum(hours),count(*)
FROM weekly GROUP BY recorder,period ORDER BY recorder,period;
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as db:
        load(db)
        db.executescript(CORE)
        positions = {}
        for rule in ("tallest", "strict"):
            positions[rule] = {
                (recorder, stamp): (hour, slot, value)
                for recorder, stamp, hour, slot, value in db.execute("""
                    SELECT o.recorder,o.stamp,o.hour,o.slot,r.value FROM opportunities o
                    LEFT JOIN readings r ON o.recorder=r.recorder AND o.stamp=r.stamp AND r.rule=?
                """, (rule,))
            }
        print(f"SQL recount: {len(positions['tallest']) // 3} opportunities")
        if args.cases:
            with args.cases.open(encoding="utf-8", newline="") as handle:
                seen = set()
                for row in csv.DictReader(handle, delimiter="\t"):
                    key = row["recorder"], row["file"]
                    assert key not in seen
                    seen.add(key)
                    for rule, joined in positions.items():
                        hour, slot, ms = joined[key]
                        assert (hour, slot) == (row["hour"], int(row["position"]))
                        field = row[f"{rule}_ms"]
                        if field:
                            assert math.isclose(ms, float(field), rel_tol=1e-12)
                        else:
                            assert ms is None
                assert seen == positions["tallest"].keys()
            print(f"All {len(seen)} file positions and both readings match.")

        for rule, threshold in (("tallest", 2), ("tallest", 3), ("strict", 2)):
            summary = {(r, s): (a, b, n, w) for r, s, a, b, n, w in db.execute(ROLLUP, (rule, threshold))}
            total_o = total_l = 0
            for rec in ("2022", "2023", "2024"):
                target = summary[(rec, "Aug-Oct")]
                rest = summary[(rec, "Nov-Jul")]
                opening, later = target[0] - rest[0], target[1] - rest[1]
                print(f"SQL {rule}/{threshold} {rec}: {target[2]}/{rest[2]} hours, "
                      f"{target[3]}/{rest[3]} weeks, delta {opening - later:+.4f} ms")
                if rec != "2022":
                    total_o += opening / 2
                    total_l += later / 2
            print(f"SQL {rule}/{threshold} main: opening {total_o:+.4f}, "
                  f"later {total_l:+.4f}, delta {total_o - total_l:+.4f} ms")


if __name__ == "__main__":
    main()
