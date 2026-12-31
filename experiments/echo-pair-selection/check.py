"""Independent SQL recount from the corrected CSVs. No imports from the scorer."""
import csv
import math
from pathlib import Path
import random
import sqlite3

base = Path(__file__).resolve().parents[1]
db = sqlite3.connect(":memory:")
db.create_function("log_age", 1, lambda x: math.log(float(x)))
db.create_function("finite", 1, lambda x: bool(x) and math.isfinite(float(x)))
for table, path in (("lines", "gulf-mended/after-a-call/listeners.csv"),
                    ("rejects", "after-a-call/looks.csv")):
    with (base / path).open() as f:
        reader = csv.reader(f)
        cols = next(reader)
        db.execute(f"CREATE TABLE {table} ({','.join(cols)})")
        db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for c in cols)})", reader)

db.executescript("""
CREATE VIEW scores AS
SELECT encounter AS e, what, call, round(1000*moment) AS t,
       avg(CASE WHEN delay!='' AND own_ms='' AND finite(next)
           THEN next+.407-.350*strength-.441*last-.050*log_age(age)+.335*abs(before)
           END) AS z
FROM lines WHERE training='0' AND call NOT IN (SELECT call FROM rejects WHERE eye='not')
GROUP BY encounter, what, call, moment;

CREATE TABLE pairs AS
SELECT a.e, 'c' AS label, a.z AS x, b.z AS y FROM scores a JOIN scores b
ON a.e=b.e AND a.call=b.call AND a.what='120 s before' AND b.what='bout'
UNION ALL
SELECT a.e, 'q', a.z, b.z FROM scores a JOIN scores b
ON a.e=b.e AND a.what='quiet' AND b.what='quiet' AND b.t-a.t=180000;

CREATE VIEW per_encounter AS
SELECT e, label, count(y-x) AS n, avg(y-x) AS paired, avg(y)-avg(x) AS marginal
FROM pairs GROUP BY e, label HAVING count(y-x)>0;
""")
parent = db.execute(
    "SELECT count(y-x), avg(y-x) FROM pairs WHERE label='c'").fetchone()
print("Parent n, change", parent)
assert parent[0] == 168 and round(parent[1], 3) == -.196
print("Encounters, call pairs, quiet pairs, call P/M/S, quiet P/M/S")
summary = db.execute("""
SELECT count(*), sum(c.n), sum(q.n),
       sum(c.n*c.paired)/sum(c.n), sum(c.n*c.marginal)/sum(c.n),
       sum(c.n*(c.paired-c.marginal))/sum(c.n),
       sum(c.n*q.paired)/sum(c.n), sum(c.n*q.marginal)/sum(c.n),
       sum(c.n*(q.paired-q.marginal))/sum(c.n)
FROM per_encounter c JOIN per_encounter q ON c.e=q.e
WHERE c.label='c' AND q.label='q'
""").fetchone()
print(summary)
assert summary[:3] == (48, 167, 592)
assert tuple(round(x, 5) for x in summary[3:]) == (
    -.19905, -.21050, .01145, -.04058, -.01388, -.02670)

# Independently join dates by set intersection, including unscored encounters.
dates = {}
for e, lo, hi in db.execute("SELECT encounter,min(moment*1),max(moment*1) FROM lines GROUP BY encounter"):
    dates[int(e)] = set(range(int(lo-1200)//86400, int(hi+1200)//86400+1))
blocks = []
while dates:
    e, span = dates.popitem()
    ids = {e}
    while connected := {i for i, days in dates.items() if days & span}:
        for i in connected:
            span.update(dates.pop(i))
        ids.update(connected)
    blocks.append(ids)

values = {int(e): (n, n*s) for e, n, s in db.execute("""
SELECT c.e, c.n, q.paired-q.marginal FROM per_encounter c JOIN per_encounter q
ON c.e=q.e WHERE c.label='c' AND q.label='q'
""")}
clusters = [tuple(map(sum, zip(*(values[e] for e in b & values.keys()))))
            for b in sorted(blocks, key=min) if b & values.keys()]
rng = random.Random(2886)
samples = []
for _ in range(10000):
    n, value = map(sum, zip(*rng.choices(clusters, k=len(clusters))))
    samples.append(value/n)
samples.sort()
limits = tuple(round(samples[i], 5) for i in (250, 9749))
print("All groups, contributing groups, quiet selection interval", len(blocks), len(clusters), limits)
assert (len(blocks), len(clusters), limits) == (97, 41, (-.11266, .06444))
