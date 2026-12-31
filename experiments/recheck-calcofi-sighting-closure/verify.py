"""Rebuild the matched windows and counts with SQLite, independent of check.py."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from pathlib import Path
import sqlite3


EVENTS = "CalCOFI_visual_survey_metadata_2005-2025.csv"
EFFORT = "CalCOFI_cetacean_effort_segments_2004-2025.csv"
EPOCH = datetime(1970, 1, 1)


def ticks(text):
    try:
        value = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    delta = value - EPOCH
    return (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds


def load_tables(db, root):
    db.executescript("""
        CREATE TABLE event (cruise, day, sight, code, t, on_effort);
        CREATE TABLE effort (line, a, b, cruise);
    """)
    with (root / EVENTS).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            code = row["Event Code"].strip().upper()
            cruise = row["Cruise"].strip()
            sight = row["Sighting No."].strip()
            if code not in ("SB", "SB/SE", "SE", "P") or not cruise or (code != "P" and not sight):
                continue
            t = ticks(row["Date/Time (local)"])
            if t is not None:
                db.execute("INSERT INTO event VALUES (?, ?, ?, ?, ?, ?)",
                           (cruise, t // 86400000000, sight, code, t, row["Effort (on/off)"].strip().upper() == "ON"))
    with (root / EFFORT).open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            a = ticks(row["StartDateTimeLocal"])
            b = ticks(row["EndDateTimeLocal"])
            release = row["Cruise"].strip()
            if a is not None and b is not None and b > a and release:
                db.execute("INSERT INTO effort VALUES (?, ?, ?, ?)", (line, a, b, release))
    db.executescript("""
        CREATE INDEX incoming ON event(cruise, day, sight, code);
        CREATE TABLE focal AS
        SELECT cruise, day, sight, MAX(CASE WHEN code='SE' THEN t END)/60000000*60000000 AS m
        FROM event WHERE code <> 'P'
        GROUP BY cruise, day, sight
        HAVING COUNT(DISTINCT CASE WHEN code='SB' THEN t END)=1
           AND COUNT(DISTINCT CASE WHEN code='SE' THEN t END)=1
           AND MAX(code='SB/SE')=0
           AND MAX(CASE WHEN code='SE' THEN t END)>MAX(CASE WHEN code='SB' THEN t END);
        CREATE TABLE anchors AS
        WITH singleton AS (
            SELECT cruise, day, m, MIN(sight) AS sight
            FROM focal GROUP BY cruise, day, m HAVING COUNT(*)=1
        ), all_anchors AS (
            SELECT cruise, day, m, sight FROM singleton UNION ALL
            SELECT DISTINCT cruise, day, t/60000000*60000000, NULL FROM event WHERE code='P' AND on_effort
        )
        SELECT q.*, MIN(e.line) AS line, MIN(e.cruise) AS release
        FROM all_anchors q JOIN effort e ON e.a<=q.m-300000000 AND e.b>=q.m+360000000
        WHERE (q.m-300000000)/86400000000=q.day AND (q.m+359999999)/86400000000=q.day
        GROUP BY q.cruise, q.day, q.m, q.sight HAVING COUNT(*)=1;
        CREATE INDEX matching ON anchors(cruise, day, line, sight);
        CREATE TABLE first_marks AS
        SELECT cruise, day, sight, MIN(t) AS t
        FROM event WHERE code IN ('SB','SB/SE')
        GROUP BY cruise, day, sight HAVING COUNT(DISTINCT t)=1;
        CREATE INDEX by_time ON first_marks(cruise, day, t);
    """)


def select_and_score(db):
    occupied = defaultdict(set)
    matched = {}
    query = """SELECT a.cruise, a.day, a.sight, a.m, a.line, a.release, p.m
               FROM anchors a JOIN anchors p USING(cruise,day,line)
               WHERE a.sight IS NOT NULL AND p.sight IS NULL AND ABS(p.m-a.m)>=660000000
               ORDER BY a.m, a.cruise, a.sight, ABS(p.m-a.m), p.m"""
    for raw, day, sight, closure, line, release, position in db.execute(query):
        key = (raw, day, sight)
        if key in matched:
            continue
        minutes = {anchor // 60000000 + offset for anchor in (closure, position) for offset in range(-5, 6)}
        watch = occupied[(release, day)]
        if watch.intersection(minutes):
            continue
        watch.update(minutes)
        cells = tuple(db.execute(
            """SELECT EXISTS(SELECT 1 FROM first_marks
                             WHERE cruise=? AND day=? AND sight<>? AND t>=? AND t<?)""",
            (raw, day, sight, anchor + lo, anchor + hi),
        ).fetchone()[0] for anchor in (closure, position) for lo, hi in ((-300000000, 0), (60000000, 360000000)))
        matched[key] = (closure, position, line, release, cells)
    return matched


def compare(matched, path):
    grouped = Counter((entry[3], key[1]) for key, entry in matched.items())
    dates_in_cruise = Counter(cruise for cruise, _ in grouped)
    cell_names = ("closure_before", "closure_after", "position_before", "position_after")
    totals = [0] * 4
    effect = Fraction()
    checked = set()
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = (row["raw_cruise"], ticks(row["date"]) // 86400000000, row["focal_sighting"])
            cells = tuple(int(row[name]) for name in cell_names)
            cruise = row["release_cruise"]
            reconstructed = (ticks(row["closure_minute"]), ticks(row["control_minute"]),
                             int(row["effort_csv_line"]), cruise, cells)
            if key in checked or matched[key] != reconstructed:
                raise ValueError(f"Disagreement in matched case {len(checked) + 1}")
            checked.add(key)
            weight = Fraction(1, len(dates_in_cruise) * dates_in_cruise[cruise] * grouped[(cruise, key[1])])
            a, b, c, d = cells
            difference = b - a - d + c
            if weight != Fraction(row["weight"]) or difference != int(row["difference"]):
                raise ValueError(f"Disagreement in weight or difference at case {len(checked)}")
            effect += weight * difference
            totals = [left + right for left, right in zip(totals, cells)]
    if checked != matched.keys():
        raise ValueError("Different matched-pair denominator")
    print(f"SQLite recount matched all {len(checked)} pairs and weights.")
    print(f"Independent flank totals: {' / '.join(map(str, totals))}; weighted difference {float(effect) * 100:+.3f} pp")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as db:
        load_tables(db, args.inputs)
        compare(select_and_score(db), args.cases)


if __name__ == "__main__":
    main()
