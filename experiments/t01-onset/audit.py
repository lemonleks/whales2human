"""Post hoc diagnostics. Do not feed any of these results back into both.py."""

import argparse
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import both  # noqa: E402
import audio  # noqa: E402


def diagnostic_clock(root):
    times = {b'"sw18_140a"': [], b'"sw18_140b"': []}
    h = hashlib.sha256()
    with (root / "S429C/clall.txt").open("rb") as f:
        for line in f:
            h.update(line)
            if b'"sw18_140' in line:
                _, stamp, tag, _ = line.split()
                if tag in times:
                    times[tag].append(float(stamp))
    if h.hexdigest() != both.PIN:
        raise ValueError("S429C checksum")

    def bursts(t):
        t = np.unique(t)
        return np.split(t, np.where(np.diff(t) > 300)[0] + 1)

    a, b = map(bursts, times.values())
    print("S429C groups", len(a), len(b))
    for i, t in enumerate(a, 1):
        for j, u in enumerate(b, 1):
            if abs(t[0] - u[0] - 2093.46) <= 0.1:
                x, y = t[t < t[0] + 90], u[u < u[0] + 90]
                print("groups and counts (90 s)", i, j, len(x), len(y))
                if len(x) == len(y):
                    d = x - y
                    print(
                        "A-B min median max (s)",
                        *(f"{v:.6f}" for v in (min(d), np.median(d), max(d))),
                    )
                    print("within 2 ms", np.count_nonzero(abs(d - 2093.46) <= 0.002))


def by_delay(pa, pb, lag, radius):
    # For each possible initial detection pair, hold that delay fixed.
    # A and B peaks are separated by >=900 samples within a tag.
    shifts = pb[None, :] - pa[:, None]
    for i, j in zip(*np.where(abs(shifts - lag) <= 1800)):
        rows, cols = np.where(abs(shifts[i:, j:] - shifts[i, j]) <= radius)
        if len(rows) < 5:
            continue
        x, y = pa[i + rows[:5]], pb[j + cols[:5]]
        dx, dy = np.diff(x), np.diff(y)
        if (
            min(dx) >= 900
            and min(dy) >= 900
            and max(dx) <= 45000
            and max(dy) <= 45000
            and max(abs(dx - dy)) <= 120
            and audio.fast(x) == audio.fast(y)
        ):
            yield x, y


def tracks(root, p):
    with (HERE / "peaks.csv").open() as f:
        previous = [r for r in csv.DictReader(f) if r["low_Hz"] == "3000"]
    for a, b, delta in audio.PAIRS:
        references = {}
        marks = audio.labels(root, a)[0]
        for r in previous:
            row = int(r["A_row"])
            if r["A"] == a and (r["references"] == "1" or (a, row) == ("a16", 7)):
                references[row] = (
                    marks[row][:5],
                    np.array([int(r[f"peak{k}"]) for k in range(1, 6)]),
                )
        lag = {"a15": 1191, "a16": -18275}[a] * 60  # from both.txt
        assert abs(lag - delta) <= 1800
        for radius in (30, 60, 120):
            windows = list(by_delay(p[a], p[b], lag, radius))
            controls = [
                len(list(by_delay(p[a], p[b], lag + q * 15000, radius)))
                for q in both.OFFSETS
            ]
            recovered = [
                row
                for row, (t, u) in references.items()
                if any(both.near(x, t) and both.near(y, u) for x, y in windows)
            ]
            print(
                a,
                b,
                "radius n fast max_control recovered_A_rows",
                radius,
                len(windows),
                sum(audio.fast(x) for x, _ in windows),
                max(controls),
                recovered,
            )
            if a == "a16":
                t, u = references[7]
                for x, y in windows:
                    if abs(x[0] - t[0]) <= 120 and abs(y[0] - u[0]) <= 120:
                        print(
                            "row7 same start",
                            radius,
                            "A",
                            *x,
                            "B",
                            *y,
                            "spread_samples",
                            np.ptp(y - x),
                        )


def isolated(root):
    with (HERE / "matches.csv").open() as f:
        for r in csv.DictReader(f):
            if r["disjoint"] != "1" or r["isolated_both"] != "1":
                continue
            for side in "AB":
                book = xlrd.open_workbook(str(audio.path(root, r[side], "xls")))
                sheet = book.sheet_by_index(0)
                peaks = [int(r[f"{side}{k}"]) for k in range(1, 6)]
                print(r[side], peaks[0], "peak/row/click", end="")
                for line in range(1, sheet.nrows):
                    marks = [v for v in sheet.row_values(line)[4:] if v != ""]
                    for j, m in enumerate(marks, 1):
                        for i, t in enumerate(peaks, 1):
                            if abs(round(m * audio.FS) - t) <= 120:
                                print(f" {i}/{line + 1}/{j}", end="")
                print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    with (HERE / "detections.csv").open() as f:
        rows = list(csv.DictReader(f))
    p = {
        s: np.array([int(r["sample"]) for r in rows if r["file"] == s])
        for a, b, _ in audio.PAIRS
        for s in (a, b)
    }
    tracks(root, p)
    isolated(root)
    diagnostic_clock(root)


if __name__ == "__main__":
    main()
