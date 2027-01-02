"""Read the published archive extract or pipe a fresh one on stdin."""

import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

p = Path(__file__).parent
q = Path(sys.argv[1]) if len(sys.argv) > 1 else p
data = defaultdict(dict)
for i, path, h, x in map(
    json.loads, sys.stdin if len(sys.argv) > 1 else (p / "ledger.jsonl").open()
):
    assert len(h) == 64 and path not in data[i]
    data[i][path] = x
assert set(data) == set(range(5, 22))


def only(i):
    (x,) = data[i].values()
    return x


assert sum(v[0] for v in data[5]["fifth/cases.csv.gz"].values()) == 3560
assert len(data[7]) == 38 and sum(v["p0"][0] for v in data[7].values()) == 22394
for m in csv.DictReader((q / "models.tsv").open(), delimiter="\t"):
    v = data[7][m["source"]]
    assert v["p0"][0] == int(m["N"]) and abs(v["g21"][2] - float(m["M2_M1"])) < 1e-8
assert (
    len(data[8]) == 26
    and sum(v[0][0] for k, v in data[8].items() if "matched" in k) == 5725
)
assert all(len(v) == 200 for k, v in data[8].items() if "substitution" in k)
assert len(only(9)) == 14 and len(only(10)) == 55
assert len(only(12)) == 475 and sum(map(len, only(12).values())) == 5735
assert sum(data[13]["audit/timing.csv"].values()) == 58
assert sum(only(21).values()) == 2149
for name, n in zip(["predictions", "deletions", "scores"], [278, 463, 16]):
    assert len(data[20]["fourth/" + name + ".csv"]) == n + 1
for path, rows in data[11].items():
    print(path, sum(v[0] * v[2] for v in rows.values()))
for k, v in data[8].items():
    if "matched" in k:
        print(
            k,
            v[2][0],
            v[2][2],
            statistics.mean(data[8][k.replace("matched", "substitution")]),
        )
reports = {k: v for k, v in data[19].items() if k.endswith(".out.gz")}
assert len(reports) == 39
assert len(reports["fifth/1047first.out.gz"]) == 832
assert len(reports["fifth/350retry.out.gz"]) == 2584
assert all("[middle omitted]" not in v for v in reports.values())
print("archive records", sum(map(len, data.values())))
