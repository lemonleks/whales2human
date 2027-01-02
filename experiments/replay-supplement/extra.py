"""From the corresponding compare tree, collect only sums and one focal gain."""

import csv
import json
from pathlib import Path

out = {}
for mode in ["strict", "output"]:
    for label in ["S19", "S01"]:
        path = f"compare/{label}/{mode}"
        rows = list(csv.DictReader(Path(path + "/cases.csv").read_text().splitlines()))
        (g,) = [
            float(r["g21"])
            for r in rows
            if r["tag"] == "106a" and float(r["t"]) == 10013.6878
        ]
        out[path + "/join"] = [len(rows), sum(float(r["g21"]) for r in rows), g]
print(json.dumps(out))
