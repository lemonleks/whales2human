"""Recount the historical ledger. Does not execute any screened command."""

import csv
from collections import Counter
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


files = read("screen.csv")
runs = read("attempts.csv")
assert [int(r["id"]) for r in files] == list(range(1128))
assert all(r["syntax"] == "ok" for r in files)
assert {r["id"] for r in runs} == {r["id"] for r in files if r["status"] != "skip"}
assert len(runs) == 2100
for r in runs:
    if r["status"] == "opened":
        assert r["rc"] == "0" and r["opened"] == "1"
for group in ["7432", "c311"]:
    rows = [r for r in files if r["root"] == group]
    print(group, len(rows), sorted(Counter(r["status"] for r in rows).items()))
    print(
        "skips",
        sorted(Counter(r["reason"] for r in rows if r["status"] == "skip").items()),
    )
for v in ["both", "clicks", "exact"]:
    t = Counter(r[v] for r in files if r["status"] == "opened")
    print(
        v,
        "same",
        t["same"],
        "different",
        t["different"],
        "unpaired",
        sum(t.values()) - t["same"] - t["different"],
    )
print("attempts", len(runs), "files attempted", len({r["id"] for r in runs}))
