"""Lossless derived table export. Run pack at the historical root, or check/unpack anywhere."""

import csv
import hashlib
import io
import json
import math
import sys
from collections import Counter
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def tables():
    for root in ["rhythm", "compare", "recount4576", "second-pass/model"]:
        for p in sorted(Path(root).rglob("*.csv")):
            if p.name in {
                "cases.csv",
                "complete.csv",
                "groups.csv",
                "matched.csv",
                "substitution.csv",
                "dates.csv",
                "results.csv",
                "logits.csv",
            } or p.name.endswith(
                ("-nested.csv", "-pred.csv", "-combo.csv", "-metro.csv")
            ):
                yield p
    for name in ["cases", "events"]:
        yield from sorted(Path("first-two").glob("*/" + name))
    for root in ["next/pairs", "proof5069/linked"]:
        for name in ["score.json", "check.json", "coda-pairs.csv"]:
            yield from sorted(Path(root).glob("*/" + name))
    yield Path("audit/timing.csv")
    for label in [
        "fifth/diagnostic.log",
        "compare/details.txt",
        "compare/differences.txt",
        "compare/summary.txt",
        "third/841.txt",
        "third/ascent.txt",
        "next/selected/both/summary",
    ]:
        yield Path(label)


def pack():
    seen = set()
    keys = {}
    for p in tables():
        data = p.read_bytes()
        h = sha(data)
        if h in seen:
            yield ["alias", str(p), h]
            continue
        seen.add(h)
        if p.name in ("cases.csv", "complete.csv"):
            lines = data.decode().splitlines()
            assert data == ("\r\n".join(lines) + "\r\n").encode()
            payload = [lines[0]]
            for line in lines[1:]:
                cols = line.split(",")
                assert len(cols) == len(lines[0].split(","))
                key = ",".join(cols[:16])
                if key not in keys:
                    keys[key] = len(keys)
                    yield ["key", key]
                payload.append(",".join([str(keys[key]), *cols[16:]]))
            yield ["scores", str(p), h, payload]
        else:
            yield ["table", str(p), h, data.decode()]


def check(records, output=None):
    seen = {}
    keys = []
    counts = Counter()
    paths = set()
    for row in records:
        kind = row[0]
        if kind == "key":
            keys.append(row[1])
            continue
        name, h = row[1:3]
        p = Path(name)
        assert not p.is_absolute() and ".." not in p.parts and name not in paths
        paths.add(name)
        if kind == "alias":
            data = seen[h]
        else:
            if kind == "scores":
                header, *body = row[3]
                lines = [header]
                for s in body:
                    i, sep, rest = s.partition(",")
                    lines.append(keys[int(i)] + sep + rest)
                data = ("\r\n".join(lines) + "\r\n").encode()
            else:
                assert kind == "table"
                data = row[3].encode()
            assert h not in seen
            seen[h] = data
            if p.suffix == ".json":
                json.loads(data)
                n = 1
            elif p.suffix == ".csv":
                rows = list(csv.DictReader(io.StringIO(data.decode())))
                n = len(rows)
                if p.name == "cases.csv":
                    for r in rows:
                        for x, y, g in [("p1", "p0", "g10"), ("p2", "p1", "g21")]:
                            assert (
                                abs(math.log2(float(r[x]) / float(r[y])) - float(r[g]))
                                < 1e-8
                            )
            else:
                n = len(data.splitlines())
            counts[p.name] += n
        assert sha(data) == h
        if output:
            target = output / p
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as f:
                f.write(data)
    assert [
        counts[k]
        for k in (
            "cases.csv",
            "complete.csv",
            "matched.csv",
            "substitution.csv",
            "timing.csv",
        )
    ] == [22394, 2475, 5725, 2600, 58]
    print(len(paths), len(seen), len(keys), dict(counts))


def family(r):
    if r[0] == "key":
        return "design"
    if r[0] == "alias":
        return "aliases"
    if r[0] == "scores":
        return next(
            k
            for k in ["motion", "output", "retrospective", "strict"]
            if "/" + k + "/" in r[1]
        )
    if r[1].startswith(("next/", "proof5069/")):
        return "links"
    return "controls"


names = [
    "design",
    "motion",
    "strict",
    "output",
    "retrospective",
    "links",
    "controls",
    "aliases",
]


def stream():
    for name in names:
        yield from map(
            json.loads,
            Path(__file__).with_name(name + ".jsonl").read_text().splitlines(),
        )


if __name__ == "__main__":
    if sys.argv[1] == "pack":
        records = list(pack())
        for name in names:
            if len(sys.argv) > 2 and name != sys.argv[2]:
                continue
            for record in records:
                if family(record) == name:
                    print(json.dumps(record, separators=(",", ":")))
    else:
        out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
        if out:
            out.mkdir()
        check(map(json.loads, sys.stdin) if sys.argv[1] == "stdin" else stream(), out)
