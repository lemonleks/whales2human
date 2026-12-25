"""Post-score checks of PR 279. Read the frozen trial output, never the recordings."""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import timedelta
from itertools import product
import json
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cc_files import marks, origin
from cc_pace import errors, MS
from cc_controls import scenario


def check_time(rows, times):
    # 12,000,000 ticks per second. One 96 kHz sample = 125 ticks.
    shifts = [0] + [k * 12000 for k in range(-500, 501, 25) if k]
    counts = Counter()
    for f in rows:
        if not f["alignment"]["ok"]:
            continue
        start = origin(f["name"])
        end = f["frames"] * 12000000 // f["hz"]
        later = []
        for t in times[f["drift"]]:
            us = (t - start) // timedelta(microseconds=1)
            if 60000000 <= us and us * f["hz"] < 1000000 * f["frames"]:
                later.append(12 * us + 12000 * f["alignment"]["offset"])
        later = sorted(set(later))

        def matched(samples, w, shift):
            lo = 0
            for t in sorted(samples):
                j = bisect_left(later, t * 125 - shift - w, lo)
                if j == len(later) or later[j] > t * 125 - shift + w:
                    return 0
                lo = j + 1
            return 1

        for r in f["original"]["rows"]:
            if r["status"] != "scored":
                continue
            tests = {"B endpoints": [r["time"], r["target"]]}
            if r["A"]:
                tests["three"] = [r["A_marks"][-1], r["time"], r["target"]]
                tests["ten"] = r["A_marks"] + r["B_marks"] + [r["target"]]
            for mode, points in tests.items():
                if min(points) * 125 < 60600000 * 12 or max(points) * 125 > end - 7200000:
                    continue
                counts[mode] += 1
                for width in (2, 5, 10):
                    for move in shifts:
                        counts[mode, width, move] += matched(points, width * 12000, move)
                    if matched(points, width * 12000, 0):
                        counts[mode, width, f["date"]] += 1
    for mode in ("B endpoints", "three", "ten"):
        for w in (2, 5, 10):
            print(
                mode,
                w,
                "ms",
                counts[mode, w, 0],
                "/",
                counts[mode],
                "largest displaced count",
                max(counts[mode, w, v] for v in shifts[1:]),
                "hit dates",
                {r["date"]: counts[mode, w, r["date"]] for r in rows if counts[mode, w, r["date"]]},
            )


def gain(r):
    p = r["predictions"][0]
    y = r["actual"][0]
    return (abs(y - p["last"]) - abs(y - p["last"] * p["added"] / p["history"])) / MS


def spread(rows, shifts):
    pred = np.asarray([r["predictions"][0]["last"] for r in rows])
    scale = np.asarray([p["added"] / p["history"] for p in (r["predictions"][0] for r in rows)])
    target = np.asarray([r["actual"][0] for r in rows])
    a = scale[(np.arange(len(rows))[None, :] - shifts[:, None]) % len(rows)]
    return (abs(target - pred) - abs(target - pred * a)).mean(axis=1) / MS


def nonoverlap(rows):
    chosen = []
    used = set()
    for r in rows:
        ticks = set(r["A_marks"] + r["B_marks"] + [r["target"]])
        if not (used & ticks):
            used.update(ticks)
            chosen.append(gain(r))
    return len(chosen), mean(chosen)


def comparison(files):
    days = {}
    for f in sorted(files, key=lambda v: v["date"]):
        rows = [r for r in f["original"]["rows"] if r["A"] and r["status"] == "scored"]
        if not rows:
            continue
        days[f["name"]] = rows
        print(
            f["date"],
            len(rows),
            "MAE",
            {k: round(mean(errors(r)[k] for r in rows), 4) for k in errors(rows[0])},
        )
    print(
        "Wins/ties/losses vs median",
        Counter(
            np.sign(errors(r)["history"] - errors(r)["added"]) for rows in days.values() for r in rows
        ),
    )
    print("Last-gap update saving, all dates", mean(mean(map(gain, g)) for g in days.values()))
    covered = {k: q for k, q in days.items() if len(q) >= 20}
    print(
        "On dates with >=20, original savings",
        [mean(errors(r)["history"] - errors(r)["added"] for r in g) for g in covered.values()],
    )
    print("Last-gap update saving, dates with >=20", mean(mean(map(gain, g)) for g in covered.values()))
    averages = []
    pairs = []
    rng = np.random.default_rng(279)
    for name, rows in sorted(covered.items()):
        averages.append(spread(rows, np.arange(len(rows))))
        print(name, "no shared marks, forward / backward", nonoverlap(rows), nonoverlap(rows[::-1]))
        groups = defaultdict(list)
        for r in rows:
            groups[r["A"], r["B"]].append(r)
        null = []
        n = 0
        for key, g in sorted(groups.items()):
            if len(g) < 2:
                continue
            null.append(len(g) * spread(g, np.r_[0, rng.integers(len(g), size=9999)]))
            n += len(g)
        if n:
            pairs.append(sum(null) / n)
        print("rotatable", n)
    observed = mean(x[0] for x in averages)
    print(
        "Exact file shifts",
        sum(mean(z) >= observed - 1e-10 for z in product(*averages)),
        "/",
        np.prod([len(x) for x in averages]),
    )
    dist = np.mean(pairs, axis=0)
    print("Ordered-pair tail", np.mean(dist >= dist[0] - 1e-10))
    dropped = []
    for name, rows in covered.items():
        for path in sorted({p for r in rows for p in (r["A"], r["B"])}):
            here = [gain(r) for r in rows if path not in (r["A"], r["B"])]
            rest = [mean(map(gain, v)) for k, v in covered.items() if k != name]
            if here:
                dropped.append((mean(rest + [mean(here)]), name, path))
    print("Smallest gain dropping one path", min(dropped))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("outside", type=Path)
    p.add_argument("test_jsonl", type=Path)
    cfg = p.parse_args()
    cases = list(map(json.loads, cfg.test_jsonl.read_text().splitlines()))
    if len(cases) != 21 or len({r["date"] for r in cases}) != 21:
        raise ValueError("Requires all 21 test dates")
    counts = Counter()
    for f in cases:
        v = f["original"]
        counts.update(v["screen"])
        counts.update({"tracks": v["counts"]["tracks"]})
        for r in v["rows"]:
            counts["all_" + r["status"]] += 1
            if r["A"]:
                counts["paired_" + r["status"]] += 1
            if r["A"] and r["status"] == "scored" and r["time"] in (6262793, 9006882):
                print(
                    "Example",
                    f["name"],
                    r["time"],
                    r["actual"][0] / MS,
                    {k: round(x / MS, 4) for k, x in r["predictions"][0].items()},
                )
    print("Counts", dict(counts))
    ablation = [scenario(4.89, 16, "variable", s, False) for s in range(240, 250)]
    print("False pairs without moving checks", sum(r[1] for r in ablation))
    check_time(cases, marks(cfg.outside))
    comparison(cases)
