"""Where the files of the Slope array end, and how the noise changes at the end of every track. Compares no two whales.

    python tables.py CLICKS FOLDER      CLICKS: folder of fetch_scan.py. FOLDER: with whales-slope2018.csv. Writes edges- and rise-slope2018.csv there"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "joint-silence"))
from joint_silence import start


def main(clicks, folder):
    F = sorted(p for p in Path(clicks).glob("SHRU*.npz") if not p.name.endswith(".tmp.npz"))
    a = np.array([start(p.stem[5:]) for p in F])
    noise, rows = {}, []
    for i, p in enumerate(F):
        with np.load(p) as z:
            noise[p.stem[5:]] = z["noise"][:, 1]
            seconds = int(z["seconds"])
        end = a[i] + seconds
        rows.append((p.stem[5:], int(min([end, *a[a > a[i] + 1][:1]])), seconds))
    with open(f"{folder}/edges-slope2018.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "end", "seconds"])
        w.writerows(rows)
    with open(f"{folder}/whales-slope2018.csv", newline="") as g, open(f"{folder}/rise-slope2018.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["whale", "before", "after", "rise"])
        for q in csv.DictReader(g):
            e, n = int(float(q["last"]) - start(q["file"])), noise[q["file"]]
            b, c = (20 * np.log10(np.median(n[max(0, e + k):e + k + 30])) if e + k + 30 <= len(n) else np.nan for k in (-120, 60))
            w.writerow([q["whale"], f"{b:.2f}", f"{c:.2f}", f"{c - b:.2f}"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
