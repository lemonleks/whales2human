"""The shared pace of #1978 and #2022 with even tracks only: python3 even_only.py > even-only.txt

Where many whales click, a track may hold the clicks of several, and its pace follows the crowd. That would make two whales of one recording alike. How even every published track is
stands in crowd-pace/atlantic-even.csv.gz (#2564): about 3% for a sperm whale, 17% for clicks at random. Tracks of one recording with one pace are told apart by their order, which is
the same in both tables. The score is that of adeon/pace.py, unchanged."""

import collections
import csv
import gzip
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "adeon"))

import numpy as np
import pace

SETS = {
    "2018-2020, where it was found": ["adeon/pace-development"],
    "Test 1, Blake Escarpment 2017-2018": ["adeon/pace-test-ble"],
    "Test 2, Hatteras and Jacksonville 2017-2018": ["adeon/pace-test-other"],
    "Test 3, Savannah Deep and Wilmington 2017-2019": ["adeon/pace-test-third"],
    "All three tests together": ["adeon/pace-test-ble", "adeon/pace-test-other", "adeon/pace-test-third"],
    "Northeast Channel 2023, with 61 whales off Wilmington (#2022)": ["aeon/pace"],
    "Northeast Channel 2022, with a second site (#2022)": ["aeon/sides-pace"],
}


def rows(path):
    with gzip.open(ROOT / path, "rt") as f:
        return list(csv.DictReader(f))


def main():
    whales, measured = rows("crowd-pace/atlantic.csv.gz"), rows("crowd-pace/atlantic-even.csv.gz")
    assert [w["recording"] for w in whales] == [m["recording"] for m in measured]
    even = collections.defaultdict(list)
    for w, m in zip(whales, measured):
        even[w["recording"], f"{float(w['interval']):.4f}"].append(float(m["unevenness"] or "nan"))
    for name, files in SETS.items():
        d = pace.read([ROOT / f"{f}.csv" for f in files])
        seen, uneven = collections.Counter(), []
        for key in zip(d["recording"], (f"{p:.4f}" for p in d["pace"])):
            uneven.append(even[key][seen[key]] if seen[key] < len(even[key]) else np.nan)
            seen[key] += 1
        uneven = np.array(uneven)
        print(f"\n{name}: {len(uneven)} whales, evenness known for {np.isfinite(uneven).sum()}")
        for limit in (None, 0.10, 0.08, 0.06, 0.04):
            some = np.ones(len(uneven), bool) if limit is None else uneven < limit
            q = {k: v[some] for k, v in d.items()}
            pairs = pace.pairs(q)
            z = pace.centred(q, pairs)
            score, (low, high), days, _ = pace.score_of(q["station_day"][pairs[:, 0]], z[pairs[:, 0]], z[pairs[:, 1]])
            print(
                f"  {'all tracks' if limit is None else f'under {limit:.0%}':10s} {score:+.2f}  95% [{low:+.2f}, {high:+.2f}]  {len(pairs):4d} pairs, {len(days):3d} station-days"
            )


if __name__ == "__main__":
    main()
