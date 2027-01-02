"""Rebuild rhythm diagnostics from compact score cells or archived cases."""

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINS = ["0-0.5", "0.5-1", "1-2", "2-5"]
DATES = [
    "2014-04-16",
    "2014-04-24",
    "2014-04-29",
    "2015-03-02",
    "2015-03-19",
    "2015-03-26",
    "2015-03-31",
    "2015-04-01",
    "2015-04-07",
    "2015-04-10",
    "2016-04-12",
    "2016-04-24",
    "2016-05-12",
    "2016-05-13",
]


def extract(root, paths):
    data = {}
    joins = {}
    for path in paths:
        f = root / path
        with f.open() as stream:
            rows = list(csv.DictReader(stream))
        dates = (
            DATES
            if max(int(r["day"]) for r in rows) == 13
            else [d for d in DATES if d != "2016-04-12"]
        )
        cells = defaultdict(list)
        counts = defaultdict(set)
        pairs = {}
        for r in rows:
            date = dates[int(r["day"])]
            pause = float(r["pause"])
            if not 0 <= pause <= 5:
                raise ValueError(path)
            band = BINS[sum(pause >= t for t in (0.5, 1, 2))]
            for key in (date, band):
                counts[key].add(r["A"])
            gains = [
                math.log2(float(r[a]) / float(r[b]))
                for a, b in [("p1", "p0"), ("p2", "p1"), ("p2", "pflat")]
            ]
            cells[date, band].append([int(r["k"]) > 0, *gains])
            pairs[r["tag"], float(r["t"])] = float(r["start"]), gains[1]
        if len(pairs) != len(rows):
            raise ValueError(path)
        data[path] = [
            hashlib.sha256(f.read_bytes()).hexdigest(),
            {k: len(v) for k, v in sorted(counts.items())},
            [
                [d, b, len(rr), *[sum(col) for col in zip(*rr)]]
                for (d, b), rr in sorted(cells.items())
            ],
        ]
        if path.startswith(("compare/S19/", "compare/S01/")) and path.count("/") == 3:
            joins[path] = pairs
    parts = {}
    for mode in ("strict", "output", "motion", "retrospective"):
        a, b = [joins[f"compare/{name}/{mode}/cases.csv"] for name in ("S19", "S01")]
        groups = defaultdict(list)
        for k in sorted(a.keys() | b.keys()):
            status = (
                "left_only" if k not in b else "right_only" if k not in a else "both"
            )
            same = status == "both" and abs(a[k][0] - b[k][0]) <= 0.001
            groups[status, same].append((a.get(k, (0, 0))[1], b.get(k, (0, 0))[1]))
        parts[mode] = [
            [s, m, len(rr), sum(x), sum(y)]
            for (s, m), rr in sorted(groups.items())
            for x, y in [zip(*rr)]
        ]
    # Preserve the superseded join separately from the four final joins.
    old = root / "compare/retrospective.csv"
    groups = defaultdict(list)
    with old.open() as stream:
        for row in csv.DictReader(stream):
            groups[row["_merge"], row["paired"] == "True"].append(
                (float(row["g2119"] or 0), float(row["g2101"] or 0))
            )
    parts["incomplete-399"] = [
        [s, m, len(rr), sum(x), sum(y)]
        for (s, m), rr in sorted(groups.items())
        for x, y in [zip(*rr)]
    ]
    return [data, parts]


@lru_cache(None)
def draws(n):
    # NumPy default_rng(4241) PCG64 initial state, then bounded uint32 draws.
    state = 222228161397167311666088831211624649375
    out = []
    while len(out) < 10000 * n:
        state = (
            state * 47026247687942121848144207491837523525
            + 317832535398520202097291200666211565101
        ) % (1 << 128)
        x = ((state >> 64) ^ state) % (1 << 64)
        rot = state >> 122
        word = ((x >> rot) | (x << (64 - rot))) % (1 << 64)
        for v in (word % (1 << 32), word >> 32):
            if (v * n) % (1 << 32) >= (1 << 32) % n:
                out.append((v * n) >> 32)
    return [out[i : i + n] for i in range(0, n * 10000, n)]


@lru_cache(None)
def stats(rows):
    n, x, y = zip(*rows)
    ans = []
    for g in (x, y):
        avg = sum(g) / sum(n)
        if len(n) == 1:
            ans.extend([avg] * 3)
            continue
        z = sorted(
            sum(map(g.__getitem__, r)) / sum(map(n.__getitem__, r))
            for r in draws(len(n))
        )
        ans.extend(
            [avg, 0.025 * z[249] + 0.975 * z[250], 0.975 * z[9749] + 0.025 * z[9750]]
        )
    return ans


def replay(data, parts):
    tables = {
        "models": [["source", "N", "M1_M0", "M2_M1", "M2_metro"]],
        "groups": [
            [
                "source",
                "group",
                "N",
                "A",
                "days",
                "replace",
                "g10",
                "low10",
                "high10",
                "g21",
                "low21",
                "high21",
            ]
        ],
        "decomposition": [["source", "join", "same_A", "N", "contribution"]],
    }
    for p, (_, counts, cells) in data.items():
        n = sum(r[2] for r in cells)
        tables["models"].append(
            [p, n, *[sum(r[i] for r in cells) / n for i in (4, 5, 6)]]
        )
        for k in sorted(set(counts) - set(BINS)) + BINS:
            rr = [r for r in cells if k in r[:2]]
            tables["groups"].append(
                [
                    p.replace("cases.csv", "groups.csv"),
                    k,
                    sum(r[2] for r in rr),
                    counts[k],
                    len({r[0] for r in rr}),
                    sum(r[3] for r in rr),
                    *stats(
                        tuple((r[2], r[4], r[5]) for r in rr)
                        if k in BINS
                        else (tuple(sum(r[j] for r in rr) for j in (2, 4, 5)),)
                    ),
                ]
            )
    tables["superseded"] = [tables["decomposition"][0]]
    for mode, groups in parts.items():
        a, b = [
            sum(r[2] for r in groups if r[0] != skip)
            for skip in ("right_only", "left_only")
        ]
        for status, same, n, x, y in groups:
            tables[
                "superseded" if mode == "incomplete-399" else "decomposition"
            ].append([mode, status, same, n, y / b - x / a])
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--logs", type=Path, help="optional archived log directory")
    args = parser.parse_args()
    if args.logs:
        records = (HERE / "diagnostics.jsonl").read_text().splitlines()
        for line in records:
            _, name, digest, index, value = json.loads(line)
            raw = (args.logs / name).read_bytes()
            if (
                hashlib.sha256(raw).hexdigest() != digest
                or value not in raw.decode(errors="replace").splitlines()[index - 1]
            ):
                raise ValueError(name)
        print("diagnostic lines", len(records))
    args.out.mkdir()
    raw = (HERE / "cells.json").read_bytes()
    data = json.loads(raw)
    if args.cases:
        data = extract(args.cases, data[0])
        if (json.dumps(data, separators=(",", ":")) + "\n").encode() != raw:
            raise ValueError("case extraction differs")
    for key, table in replay(*data).items():
        with (args.out / (key + ".tsv")).open("w", newline="") as stream:
            csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(table)
        print(key, len(table) - 1)


if __name__ == "__main__":
    main()
