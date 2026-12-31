"""Independent S1645E tally using SQLite joins and exact fractions."""

import csv
import hashlib
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

PIN = "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18"


def input_table(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S1645E input checksum mismatch")
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE raw (i INTEGER, day TEXT, t INTEGER, e INTEGER, id TEXT,
                          a INTEGER, b INTEGER, adults INTEGER, state TEXT, y INTEGER);
        CREATE VIEW valid AS
            SELECT *, day || ':' || id || ':' || a || ':' || b AS source
            FROM raw
            WHERE date(t, 'unixepoch') = day AND t % 300 = 0 AND e - t = 300
              AND length(trim(id)) > 0 AND min(e, b) > max(t, a);
        CREATE VIEW single AS SELECT * FROM valid
            WHERE (day, t) IN
            (SELECT day, t FROM raw GROUP BY day, t HAVING count(*) = 1);
    """)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for i, r in enumerate(csv.DictReader(file), 1):
            fields = [r[k] for k in ("Date", "interval_start", "interval_end", "row_id",
                                     "Date.time.began.f", "Date.time.ended.f",
                                     "Ad", "Behaviour.state", "fluke_ups")]
            db.execute(
                """INSERT INTO raw VALUES (?, ?, unixepoch(?), unixepoch(?), ?,
                   unixepoch(?), unixepoch(?), ?, ?, ?)""",
                (i, *fields[:6], int(fields[6]) if fields[6].isascii() and fields[6].isdecimal() else None,
                 fields[7], int(fields[8]) if fields[8].isascii() and fields[8].isdecimal() else None))
    return db


def recount_keys(db):
    groups = db.execute("""
        SELECT count(DISTINCT t), min(y), max(y), count(y), count(*)
        FROM valid GROUP BY source HAVING count(DISTINCT t) > 1 AND max(y) > 0
    """).fetchall()
    discordant = [g for g in groups if g[1] != g[2]]
    uniform = [g for g in groups if g[1] == g[2] and g[3] == g[4]]
    print(f"Verified {len(groups)} positive multi-bin keys: {len(uniform)} uniform,"
          f" {len(discordant)} discordant, {len(groups) - len(uniform) - len(discordant)} unresolved")
    print(f"Verified uniform key/bin combinations: {sum(g[0] for g in uniform)}")


def recount_pairs(db):
    db.executescript("""
        CREATE TEMP TABLE pairs AS
        SELECT l.i, l.day, l.t, l.source AS left_source, r.source AS right_source,
               l.y, l.state, CASE WHEN l.adults < 4 THEN 0 WHEN l.adults < 8 THEN 1 ELSE 2 END AS band,
               l.y = r.y AS repeated, l.source = r.source AS same
        FROM single l JOIN single r ON l.day = r.day AND r.t = l.t + 300
        WHERE l.adults >= 2 AND trim(l.state) NOT IN ('NA','') AND l.y > 0 AND r.y IS NOT NULL
          AND (l.source = r.source OR l.b <= r.a);
    """)
    options = db.execute("""
        SELECT l.day, l.i, r.i, l.repeated, r.repeated, l.t, r.t,
               l.left_source, l.right_source, r.left_source, r.right_source
        FROM pairs l JOIN pairs r ON r.day = l.day AND r.y = l.y AND r.state = l.state AND r.band = l.band
        WHERE l.same AND NOT r.same
          AND abs(r.t - l.t) <= 5400 AND abs(r.t - l.t) NOT IN (0, 300)
        ORDER BY l.day, l.t, abs(r.t - l.t), r.t, r.i
    """)
    used_treated, used_controls = set(), set()
    weight = Counter()
    tally = Counter()
    exposed_matches, control_matches = 0, 0
    for day, left, right, exposed, control, *_ in options:
        if left in used_treated or right in used_controls:
            continue
        used_treated.add(left)
        used_controls.add(right)
        weight[day] += 1
        tally[day] += exposed - control
        exposed_matches += exposed
        control_matches += control
    for same, total, repeat in db.execute("SELECT same, count(*), sum(repeated) FROM pairs GROUP BY same"):
        print(f"Verified {'same' if same else 'distinct'} raw exact repetition: {repeat}/{total}")
    count = len(used_treated)
    print(f"Verified matched exact repetition: {exposed_matches}/{count} vs {control_matches}/{count} on {len(weight)} dates")
    if weight:
        fractions = {day: Fraction(tally[day], weight[day]) for day in weight}
        value = sum(fractions.values()) / len(fractions)
        print(f"Verified equal-date repetition contrast {float(value):+.6f}")
        if len(fractions) > 1:
            omissions = [(sum(fractions.values()) - x) / (len(fractions) - 1) for x in fractions.values()]
            print(f"Verified date omission range {float(min(omissions)):+.6f} to {float(max(omissions)):+.6f}")


def recount_eligibility(db):
    rows = db.execute("""
        WITH bins AS (SELECT DISTINCT day, t FROM raw)
        SELECT c.y > 0, count(*), count(w.t), count(n.i), count(n.y),
               sum(n.y IS NOT NULL AND p.source != c.source AND p.source != n.source AND c.source != n.source
                   AND p.b <= c.a AND max(p.b, c.b) <= c.t + 300 AND n.a >= c.t + 300)
        FROM single p JOIN single c ON c.day = p.day AND c.t = p.t + 300
        LEFT JOIN bins w ON w.day = c.day AND w.t = c.t + 300
        LEFT JOIN single n ON n.day = c.day AND n.t = c.t + 300
        WHERE p.adults >= 2 AND c.adults >= 2 AND p.state NOT IN ('', 'NA')
              AND c.state NOT IN ('', 'NA') AND p.y = 0 AND c.y IS NOT NULL
        GROUP BY c.y > 0
    """)
    for onset, count, next_calendar, next_singleton, next_count, compatible in rows:
        label = "onset" if onset else "non-onset"
        print(f"Verified {label}: {count} anchors; next calendar {next_calendar};"
              f" singleton {next_singleton}; valid count {next_count}; timing compatible {compatible or 0}")


with input_table(Path(sys.argv[1])) as connection:
    recount_keys(connection)
    recount_pairs(connection)
    recount_eligibility(connection)
