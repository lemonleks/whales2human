"""Read the pinned dialogue tables, with a record of every screening step."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import sys

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "S01": ("S01/sperm-whale-dialogues.csv",
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
             "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
LOCAL = {
    "register": ("tools/encounters.csv",
                 "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21"),
    "pairs": ("tools/coda-pairs.csv",
              "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
    "shared": ("tools/shared-clicks.csv",
               "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"),
    "repairs": ("experiments/s19a-rows/rows.csv",
                "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"),
}
NAMES = {"dialogues": "S01", "S19A": "S19A"}


def read(root, spec, normalized=False):
    name, digest = spec
    raw = (root / name).read_bytes()
    if normalized:
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {name}")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def local(name):
    return read(ROOT, LOCAL[name], True)


@dataclass(frozen=True)
class Row:
    source: str
    line: int
    tag: str
    rec: str
    day: str
    block: str
    start: D
    reason: str
    prefix: tuple
    ends: bool

    @property
    def key(self):
        return self.source, self.line


def register():
    dates = {}
    groups = defaultdict(set)
    for r in local("register"):
        for view in r["views"].split():
            source, suffix = view.split(":", 1)
            if source not in FILES:
                continue
            key = source, "sw" + suffix
            assert key not in dates
            dates[key] = r["date"]
            groups[source].add(r["date"])
    common = sorted(groups["S01"] & groups["S19A"])
    assert len(common) == 13 and groups["S19A"] - set(common) == {"2016-04-12"}
    blocks = {}
    for i, d in enumerate(common):
        if i and (date.fromisoformat(d) - date.fromisoformat(common[i-1])).days <= 3:
            blocks[d] = blocks[common[i-1]]
        else:
            blocks[d] = d
    return dates, blocks


def screen(record, count):
    if count < 5:
        return "short", ()
    gaps = [D(record[f"ICI{k}"] or "NaN") for k in range(1, 5)]
    if not all(g.is_finite() and g >= D(".015") for g in gaps):
        return "gap", ()
    return "kept", tuple(round(g * 1000000) for g in gaps)


def inventory(folder):
    dates, blocks = register()
    rows = []
    for source, spec in FILES.items():
        for i, r in enumerate(read(Path(folder), spec), 2):
            tag = r["Tag"] if source == "S19A" else r["REC"][:6]
            day = dates[source, tag]
            start = D(r["TsTo"])
            assert start.is_finite() and r["REC"]
            if source == "S01" and tag == "sw133a":
                start -= D("7446.3")
            n = int(r["nClicks"])
            reason, prefix = screen(r, n) if day in blocks else ("unshared", ())
            rows.append(Row(source, i, tag, r["REC"], day, blocks.get(day, ""),
                            start, reason, prefix, n == 5))
    return rows


def report(rows):
    print("source tag date block recordings first_s last_s all unshared short gap kept")
    views = defaultdict(list)
    for r in rows:
        views[r.source, r.tag].append(r)
    for (source, tag), view in sorted(views.items()):
        c = Counter(r.reason for r in view)
        print(source, tag, view[0].day, view[0].block or "-",
              len({r.rec for r in view}), min(r.start for r in view),
              max(r.start for r in view), len(view),
              *(c[k] for k in ("unshared", "short", "gap", "kept")))
    for source in FILES:
        c = Counter(r.reason for r in rows if r.source == source)
        print("totals", source, c.total(), sorted(c.items()))


if __name__ == "__main__":
    report(inventory(sys.argv[1]))
