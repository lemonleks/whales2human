"""Select one previously studied file per UTC date without loading its samples."""

from pathlib import Path
from collections import Counter
from hashlib import sha256
import csv

ROOT = Path(__file__).resolve().parents[1]

DEPTH = {"AMAR384": 868, "AMAR705": 900, "AMAR509": 790, "AMAR679": 814}


def checked(rel, digest):
    p = ROOT / rel
    assert sha256(p.read_bytes()).hexdigest() == digest
    return p.read_text().splitlines()


def pick():
    used = checked(
        "adeon-listener.sha256",
        "ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5",
    )
    skip = {r.split()[1][8:16] for r in used if "  AMAR" in r}
    files = checked(
        "dive-starts/recordings.csv",
        "a9a69d44b38319fc5532dfd813c3f4357f77772ec9bd398707ddb0f8aafe69af",
    )
    catalog = {r["recording"]: r for r in csv.DictReader(files)}
    names = Counter()
    for path, pin in [
        (
            "adeon/first-pairs.csv",
            "f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb",
        ),
        (
            "adeon/heading-pairs.csv",
            "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
        ),
    ]:
        for r in csv.DictReader(checked(path, pin)):
            name = r["recording"]
            if name[:7] in DEPTH and name[8:16] not in skip and name in catalog:
                names[name] += 1
    dates = set()
    for f in sorted(names, key=lambda f: (f[8:16], -names[f], f)):
        if f[8:16] not in dates:
            dates.add(f[8:16])
            yield f, DEPTH[f[:7]], names[f], catalog[f]["bytes"], catalog[f]["sha256"]


if __name__ == "__main__":
    with Path(__file__).with_name("dates.csv").open("x", newline="") as out:
        csv.writer(out, lineterminator="\n").writerows(
            [("file", "depth", "rows", "size", "sha256"), *pick()]
        )
