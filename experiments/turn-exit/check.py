"""Independent SQL recount of the headline counts, then boundary tests."""
import csv
import hashlib
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent


def recount(data):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE c(id INTEGER PRIMARY KEY, tag, role, t, finish, fifth)")
    db.execute("CREATE TABLE w(id INTEGER PRIMARY KEY, away)")
    source = data / "S01/sperm-whale-dialogues.csv"
    run_path(str(HERE.parent / "check_inputs.py"))["verify"]("S01/" + source.name, source)
    with source.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t = float(r["TsTo"])
            gaps = [float(r["ICI%d" % k]) for k in range(1, int(r["nClicks"]))]
            db.execute("INSERT INTO c VALUES(?,?,?,?,?,?)", (i, r["REC"][:6], int(r["Whale"]),
                       t, t + sum(gaps), round(t + sum(gaps[:4]), 6)))
    with (HERE.parent / "dive-events.csv").open(newline="") as f:
        db.executemany("INSERT INTO w VALUES(?,?)", ((int(r["dialogue_row"]), int(r["away"]))
                       for r in csv.DictReader(f)))
    db.executescript("""
        CREATE VIEW x AS SELECT c.*, away, round(fifth-t,6)<0.5 AS fast,
            EXISTS(SELECT 1 FROM c b WHERE b.tag=c.tag AND b.role<>1
                   AND b.t>=c.t-10 AND b.t<c.t) AS h,
            EXISTS(SELECT 1 FROM c b WHERE b.tag=c.tag AND b.role<>1
                   AND b.t>c.fifth AND b.t<=c.fifth+10) AS y
        FROM c JOIN w USING(id);
    """)
    totals = db.execute("""SELECT count(*),sum(h=y),sum((h AND NOT fast)=y),
        sum(fast AND away AND y),sum(fast AND away) FROM x""").fetchone()
    assert totals == (45, 28, 27, 7, 19), totals
    chains = db.execute("""SELECT a.id,b.id,c.id FROM x a
        JOIN c b ON a.tag=b.tag AND b.role<>1 AND b.t>=a.finish+0.15
        JOIN c ON a.tag=c.tag AND c.role=1 AND c.t>=b.finish+0.15
        WHERE a.away AND a.fast AND c.finish<=a.fifth+10 ORDER BY a.id""").fetchall()
    assert chains == [(1885, 1888, 1889), (2303, 2305, 2307),
                      (3130, 3132, 3133), (3290, 3292, 3293)], chains
    direct = [a for a, b, c in chains if db.execute("""SELECT count(*) FROM x
        JOIN c d ON d.tag=x.tag AND d.t>x.t WHERE x.id=? AND d.t<
        (SELECT t FROM c WHERE id=?)""", (a, c)).fetchone()[0] == 1]
    assert not direct, direct
    print("Independent SQL: n, history, closing, B on fast-away, fast-away", totals)
    print("Raw ABA and consecutive subset:", chains, direct)


def labels(data):
    """Post-score challenge: different annotation, same animals and seconds."""
    verify = run_path(str(HERE.parent / "check_inputs.py"))["verify"]
    key = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    verify(key, data / key)

    def rows(path):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            return dict(enumerate(csv.DictReader(stream), 2))

    original = rows(data / "S01/sperm-whale-dialogues.csv")
    other = rows(data / key)
    marks = HERE.parents[1] / "tools/shared-clicks.csv"
    digest = hashlib.sha256(marks.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2":
        raise ValueError("Check the shared-clicks.csv version against the plan revision")
    shared = {int(r[k]) for r in rows(marks).values()
              if r["table"] == "S19A" for k in ("line", "other_line")}
    tol = Decimal("0.002")
    for lines in ((2107, 2109, 2111, 2112, 2113, 2115), (2393, 2395, 2397, 2398, 2399, 2400)):
        times = []
        for i in lines:
            a = original[i]
            t = Decimal(a["TsTo"])
            if i != lines[3]:
                times.append(t)
            matches = [j for j, b in other.items() if b["REC"][:6] == a["REC"][:6]
                       and abs(Decimal(b["TsTo"]) - t) <= tol]
            if len(matches) != 1:
                print(i, "unresolved", matches)
                continue
            j, = matches
            b = other[j]
            gaps = [f"ICI{k}" for k in range(1, 5)]
            same = (int(b["nClicks"]) == int(a["nClicks"]) == 5 and
                    all(Decimal(b[g]) >= Decimal(".015") and
                        abs(Decimal(a[g])-Decimal(b[g])) <= tol for g in gaps))
            print(i, j, "shape", same, "label", Decimal(b["Focal"]) == (a["Whale"] == "1"),
                  "shared", j in shared)
        print("B intervals (s)", *(y-x for x, y in zip(times, times[1:])))


def boundaries():
    scorer = run_path(str(HERE / "score.py"))
    call, predict, starts = (scorer[k] for k in ("Call", "predict", "starts"))
    a = call(1, "tag", 1, 10000000, 10600000, 10400000, False)
    b = call(2, "tag", 2, 0, 400000, None, False)
    now = b._replace(start=a.fifth, end=a.fifth + 400000)
    edge = b._replace(start=a.fifth + 10000000, end=a.fifth + 10400000)
    assert predict(a, [b]) == predict(a, [b, now, edge]) == (True, False)
    assert predict(a._replace(fifth=10500000), [b]) == (True, True)
    assert predict(a, [now, edge]) == (False, False)
    assert starts(a, [now, edge, edge._replace(start=edge.start+1)]) == [edge]
    hit = b._replace(start=a.end+150000, end=a.end+450000)
    assert next(scorer["chains"](a, [a, hit], set())) == [(a, hit)]
    assert not next(scorer["chains"](a, [a, hit], {2}))
    print("Cutoffs, agreement, disagreement, exclusions and future edits passed.")


if __name__ == "__main__":
    recount(Path(sys.argv[1]))
    boundaries()
    labels(Path(sys.argv[1]))
