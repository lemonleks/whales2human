"""T-2584 energy picker and two fixed gap rules on the 23 May S04 files."""
import argparse
from collections import Counter
from pathlib import Path
import runpy
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import checked, decode, inventory, OLD, paired, RATE, require, SHIFT

WORKSHEETS = "a5ac70a7d170560b7b7ffa17e479515363461c64238eccfc7d166a0eb38af30d"
STEMS = [f"sw143a_Coda_{i}" for i in range(1, 10)]


def find(name, folders, digest):
    hits = [folder / name for folder in folders if (folder / name).is_file()]
    require(bool(hits), "Missing " + name)
    for p in hits[1:]:
        checked(p, digest)
    return hits[0]


def sheet(path, expected, frames):
    valid, failed = [], []
    with xlrd.open_workbook(str(checked(path, expected))) as book:
        s = book.sheet_by_index(0)
        keys = [k.strip() for k in s.row_values(0)[:5]]
        require(keys[0] == "Coda size" and keys[4] == "ToA [sec]", "Check header")
        for i in range(1, s.nrows):
            row = s.row_values(i)
            try:
                n = int(row[0])
                t = np.array(row[4:n + 4], dtype=float) * RATE
                require(n == row[0] and n > 0 and n == len(t), "size")
                require(all(v == "" for v in row[n + 4:]), "extra value")
                require(np.isfinite(t).all() and (np.diff(t) > 0).all(), "times")
                require(t[0] >= 0 and t[-1] < frames, "range")
                valid.append(t)
            except (ValueError, TypeError, OverflowError):
                failed.append(i + 1)
    require(bool(valid), "No valid reference rows")
    return valid, failed


def groups(times, frames, gap_ms):
    """T-2584 rule, replacing the fixed 30 s endpoint by the physical duration."""
    gap = gap_ms * RATE / 1000
    clusters = np.split(times, np.flatnonzero(np.diff(times) > gap) + 1)
    return np.asarray([(c[0], c[-1]) for c in clusters
                       if len(c) >= 3 and c[0] >= gap and c[-1] <= frames - gap])


def compare(rows, p, frames):
    marks = np.sort(np.concatenate(rows))
    endpoints = np.array([(r[0], r[-1]) for r in rows])
    pairs = [paired(marks[:, None], p[:, None], 5, d) for d in SHIFT]
    # For this subset only, test all marks within each row separately.
    covered = np.array([paired(r[:, None], p[:, None], 5, 0) == len(r) for r in rows])
    margin = .6 * RATE
    interior = np.array([len(r) >= 3 and r[0] >= margin and r[-1] <= frames - margin
                         for r in rows])
    stats = dict(marks=len(marks), repeat=len(marks) - len(set(marks)), peaks=len(p),
                 matched=pairs[0], minus50=pairs[1], plus50=pairs[2],
                 rows=len(rows), interior=int(interior.sum()), covered=int(covered.sum()))
    for gap in (250, 600):
        for tag, seq in (("energy", p), ("sheet", marks)):
            edges = groups(seq, frames, gap)
            start = tag + str(gap)
            stats[start + "_groups"] = len(edges)
            for suffix, ref in (("_all", endpoints), ("_inside", endpoints[interior]),
                                ("_covered", endpoints[covered])):
                stats[start + suffix] = paired(ref, edges, 5, 0)
    passed = (5 * stats["matched"] >= 4 * stats["marks"]
              and 2 * stats["energy250_all"] <= stats["rows"]
              and 5 * (min(pairs[0] - v for v in pairs[1:])) >= stats["marks"])
    stats["meets"] = int(passed)
    return stats


def run(experiments, old, folders):
    audio = inventory(experiments)
    manifest = checked(experiments / "inputs.sha256", WORKSHEETS, text=True)
    sheets = {Path(path).name: h for h, path in
              (line.split(maxsplit=1) for line in manifest.read_text().splitlines() if line.strip())}
    detect = runpy.run_path(str(checked(old, OLD, text=True)))["detect"]
    table = {}
    print("Counts in file order. Shift the worksheet by -50 or +50 ms.")
    for stem in STEMS:
        recording = stem + ".flac"
        name = stem + ".xls"
        x = decode(find(recording, folders, audio[recording]), audio[recording])
        rows, omitted = sheet(find(name, folders, sheets[name]), sheets[name], len(x))
        p = np.rint(RATE * np.array(detect(RATE, x.astype(float) / 32768)))
        stats = dict(frames=len(x), omitted=len(omitted))
        stats.update(compare(rows, p, len(x)))
        if not table:
            print("file", *stats, sep="\t")
        if omitted:
            print("Omitted sheet lines", stem, *omitted)
        table[stem] = stats
        print(stem, *stats.values(), sep="\t", flush=True)
    for label, skip in (("all", None), ("without8", STEMS[7])):
        totals = Counter()
        recalls = []
        for k, stats in table.items():
            if k != skip:
                totals.update(stats)
                recalls.append((stats["matched"] / stats["marks"],
                                stats["energy250_all"] / stats["rows"]))
        print(label, *(totals[k] for k in stats), sep="\t")
        print(label, "median file recall, marks and both endpoints at 250 ms",
              *(f"{z:.6f}" for z in np.median(recalls, axis=0)))
    count = sum(v["meets"] for v in table.values())
    print("All three criteria", count, "of", len(table), "transfer", count >= 5)


def tests():
    ms = RATE // 1000
    s = np.array([1000, 1250, 1500, 1950, 2050, 2150]) * ms
    require(len(groups(s, 4 * RATE, 250)) == 2, "Gap boundary")
    require(len(groups(s, 4 * RATE, 600)) == 1, "Merged")
    require(len(groups(s, 2300 * ms, 250)) == 1, "File edge")
    r = compare([s[:3], s[3:]], s, 4 * RATE)
    require(r["matched"] == 6 and r["energy250_all"] == 2, "Complete")
    require(r["energy600_all"] == 0 and r["covered"] == 2, "Membership vs grouping")
    r = compare([s[:3], s[:3]], s[:3], 4 * RATE)
    require(r["repeat"] == 3 and r["covered"] == 2 and r["matched"] == 3, "Reuse")
    require(r["energy250_all"] == 1, "One-to-one pairing")
    r = compare([s[:3], s[3:]], np.array([]), 4 * RATE)
    require(r["matched"] == r["covered"] == r["energy600_all"] == 0, "Silent")


if __name__ == "__main__":
    tests()
    parser = argparse.ArgumentParser()
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--experiments", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--old", type=Path)
    args = parser.parse_args()
    run(args.experiments, args.old or args.experiments / "blind-clip-edges" / "continuous.py",
        args.folders)
