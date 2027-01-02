"""Pair 3 with the published S19A rows and each T-4592 correction."""

from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE / "score.py"))
MEND = HERE.parent / "s19a-rows" / "mend.py"
PINS = {
    "listed": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "once": "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
    "split": "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
}


def support(path, calls, depths, cases):
    counts = defaultdict(Counter)
    dates = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            tag = row["Tag"][2:]
            day = tag[:3]
            stamp = row["Date"][-4:] + "-" + day
            assert dates.setdefault(day, stamp) == stamp
            counts[day]["rows"] += 1
            if tag == "106a" and float(row["TsTo"]) > score["OFF"]:
                counts[day]["off"] += 1
            else:
                counts[day][row["Focal"]] += 1

    sizes = []
    used_tags = set()
    long = Counter()
    for tag, records in calls.items():
        for row in records:
            if row["own"] == "":
                counts[tag[:3]]["uncertain"] += 1
            if row["own"] != "1.0":
                continue
            if tag not in depths or int(row["t"] * depths[tag][0]) >= len(
                depths[tag][1]
            ):
                counts[tag[:3]]["missing"] += 1
                continue
            used_tags.add(tag)
            sizes.append(row["n"])
            if row["n"] >= 13:
                long[tag] += 1
                counts[tag[:3]]["long"] += 1

    print("year-day rows off other unknown conflicting no_depth used >=13 click_slope")
    for day, c in sorted(counts.items(), key=lambda p: dates[p[0]]):
        rows = np.array(cases.get(day, []))
        conflict = c["uncertain"] - c[""]
        excluded = [c["off"], c["0.0"], c[""], conflict, c["missing"]]
        assert min(excluded) >= 0 and sum(excluded) + len(rows) == c["rows"]
        value = "no_rows"
        if len(rows):
            value = (
                f"{score['gas'](rows):+.4f}"
                if rows[:, 0].any()
                else "constant_pressure"
            )
        print(dates[day], c["rows"], *excluded, len(rows), c["long"], value)
    print(
        "used_tags",
        len(used_tags),
        "five",
        sizes.count(5),
        "max",
        max(sizes),
        ">=13",
        sum(long.values()),
        sorted(long.items()),
    )


def compare(name, path, depths):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Unexpected S19A digest for {name}")
    calls = score["calls"](path)
    cases = score["gas_cases"](calls, depths)
    print(name, "S19A", PINS[name])
    support(path, calls, depths, cases)
    rng = np.random.default_rng(1)
    # Replay the stream after the one pair 1 line and both pair 2 lines.
    rng.integers(0, 14, (3 * score["DRAWS"], 14))
    for col, unit in ((1, "clicks"), (2, "seconds")):
        score["verdict"](
            unit,
            cases,
            lambda a: score["gas"](a, col),
            "",
            "",
            lambda n, d: n >= 300 and d >= 8,
            rng,
            vote=False,
        )
    short = score["gas_cases"](calls, depths, lambda row: row["n"] < 13)
    a = np.concatenate(list(short.values()))
    print("below 13", len(a), "click_slope", f"{score['gas'](a):+.4f}")


if __name__ == "__main__":
    source = Path(sys.argv[1])
    depths = score["depths"](sys.argv[2:4])
    compare("listed", source, depths)
    with tempfile.TemporaryDirectory() as tmp:
        for name, flags in (("once", ["--clicks"]), ("split", [])):
            path = Path(tmp) / (name + ".csv")
            subprocess.run(
                [sys.executable, "-I", MEND, source, path, *flags],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            compare(name, path, depths)
