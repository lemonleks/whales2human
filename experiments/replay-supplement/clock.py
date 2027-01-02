"""Generate the three clocks from S19A and the repair cuts."""

import csv
import json
import sys
from decimal import Decimal as D
from pathlib import Path


def read(p):
    return list(csv.DictReader(Path(p).read_text(encoding="utf-8-sig").splitlines()))


keys = {
    tuple(r[:2])
    for r in dict(map(json.loads, Path(sys.argv[3]).read_text().splitlines()))[
        "recount4576/sum/motion/join"
    ]
}
raw = read(sys.argv[1])
for r in read(sys.argv[2]):
    i = 0
    row = raw[int(r["line"]) - 2]
    gaps = [D(row[f"ICI{j}"] or 0) for j in range(1, 41)]
    gaps = [g for g in gaps if g >= D(".001")]
    for n in r["clicks"].split()[:-1]:
        i += int(n)
        a = 0.0
        for g in gaps[:i]:
            a += float(g)
        exact = D(row["TsTo"]) + sum(gaps[:i])
        if (row["Tag"][2:], str(round(float(row["TsTo"]) + a, 6))) not in keys:
            continue
        print(
            json.dumps(
                [
                    r["line"],
                    row["Tag"][2:],
                    str(round(float(row["TsTo"]) + a, 6)),
                    str(exact),
                    str(round(exact, 6)),
                ]
            )
        )
