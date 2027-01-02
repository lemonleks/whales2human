"""Rebuild the supplement from portable extracts or from a pinned run archive."""

import argparse
import csv
import gzip
import hashlib
import json
import math
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("out", type=Path, help="new output directory")
parser.add_argument(
    "--archive",
    type=Path,
    help="optional original 68 files under the relative names in sources.jsonl",
)
args = parser.parse_args()
pins = dict(map(json.loads, (HERE / "sources.jsonl").read_text().splitlines()))
store = (
    {}
    if args.archive
    else dict(map(json.loads, (HERE / "inputs.jsonl").read_text().splitlines()))
)
used = set()


def read(p):
    used.add(p)
    if args.archive:
        b = (args.archive / p).read_bytes()
        if hashlib.sha256(b).hexdigest() != pins[p]:
            raise ValueError(f"wrong input {p}")
        return (gzip.decompress(b) if p.endswith(".gz") else b).decode().splitlines()
    return store[p]


def lines(p, pattern):
    matched = [l for l in read(p) if re.search(pattern, l)]
    if args.archive:
        # Keep repeated observations, including identical fold means.
        if p not in store:
            store[p] = matched.copy()
        else:
            store[p].extend(x for x in matched if x not in store[p])
    return matched


def line(p, pattern):
    return lines(p, pattern)[0]


def tab(p):
    return list(csv.DictReader(read(p)))


def take(p):
    if args.archive:
        store[p] = read(p)
    return read(p)


def path_inputs():
    if args.archive:
        rows = tab("fourth/predictions.csv")

        def vals(v):
            return [
                [a[k] for k in ("key", "reference", "day")]
                + [float(a[k]) for k in ("z", "observed", "speed")]
                for a in rows
                if a["version"] == v
            ]

        if not vals("clicks") == vals("both") == vals("exact"):
            raise ValueError("repairs disagree")
        store["paths"] = [vals("original"), vals("exact")]
        store["deletions"] = [
            a["removed"] for a in tab("fourth/deletions.csv") if a["version"] == "exact"
        ]
        store["two-back"] = [
            [a[k] for k in ("tight", "day", "train_count", "cue", "base")]
            for a in tab("fifth/cases.csv.gz")
            if a["penalty"] == "1"
        ]
    return store["paths"], [r.split() for r in store["deletions"]]


def gains(r):
    return [
        math.log2(float(r[b]) / float(r[a]))
        for a, b in [("p0", "p1"), ("p1", "p2"), ("pflat", "p2")]
    ]


def fold(p):
    key = p + "/fold"
    if args.archive:
        g = defaultdict(list)
        for r in tab(p + "/cases.csv"):
            g[int(r["day"])].append(gains(r))
        store[key] = [[k, len(v), *map(sum, zip(*v))] for k, v in sorted(g.items())]
    return store[key]


def cases(p):
    # Retain derived scores and only the keys needed for matching.
    key = p + "/join"
    if args.archive and key not in store:
        store[key] = [
            [r["tag"], r["t"], r["start"], r["y"], gains(r)[1]]
            for r in tab(p + "/cases.csv")
        ]
    return [
        dict(zip(("tag", "t", "start", "y", "gain"), r, strict=True))
        for r in store[key]
    ]


def make_cells():
    if args.archive:
        retag = tab("first-two/clicks/data/retag.csv")
        groups = {}
        events = []
        for l in read("first-two/clicks/events"):
            tag, prev, _, i, a, b = l.split()
            k = (tag, retag[int(i) - 2]["REC"])
            events.append(
                (
                    groups.setdefault(k, len(groups)),
                    int(float(retag[int(prev) - 2]["nClicks"])),
                    int(a),
                    int(b),
                )
            )
        store["events"] = events
    result = []
    for depth in [0, 1, 2]:
        cells = defaultdict(list)
        for r in store["events"]:
            cells[tuple(r[:depth])].append(r[-2:])
        result.append(
            [
                [len(v), *map(sum, zip(*v)), sum(a * b for a, b in v)]
                for v in cells.values()
            ]
        )
    return result


d = {}
vs = ["original", "clicks", "both", "exact"]
d["path"], d["drop"] = path_inputs()
d["two_back"] = [
    l.split()[:7]
    for l in lines("fifth/diagnostic.log", r"^(default|tight) (all|train) ")
]
g = defaultdict(list)
for tight, day, count, cue, base in store["two-back"]:
    g[tight, day, count == "0"].append(math.log2(float(cue) / float(base)))
d["penalty"] = [[*k, len(v), sum(v)] for k, v in g.items()]
root = "second-pass/model/"
d["common"] = [fold(root + v + "/motion/common") for v in ["S01", "S19", "S19rec"]]
d["history"] = lines(root + "features.txt", "^history|^remaining")
d["clock"] = [
    lines("third/partial/32-" + v + ".txt", "^S1 interpolation clock|^H1 gates")
    for v in vs
]
d["register"] = take("third/inputs.txt")
d["duration"] = line("next/first/5/original/stdout", "MSE_R 0.7431")
d["roles"] = lines("fifth/350retry.out.gz", "^roles (20160412|20180520|20180523)")
d["donor"] = [
    a[i + 1]
    for a in [lines("fifth/841first.out.gz", "^other eligible|^observed, donor")]
    for i, l in enumerate(a)
    if l.startswith("other eligible")
]
d["gap"] = take("audit-total/gaps.txt")
d["window"] = lines("entry-audit/table.md", "^30(98|99) |^310[01] ")
d["flush"] = [
    lines(
        "second-pass/" + p + ".txt",
        "0.616066sw|^history 177 .*0.616066$|^sw061b 357 354 0.0352748",
    )
    for p in ["4604", "flush"]
]


def kk(r):
    return r["tag"], Decimal(r["t"])


ref = {kk(r) for r in cases("compare/S01/motion")}
for v in ["sum", "s01"]:
    a = [r for r in cases("recount4576/" + v + "/motion") if r["tag"] != "103a"]
    groups = defaultdict(list)
    for r in a:
        k, t = kk(r)
        e = min(abs(t - u) for j, u in ref if j == k)
        groups[
            "exact" if e == 0 else "near" if e <= Decimal(".001") else "outside"
        ].append(r["gain"])
    d["clock_" + v] = {k: [len(l), sum(l)] for k, l in groups.items()}
for v in ["s01", "clicks"]:
    p = "recount4576/" + v + "/extra.log"
    d[v] = [
        l.replace("np.float64", "")
        for l in lines(p, "^main |^S19 episode|^(omit|all) (metro|real|combo)-")
    ]
    d[v + "_fold"] = fold("recount4576/" + v + "/S19/motion")
d["rec"] = [
    line("rec/" + v + ".log", "^main ")
    for v in ["output", "motion", "strict", "retrospective"]
]
d["six"] = lines("first-two/clicks/conditional.txt", "^(pool|record|history) ")
d["ici"] = lines("ablation/S19.log", r"^[12] \[|^\[9\]")
for mode in ["motion", "retrospective"]:
    a, b = [
        {kk(r): r for r in cases("compare/" + v + "/" + mode)} for v in ("S19", "S01")
    ]
    groups = defaultdict(list)
    for k, r in sorted(b.items()):
        j = (
            "extra"
            if k not in a
            else "different"
            if abs(float(a[k]["start"]) - float(r["start"])) > 0.001
            else "same"
            if a[k]["y"] == r["y"]
            else "class"
        )
        groups[j].append([a[k]["gain"] if k in a else 0, r["gain"]])
    d[mode] = {k: [len(v), *map(sum, zip(*v))] for k, v in groups.items()}
    if not a.keys() <= b.keys():
        raise ValueError(f"{mode}: unexpected S19A-only onset")
d["dual"] = {}
for v in vs + ["omit"]:
    p = ("next/pairs/" if v == "original" else "proof5069/linked/") + v + "/score.json"
    if args.archive:
        raw = json.loads("\n".join(read(p)))
        a = raw["all_dates"]
        store[p + "#diagnostics"] = {
            label: [x["pairs_scored"], x.get("gain_pct"), x["verdict"]]
            for label, x in raw.items()
            if isinstance(x, dict) and "pairs_scored" in x
        }
        store[p] = [[x["pairs"], *x["mae_ms"]] for x in a["dates_all"].values()]
    d["dual"][v] = store[p]
d["angle"] = [
    lines("next/manifest/51/" + v + "/stdout", "^stable line|^extreme differences")[-2:]
    for v in vs[2:]
]
for v in vs:
    for i, stage, regex in [
        (119, "pins", "^date means excess|^primary |^total Focal"),
        (64, "countfix", "^primary "),
        (81, "linked", "^triples "),
        (109, "pins", "^sum "),
        (137, "variants", "^mean "),
    ]:
        p = (
            "next/"
            + ("first" if i == 137 else "second")
            + "/"
            + str(i)
            + "/original/stdout"
            if v == "original"
            else "next/linked/" + v + "/repeat-refusal"
            if i == 81
            else "next/" + stage + "/" + str(i) + "/" + v + "/stdout"
        )
        if i == 137 and args.archive:
            store[p + "#labels"] = [
                x.split(" W01 nine")[0] for x in read(p) if " W01 nine" in x
            ]
        d.setdefault(str(i), []).append(lines(p, regex)[:3])
d["unpaired"] = [
    r["gain"] for r in cases("recount4576/s01/S19/motion") if kk(r) not in ref
]
d["ci"] = [line(root + "f" + str(i), "^main ") for i in range(1, 4)]
d["clock_gate"] = line(
    "third/partial/32-original.txt", "decided single-credited 29, agree 27"
)
d["cells"] = make_cells()
for mode in ["motion", "retrospective"]:
    a, b = [
        {kk(r): r for r in cases("compare/" + v + "/" + mode)} for v in ("S19", "S01")
    ]
    # Anonymous crosswalk on shared tag and exact B onset. Only discrepancies need explicit records.
    d[mode + "_exceptions"] = [
        [
            i,
            None if k not in a else float(r["start"]) - float(a[k]["start"]),
            None if k not in a else a[k]["y"] == r["y"],
        ]
        for i, (k, r) in enumerate(sorted(b.items()))
        if k not in a
        or abs(float(r["start"]) - float(a[k]["start"])) > 0.001
        or a[k]["y"] != r["y"]
    ]

for name, values in store.items():
    if name.endswith("#labels") and len(values) != len(
        store[name.removesuffix("#labels")]
    ):
        raise ValueError(f"unmatched W01 scores for {name}")
if args.archive and used != set(pins):
    raise ValueError(used ^ set(pins))
args.out.mkdir(parents=True, exist_ok=False)


def save(name, data):
    with (args.out / name).open("w", encoding="utf-8", newline="\n") as out:
        for k, v in data.items():
            print(json.dumps([k, v], separators=(",", ":")), file=out)


if args.archive:
    save("inputs.jsonl", store)
save("evidence.jsonl", d)
