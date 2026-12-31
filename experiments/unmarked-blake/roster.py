"""Rebuild the two disjoint file lists from the archived duration screen and project ledgers."""
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
OLD = E/"neither-day"
HEADER = "pair date panel target witness file_a file_b delta listed header_a header_b"


def read(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="ascii") as f:
        return list(csv.DictReader(f))


def time(stamp):
    return datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def build():
    old = {(r["A"], r["B"]) for r in read(E/"ble-label-coverage/coverage.csv")}
    known = {row["recording"] for unit in ["BLE2018-384", "BLE2019-705"]
             for row in read(E/f"whale-minutes/recordings/{unit}.csv.gz")}
    previous = {r["view"]: r for r in read(OLD/"audio.csv")}
    dates = set()
    fresh = {}
    for row in read(HERE/"coverage.csv"):
        a, b = row["a"], row["b"]
        assert (a, b) not in old
        if int(row["samples_a"]) < 180*16000 or int(row["samples_b"]) < 516*16000:
            continue
        if not (a in known or b in known):
            if a[:8] in dates:
                continue
            dates.add(a[:8])
        fresh[a, b] = row
    for label, table in [("F", fresh), ("R", old)]:
        for i, (a, b) in enumerate(sorted(table), 1):
            ta = time(a)-timedelta(seconds=51)
            tb = time(b)
            delta = int((ta-tb).total_seconds())
            assert 310 <= delta <= 350
            assert ta.date() == (ta+timedelta(seconds=180)).date()
            assert ta.date() == (tb+timedelta(seconds=325)).date() == (tb+timedelta(seconds=516)).date()
            pair = f"{label}{i:03}"
            if label == "R":
                x, y = (previous[f"{k}{i:03}"]["header"] for k in "TS")
            else:
                x, y = fresh[a,b]["header_a"], fresh[a,b]["header_b"]
            tag = "".join(s for s,t in zip("AB",(a,b)) if t in known) or "none"
            yield [pair, str(ta.date()), label, pair+"A", pair+"B", "AMAR384."+a+".flac",
                   "AMAR705."+b+".flac", delta, tag, x, y]


def validate():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        expected, key = line.split()
        data = (E/key).read_bytes()
        if not key.endswith(".gz"):
            data = data.replace(b"\r\n", b"\n")
        assert sha256(data).hexdigest() == expected, key
    rows = read(HERE/"views.csv")
    assert [list(r.values()) for r in rows] == [list(map(str, row)) for row in build()]
    assert len(rows) == len({r["file_a"] for r in rows}) == len({r["file_b"] for r in rows})
    return rows


if __name__ == "__main__":
    print("File pairs verified", len(validate()))
