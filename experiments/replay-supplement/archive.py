"""Optional extraction from the author's historical working tree, run at its root.
No recordings, raw tag tables, serialized weights or copied study code are exported.
"""

import csv
import gzip
import hashlib
import json
import lzma
import statistics
import sys
from collections import Counter, defaultdict
from math import log2
from pathlib import Path as P

root = P(sys.argv[1])


def read(p):
    return list(csv.DictReader(p.read_text().splitlines()))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def stats(xs):
    x = list(map(float, xs))
    return [len(x), min(x), statistics.mean(x), max(x)]


def emit(group, p, result):
    print(
        json.dumps([group, str(p), digest(p), result], sort_keys=True, allow_nan=False)
    )


p = P("fifth/cases.csv.gz")
groups = defaultdict(list)
for r in csv.DictReader(gzip.decompress(p.read_bytes()).decode().splitlines()):
    assert abs(log2(float(r["cue"]) / float(r["base"])) - float(r["bits"])) < 1e-8
    groups[
        r["penalty"]
        + r["tight"]
        + " "
        + r["day"]
        + " "
        + str(int(r["train_count"]) > 0)
    ].append(r["bits"])
emit(5, p, {k: stats(v) for k, v in groups.items()})
for f in sorted(P("first-two").glob("*/*")):
    if f.name in ["cases", "events"]:
        emit(
            6,
            f,
            Counter(
                l.split()[int(f.name == "cases")]
                for l in f.read_text().splitlines()
                if l.strip()
            ),
        )
    elif f.suffix == ".txt":
        emit(6, f, f.read_text().splitlines())
for m in csv.DictReader((root / "models.tsv").open(), delimiter="\t"):
    p = P(m["source"])
    rows = read(p)
    assert len(rows) == int(m["N"])
    for key, col in [("g10", "M1_M0"), ("g21", "M2_M1")]:
        assert abs(statistics.mean(float(r[key]) for r in rows) - float(m[col])) < 1e-8
    emit(
        7,
        p,
        {
            k: stats(r[k] for r in rows)
            for k in ["p0", "p1", "p2", "pflat", "g10", "g21"]
        },
    )
seen = set()
for folder in ["rhythm", "recount4576"]:
    for p in sorted(P(folder).rglob("matched.csv")):
        if digest(p) in seen:
            continue
        seen.add(digest(p))
        rows = read(p)
        emit(
            8,
            p,
            [stats(r[k] for r in rows) for k in ["gain", "control"]]
            + [stats(float(r["gain"]) - float(r["control"]) for r in rows)],
        )
        s = p.with_name("substitution.csv")
        emit(8, s, [float(r["gain"]) for r in read(s)])
for i, f in enumerate(["S01-nested", "logits"], 9):
    p = P("compare/" + f + ".csv")
    emit(i, p, list(csv.reader(p.read_text().splitlines())))
for mode in ["motion", "strict", "output", "retrospective"]:
    p = P("compare/" + mode + ".csv")
    groups = defaultdict(list)
    for r in read(p):
        groups[r["_merge"] + " " + r["paired"]].append(r["contrib"])
    emit(11, p, {k: stats(v) for k, v in groups.items()})


def daily(p):
    return {
        (r["pr"], r["version"], r["spec"], r["date"]): float(r["value"])
        for r in read(p)
    }


p = P("audit/daily.csv")
a = daily(p)
for copy in ["proof5069/daily.csv", "audit-total/sum/daily.csv"]:
    b = daily(P(copy))
    assert a.keys() == b.keys() and max(abs(a[k] - b[k]) for k in a) < 1e-10
groups = defaultdict(dict)
for (*k, d), v in a.items():
    groups[" ".join(k)][d] = v
emit(12, p, groups)
p = P("audit/timing.csv")
emit(13, p, Counter(r["version"] + " " + r["category"] for r in read(p)))
for i, patterns in {
    14: ["next/variants/81/*/stdout", "next/linked/*/repeat-refusal"],
    15: ["next/variants/13[67]/*/stdout"],
    16: ["next/countfix/64/*/stdout"],
    17: ["next/pins/1[01]9/*/stdout", "next/manifest/51/*/stdout"],
    18: ["next/linked/*/foreign-history"],
    19: ["fifth/donor.log"],
}.items():
    for pattern in patterns:
        for p in sorted(P().glob(pattern)):
            lines = p.read_text().splitlines()
            assert not any(
                "/tmp/" in l or "/workspace/" in l or "/home/" in l for l in lines
            )
            emit(i, p, lines)
for p in sorted(P("next/pairs").glob("*/check.json")):
    emit(18, p, json.loads(p.read_text()))
    s = p.with_name("score.json")
    obj = json.loads(s.read_text())
    emit(
        18,
        s,
        {
            k: {h: v for h, v in x.items() if not isinstance(v, (dict, list))}
            for k, x in obj.items()
            if isinstance(x, dict)
        },
    )
    t = p.with_name("coda-pairs.csv")
    emit(
        18,
        t,
        Counter(r["table"] + " " + r["tag"] + " " + r["other_tag"] for r in read(t)),
    )
reports = set()
for p in sorted(P("fifth").glob("*.gz")):
    if p.name.endswith("dominica.tsv.gz"):
        rows = list(
            csv.DictReader(
                gzip.decompress(p.read_bytes()).decode().splitlines(), delimiter="\t"
            )
        )
        emit(19, p, Counter(r["phase"] + " " + r["date"] for r in rows))
    elif p.name.endswith(("out.gz", "weights.json.gz")):
        b = gzip.decompress(p.read_bytes())
        if "out.gz" in p.name and hashlib.sha256(b).hexdigest() not in reports:
            reports.add(hashlib.sha256(b).hexdigest())
            lines = b.decode().splitlines()
            emit(19, p, lines)
            continue
        emit(
            5 if "weights" in p.name else 19,
            p,
            [len(b.splitlines()), hashlib.sha256(b).hexdigest()],
        )
for name in ["deletions", "predictions", "scores"]:
    p = P("fourth/" + name + ".csv")
    emit(20, p, list(csv.reader(p.read_text().splitlines())))
p = P("history-audit/inventory.tsv.xz")
emit(
    21,
    p,
    Counter(
        r["type"]
        for r in csv.DictReader(
            lzma.decompress(p.read_bytes()).decode().splitlines(), delimiter="\t"
        )
    ),
)
p = P("third/partial.log")
emit(16, p, [l for l in p.read_text().splitlines() if l.startswith("63 ")])
p = P("second-pass/sets.txt")
emit(13, p, p.read_text().splitlines())
for p in sorted(P("proof5069/linked").glob("*/score.json")):
    emit(
        18,
        p,
        {
            k: {h: v for h, v in x.items() if not isinstance(v, (dict, list))}
            for k, x in json.loads(p.read_text()).items()
            if isinstance(x, dict)
        },
    )
    t = p.with_name("coda-pairs.csv")
    if t.exists():
        emit(
            18,
            t,
            Counter(
                r["table"] + " " + r["tag"] + " " + r["other_tag"] for r in read(t)
            ),
        )
