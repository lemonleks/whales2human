"""Independent count using connected components and explicit 60-s windows."""

import csv
import math
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat
from scipy.ndimage import find_objects, label

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from return_to_rest import inputs  # file pins and attachment bounds only


def median_gate(q):
    medians = np.median(sliding_window_view(q, 60), axis=1)
    return abs(medians) > 50


def selected(gate, off, i):
    runs = [s for (s,) in find_objects(label(gate)[0]) if s.stop - s.start >= 180]
    left = right = -1000
    for s in runs:
        if s.start - right > 120:
            if right > i:
                break
            left = s.start
        right = s.stop
    return left <= i < right < off and right - left >= 300


def duration(p, q, k, first):
    # Count back directly. A signed run can never cross a direction switch.
    j = k
    while (
        j > first
        and 2 < p[j - 1] < 40
        and abs(q[j - 1]) > 50
        and q[j - 1] * q[k - 1] > 0
    ):
        j -= 1
    return k - j


def check(table, folder):
    files, wear, _ = inputs(table, folder)
    with table.open() as handle:
        calls = [
            (line, row)
            for line, row in enumerate(csv.DictReader(handle), 2)
            if row["Tag"][2:] in files
            and float(row["Focal"]) == 0
            and row["Whale"] != "1"
        ]
    total = np.zeros((3, 4), int)
    by_day = {}
    for tag, path in files.items():
        data = loadmat(path, variable_names=["p", "pitch", "fs"])
        assert data["fs"].item() == 10
        n = data["p"].size // 10
        p = data["p"].flatten()[: 10 * n : 10]
        q = np.rad2deg(data["pitch"].flatten()[: 10 * n : 10])
        on, off = wear[tag]
        first, end = on + 30, off - 30
        counts = by_day.setdefault(tag[:3], [0, 0, 0, 0, 0])
        for line, r in calls:
            if r["Tag"] != "sw" + tag:
                continue
            assert (
                float(r["nClicks"]) >= 3
                and float(r["ICI1"]) > 0
                and float(r["ICI2"]) > 0
            )
            counts[0] += 1
            k = math.floor(float(r["TsTo"]))
            if not first + 60 <= k <= end:
                continue
            counts[1] += 1
            past = duration(p, q, k, first)
            counts[2] = max(counts[2], past)
            if past >= 60:
                counts[3] += 1
                t = 1 + math.floor(
                    math.fsum(float(r[x]) for x in ("TsTo", "ICI1", "ICI2"))
                )
                held = t <= end and duration(p, q, t, first) >= 60 + t - k
                counts[4] += int(held)
                print("line", line, "held at issue", held)

        shallow = (2 < p) & (p < 40)
        original = np.pad(median_gate(q), (30, 29)) & shallow
        for t in range(30, end - 209, 30):
            age = duration(p, q, t, first)
            if age < 60:
                continue
            band = np.searchsorted([180, 300], age, side="right")
            hit = selected(original, off, t - 1)
            total[band, 0] += 1
            total[band, 1] += int(hit)
            if not hit:
                continue
            for col, width in enumerate([180, 10], 2):
                start, stop = t + 5, t + 5 + width
                # Only medians whose 60 samples touch the change need redoing.
                piece = q[start - 59 : stop + 59].copy()
                piece[59 : 59 + width] = 0
                gate = original.copy()
                cells = slice(start - 29, stop + 30)
                gate[cells] = median_gate(piece) & shallow[cells]
                total[band, col] += int(not selected(gate, off, t - 1))
    print("day other covered max_prior_s full_minute held")
    for day in sorted(by_day):
        print(day, *by_day[day])
    print("trials counted lost180 lost10")
    for row in total:
        print(*row)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
