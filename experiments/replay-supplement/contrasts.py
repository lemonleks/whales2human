"""Verify retained text against #5069 and regenerate every changed line."""

import argparse
import csv
import difflib
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
parent = here.parent / "s19a-replay-audit"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("out", type=Path, help="new output directory")
args = parser.parse_args()
with (parent / "outputs.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
pins = {r["id"] + "-" + r["version"] + ".txt": r["sha256"] for r in rows}
if len(pins) != 44 or len({r["id"] for r in rows}) != 16:
    raise ValueError("unexpected parent manifest")
available = {
    name: h
    for h, name in (
        s.split() for s in (parent / "availability.sha256").read_text().splitlines()
    )
}
pairs = list(map(json.loads, (here / "captures.jsonl").read_text().splitlines()))
data = dict(pairs)
if len(pairs) != 47 or len(data) != 47:
    raise ValueError("missing or repeated capture")
data["expanded-11.txt"] = data["11-original.txt"]
for v in ["early", "expanded"]:
    data[v + "-dev.txt"] = data[v + "-11.txt"]
if data.keys() != pins.keys() | available.keys():
    raise ValueError("unexpected files")
for name, h in (pins | available).items():
    if hashlib.sha256(data[name].encode()).hexdigest() != h:
        raise ValueError(name)
focus = {11, 17, 24, 33, 88, 111, 127, 128, 129, 130, 132, 134, 135}


def diff(a, b):
    return "".join(
        difflib.unified_diff(
            data[a].splitlines(True), data[b].splitlines(True), a, b, n=0
        )
    )


changes = {}
for r in rows:
    i, v = r["id"], r["version"]
    if v == "original":
        continue
    key = i + "-" + v
    changes[key] = diff(i + "-original.txt", key + ".txt")
selected = [k for k in changes if int(k.split("-")[0]) in focus]
if len(changes) != 28 or len(selected) != 22 or not all(changes.values()):
    raise ValueError("missing comparison")
for i in [6, 11]:
    changes["coverage-" + str(i)] = diff(f"early-{i}.txt", f"expanded-{i}.txt")
args.out.mkdir(parents=True, exist_ok=False)
for key, body in changes.items():
    (args.out / (key + ".diff")).write_bytes(body.encode())
print(
    "44 screen captures, 28 contrasts including 22 for 13 IDs, 2 separate coverage contrasts"
)
