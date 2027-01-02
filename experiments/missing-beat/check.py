"""Reconstruct both screens and every gap in SQL, independently of score.py."""

import sys
from pathlib import Path

import duckdb
import numpy as np

data = Path(sys.argv[1])
tables = Path(__file__).resolve().parents[1] / "whale-minutes"
db = duckdb.connect()
db.execute("SET threads=4")
db.execute(
    "CREATE TABLE reported AS SELECT * FROM read_csv_auto(?)", [str(data / "cases.csv")]
)

# Rebuild site-specific exclusions from the two manifests in SQL.
db.execute(
    """
    CREATE TEMP TABLE reserved AS
    SELECT 'BLE' site, left(split_part(parse_filename(path), '.', 2), 8) AS day
    FROM read_csv_auto(?) WHERE split='held' AND site='BLE' AND dep=3
    UNION
    SELECT 'NEC', left(split_part(parse_filename(path), '.', 2), 8)
    FROM read_csv_auto(?) WHERE split='held'
""",
    [
        str(tables.parent / "adeon-coupling-files.csv"),
        str(data / "aeon-coupling-files.csv"),
    ],
)

for name in ["BLE2018-384", "2022", "2023", "2024"]:
    for table in ["days", "recordings", "slow", "whales"]:
        path = (
            tables / "days.csv"
            if table == "days"
            else tables / table / (name + ".csv.gz")
        )
        db.read_csv(str(path)).create_view(table, replace=True)
    db.read_parquet(str(data / (name + ".parquet"))).create_view("raw", replace=True)
    db.execute(
        """
        CREATE OR REPLACE TEMP TABLE marks AS
        SELECT recording, whale, cast(second::double * 16000 AS BIGINT) t,
               cast(raw.bearing::double * 10 AS INTEGER) az
        FROM raw JOIN whales USING (recording, whale)
        JOIN recordings USING (recording)
        WHERE NOT echo AND raw.bearing IS NOT NULL AND second IS NOT NULL
          AND recording NOT IN (SELECT recording FROM slow)
          AND left(recording, 8) IN (
              SELECT day::varchar FROM days WHERE kind='sperm' AND recorder=?)
          AND left(recording, 8) NOT IN (SELECT day FROM reserved WHERE site=?)
          AND fit >= 70 AND steady >= 60 AND uneven >= 0.5 AND uneven < 10
        QUALIFY count(DISTINCT whale) OVER (PARTITION BY recording) >= 2
    """,
        [name, "BLE" if name == "BLE2018-384" else "NEC"],
    )
    # Use decimal sample units and a binned temporal join. A mark in the
    # two seconds on either side can be in this bin or a neighbouring bin.
    db.execute("""
        CREATE OR REPLACE TEMP TABLE counted AS
        WITH seq AS (
            SELECT recording, whale focal, az, t b, lead(t) OVER w AS c,
                   t-lag(t) OVER w AS x, lead(t,2) OVER w-lead(t) OVER w AS y
            FROM marks WINDOW w AS (PARTITION BY recording, whale ORDER BY t)
        ), windows AS (
            SELECT *, (b+c)/2 AS h,
                CASE WHEN c-b BETWEEN 0.90*(x+y) AND 1.10*(x+y) THEN 'double'
                     WHEN c-b BETWEEN 0.45*(x+y) AND 0.55*(x+y) THEN 'ordinary'
                END kind
            FROM seq WHERE x BETWEEN 5600 AND 16000 AND y BETWEEN 5600 AND 16000
             AND x <= 1.1*y AND y <= 1.1*x
        ), bins AS (
            SELECT *, floor(h/32000)::BIGINT + unnest([-1,0,1]) bucket
            FROM windows WHERE kind IS NOT NULL
        ), tracks AS (
            SELECT w.recording, focal, b, c, kind, whale, degrees,
                bool_or(abs(t-h+1600)<=320) l, bool_or(abs(t-h)<=320) mid,
                bool_or(abs(t-h-1600)<=320) r
            FROM bins w JOIN marks p ON w.recording=p.recording AND bucket=t//32000
            CROSS JOIN (VALUES (20),(40)) AS limits(degrees)
            WHERE focal<>whale AND abs(t-h)<=32000
              AND abs(w.az-p.az) BETWEEN 10*degrees AND 3600-10*degrees
            GROUP BY ALL HAVING min(t-h)<=-2400 AND max(t-h)>=2400
        )
        SELECT recording, focal, b, c, kind, degrees, max(l)::INT l, max(mid)::INT mid,
               max(r)::INT r FROM tracks GROUP BY ALL
    """)
    db.execute(
        """
        CREATE OR REPLACE TEMP TABLE expected AS
        SELECT * EXCLUDE(site, recorder) FROM reported WHERE recorder=?
    """,
        [name],
    )
    for a, b in [("counted", "expected"), ("expected", "counted")]:
        diff = db.execute(
            f"SELECT * FROM {a} EXCEPT ALL SELECT * FROM {b} LIMIT 1"
        ).fetchall()
        if diff:
            raise ValueError((name, a, diff))
    print(
        name, db.execute("SELECT count(*) FROM counted").fetchall()[0][0], "rows agree"
    )
    print(
        db.execute("""
        SELECT count(DISTINCT recording), count(*), sum(l), sum(mid), sum(r)
        FROM counted WHERE kind='double' AND degrees=20
    """).fetchall()[0],
        "double files, gaps, left, centre, right",
    )

# Rebuild the primary intervals from case rows using calendar formatting
# rather than the scorer's date grouping and ISO calendar tuples.

for site in ("BLE", "NEC"):
    weekly = db.execute(
        """
        SELECT strftime(strptime(left(recording,8), '%Y%m%d'), '%G-W%V') week_id,
               count(*) FILTER (kind='double') n,
               sum(mid - (l+r)/2) FILTER (kind='double') gain
        FROM reported WHERE site=? AND degrees=20 GROUP BY 1 ORDER BY 1
    """,
        [site],
    ).fetchall()
    n, gain = np.array([(size, value or 0) for _, size, value in weekly]).T
    draws = np.random.default_rng(672).choice(len(n), (10000, len(n)))
    means = 100 * gain[draws].sum(axis=1) / n[draws].sum(axis=1)
    print(site, "95% limits", np.quantile(means, [0.025, 0.975]).round(4))

# Post-score audit for duplicate lists within or between the two panels.
db.read_parquet(
    [str(data / (r + ".parquet")) for r in ("BLE2018-384", "2022", "2023", "2024")],
    filename=True,
).create_view("all_marks")
print(
    db.execute("""
    WITH sequences AS (
        SELECT filename, recording, list(second ORDER BY second) times
        FROM all_marks WHERE whale>=0 AND NOT echo
          AND NOT EXISTS (
              SELECT 1 FROM reserved
              WHERE day=left(recording,8)
                AND site=if(filename LIKE '%BLE2018-384.parquet','BLE','NEC')
          )
        GROUP BY 1,2 HAVING count(*)>=4
    )
    SELECT count(*), count(DISTINCT times) FROM sequences
""").fetchall()[0],
    "lists with at least four assigned marks, distinct lists",
)
