"""Audit the derived window scores. No packages or access to recordings required."""

import csv
from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
methods = [
    "pacific",
    "smooth",
    "core",
    "tail",
    "profile",
    "proximity",
    "acoustic",
    "plusPacific",
    "plusSmooth",
    "lowBand",
]
pairs = list(combinations(range(8), 2))


def read(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def same(s):
    return [s[i] == s[j] for i, j in pairs]


def interleaved(s):
    return sum(a != b for a, b in pairwise(s)) >= 2


def sector(ds):
    d = sorted(ds)
    for k in (3, 4, 5):
        if d[k] - d[k - 1] >= 2000 and max(d[k - 1] - d[0], d[7] - d[k]) <= 700:
            s = "".join("A" if x < d[k] else "B" for x in ds)
            if interleaved(s):
                return s
    return "-"


def candidates():
    for k in (3, 4):
        for a in combinations(range(8), k):
            s = "".join("A" if j in a else "B" for j in range(8))
            if interleaved(s) and (k == 3 or s[0] == "A"):
                yield s


splits = list(candidates())
assert len(splits) == 88 and len({tuple(same(s)) for s in splits}) == 88


def block_starts(group):
    last = None
    for row in group:
        _, day, time, ms = Path(row["file"]).stem.split("_")
        base = 1000000 * (
            3600 * int(time[:2]) + 60 * int(time[2:4]) + int(time[4:])
        ) + 1000 * int(ms)
        ys = row["reference"]
        centres = sorted(
            mean(d for d, c in zip(row["delays"], ys) if c == a) for a in "AB"
        )
        start = base + row["times"][0]
        if (
            last is None
            or day != last[0]
            or start - last[1] > 3000000
            or max(abs(a - b) for a, b in zip(centres, last[2])) > 700
        ):
            yield row
        last = (day, base + row["times"][-1], centres)


def summary(group, method):
    wins = short = correct = 0
    ranks = []
    for row in group:
        win, rank, n = row[method].split("/")
        rank, n = int(rank), int(n)
        assert win in splits and 1 <= rank <= rank + n - 1 <= 88
        a, b = same(win), same(row["reference"])
        if a == b:
            assert rank == 1
        if rank == n == 1:
            assert a == b
        wins += int(a == b)
        short += int(rank <= 10)
        ranks.append(rank + (n - 1) / 2)
        correct += sum(x == y for x, y in zip(a, b))
    return wins, short, median(ranks), round(correct / (28 * len(group)), 3)


def main():
    rows = []
    seen = set()
    for i, (w, r) in enumerate(
        zip(read("windows.tsv"), read("ranks.tsv"), strict=True), 1
    ):
        times = list(map(int, w["centres_us"].split()))
        ds = list(map(int, w["lag05_us"].split()))
        assert int(r["id"]) == i and len(times) == len(ds) == 8
        assert all(t % 2 == 0 and 80000 <= t <= 59920000 for t in times)
        assert (
            times[-1] - times[0] <= 2100000
            and min(b - a for a, b in pairwise(times)) >= 25000
        )
        assert sector(ds) == r["reference"]
        control = w["set"].startswith("control")
        assert control == (max(ds) - min(ds) <= 700) == (r["reference"] == "-")
        for t in times:
            key = w["set"], w["file"], t
            assert key not in seen
            seen.add(key)
        rows.append(dict(**w, **r, times=times, delays=ds))
    assert Counter(r["set"] for r in rows) == {
        "jul19": 27,
        "jul16": 7,
        "earlier": 11,
        "control19": 25,
        "controlX": 21,
    }
    for name in ("jul19", "jul16", "earlier"):
        group = [r for r in rows if r["set"] == name]
        print(name, len(group), "windows. Exact, top ten, median rank, pair agreement")
        for method in methods:
            print(" ", method, *summary(group, method))
        print(
            "acoustic, unique first", sum(r["acoustic"].endswith("/1/1") for r in group)
        )
        assert not any(
            int(k) <= 10 < int(k) + int(n) - 1
            for r in group
            for _, k, n in [r["acoustic"].split("/")]
        )
        if name == "earlier":
            continue
        for f in sorted({r["file"] for r in group}):
            part = [r for r in group if r["file"] == f]
            print(f, len(part), summary(part, "pacific"), summary(part, "acoustic"))
        for key in ("ungated14", "strict14"):
            usable = [r for r in group if r[key] != "-"]
            assert all(same(r[key]) == same(r["reference"]) for r in usable)
            print(
                key,
                len(usable),
                summary(usable, "pacific"),
                summary(usable, "acoustic"),
            )
        first = list(block_starts(group))
        print(
            "first in block",
            len(first),
            summary(first, "pacific"),
            summary(first, "acoustic"),
        )
        threshold = median(float(r["contrast"]) for r in group)
        control = "control19" if name == "jul19" else "controlX"
        controls = [r for r in rows if r["set"] == control]
        for pool in [controls] + (
            [[r for r in controls if "20170716" in r["file"]]]
            if name == "jul16"
            else []
        ):
            x = [float(r["contrast"]) for r in pool]
            print(
                "mixture median",
                threshold,
                "control median",
                median(x),
                "above",
                sum(v > threshold for v in x),
                "of",
                len(x),
            )
        print(
            "shared marks",
            sum((control, r["file"], t) in seen for r in group for t in r["times"]),
        )
        expected = ((3, 14), (9, 22)) if name == "jul19" else ((1, 2), (1, 6))
        assert tuple(summary(group, m)[:2] for m in ("pacific", "acoustic")) == expected


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
