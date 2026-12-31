"""Inventory of annotation rows. No silent windows inferred."""

import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path


def read(name, sha):
    data = (Path(sys.argv[1]) / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


events = read(
    "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
)
dialogs = read(
    "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
)
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["date", "tag", "S19A", "focal", "distinct_REC", "S01"])
for entry in json.loads(Path("cat.json").read_text()):
    file = entry["filename"]
    tag = "sw" + file[5:9]
    date = datetime.datetime.strptime(file[2:8], "%y_%j").date()
    r = [x for x in events if x["Tag"] == tag]
    d = [x for x in dialogs if x["REC"].startswith(tag)]
    assert r and all(x["TsTo"] and int(x["nClicks"]) > 0 for x in r)
    writer.writerow(
        [
            date,
            tag,
            len(r),
            sum(x["Focal"] == "1.0" for x in r),
            len(set(x["REC"] for x in r)),
            len(d),
        ]
    )
