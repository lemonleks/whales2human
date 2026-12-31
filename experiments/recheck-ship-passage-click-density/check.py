"""Independently recount the T-2706 passage-density audit with SQLite and fractions."""

from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from math import log
from random import Random
import sqlite3
import subprocess


def get_db():
    pin = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
    blob = subprocess.check_output(["git", "show", f"{pin}:experiments/ship-passes/results/quiet.csv"])
    assert sha256(blob).hexdigest() == "321dd597931a8d8b8ba85d38cd73318f106a9e1c1f7c696ddb45ce31d9022fb4"
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE marks (
            recording TEXT, clock TEXT, window TEXT,
            o INT, e INT, c INT, k INT,
            PRIMARY KEY (recording, clock, window)
        );
        CREATE VIEW complete AS
            SELECT recording, clock, CAST((julianday(substr(clock, 1, 10))
                        - julianday('1970-01-01')) / 7 AS INTEGER) AS week
            FROM marks WHERE window != '+45 to +105'
            GROUP BY recording, clock HAVING count(*) = 3;
        CREATE VIEW eligible AS
            SELECT marks.*, complete.week
            FROM marks JOIN complete USING (recording, clock);
    """)
    data = csv.DictReader(StringIO(blob.decode("utf-8")))
    numeric = ("pieces_observed", "pieces_expected", "clicks_observed", "clicks_expected")
    for row in data:
        counts = [Decimal(row[field]).scaleb(4) for field in numeric]
        assert all(count.is_finite() and count >= 0 and count == int(count) for count in counts)
        assert max(counts[:2]) <= 10000
        assert row["recording"] in ("N-2015", "S-2015", "W-2015", "S-2016")
        assert row["minutes"] in ("-45 to -15", "-15 to +15", "+15 to +45", "+45 to +105")
        db.execute("INSERT INTO marks VALUES (?,?,?,?,?,?,?)",
                   (row["recording"], row["closest_approach"], row["minutes"], *map(int, counts)))
    return db


def reductions(rows):
    # Normalized density ratio is computed exactly before taking a single logarithm.
    excess = Fraction(rows[1][1] - rows[1][2], rows[1][0] * 10000)

    def rate(row):
        _, o, e, c, k = row
        return Fraction(c * e, k * o) if o and e and c and k else None

    pre, center, post = map(rate, rows)
    density = None if None in (pre, center, post) else log(center ** 2 / (pre * post)) / 2
    return float(excess), density


def totals(db, where="1", args=()):
    rows = dict((window, (n, o, e, c, k)) for window, n, o, e, c, k in db.execute(
        f"SELECT window, count(*), sum(o), sum(e), sum(c), sum(k) "
        f"FROM eligible WHERE {where} GROUP BY window", args))
    return [rows.get(window, (0, 0, 0, 0, 0)) for window in
            ("-45 to -15", "-15 to +15", "+15 to +45", "+45 to +105")]


def display(value):
    return "undefined" if value is None else f"{value:+.6f}"


def percentile(sorted_values, percent):
    index, remainder = divmod((len(sorted_values) - 1) * percent, 1000)
    return (sorted_values[index] if remainder == 0 else
            ((1000 - remainder) * sorted_values[index] +
             remainder * sorted_values[index + 1]) / 1000)


def run():
    db = get_db()
    for recording, clock, n in db.execute("""
        SELECT recording, clock, count(*) FROM marks
        WHERE NOT EXISTS (SELECT 1 FROM complete
            WHERE complete.recording = marks.recording AND complete.clock = marks.clock)
        GROUP BY recording, clock ORDER BY recording, clock
    """):
        print(f"INDEPENDENT PRIMARY OMISSION {recording} {clock} rows={n}")
    for recording, clock in db.execute("""
        SELECT recording, clock FROM complete WHERE NOT EXISTS (
            SELECT 1 FROM marks WHERE marks.recording = complete.recording
            AND marks.clock = complete.clock AND window = '+45 to +105'
        ) ORDER BY recording, clock
    """):
        print(f"INDEPENDENT LATER OMISSION {recording} {clock}")
    weeks = list(db.execute("SELECT week, count(*) FROM complete GROUP BY week ORDER BY week"))
    aggregate = totals(db)
    print(f"INDEPENDENT COHORT passages={aggregate[1][0]} weeks={len(weeks)} later={aggregate[3][0]}")
    print("INDEPENDENT WEEKS", " ".join(f"{week}={count}" for week, count in weeks))
    for index, row in enumerate(aggregate, 1):
        print(f"INDEPENDENT WINDOW {index} n={row[0]} sums/10000={' '.join(map(str, row[1:]))}")
    main_occupancy, main_density = reductions(aggregate[:3])
    print(f"INDEPENDENT POINT occupancy={display(main_occupancy)} density={display(main_density)}")

    checks = [(f"site {site}", "substr(recording, 1, 1) != ?", site) for site in "NSW"]
    largest = max(count for _, count in weeks)
    checks += [(f"week {week}", "week != ?", week) for week, count in weeks if count == largest]
    for label, condition, value in checks:
        rows = totals(db, condition, (value,))
        occupancy, density = reductions(rows[:3])
        print(f"INDEPENDENT OMIT {label} n={rows[1][0]} occupancy={display(occupancy)} "
              f"density={display(density)}")

    by_week = [totals(db, "week = ?", (week,))[:3] for week, _ in weeks]
    generator = Random(270659)
    occupancy_draws, density_draws = [], []
    for _ in range(10000):
        multiplicities = Counter(generator.randrange(len(weeks)) for _ in weeks)
        draw = [[sum(by_week[w][row][col] * count for w, count in multiplicities.items())
                 for col in range(5)] for row in range(3)]
        occupancy, density = reductions(draw)
        occupancy_draws.append(occupancy)
        if density is not None:
            density_draws.append(density)
    for name, values in (("occupancy", occupancy_draws), ("density", density_draws)):
        values.sort()
        limits = (" to ".join(display(percentile(values, p)) for p in (25, 975))
                  if values else "undefined")
        print(f"INDEPENDENT INTERVAL {name} [{limits}] undefined={10000 - len(values)}")


if __name__ == "__main__":
    run()
