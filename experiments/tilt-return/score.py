"""T-5386. Predict a direction in the recipient tag frame."""
from collections import Counter
import csv
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E))
import paired_posture as parent

STOP = {"078a": 355700, "090b": 324550, "078c": 163460, "091a": 64320}


def inputs(root):
    with open(E / "s19a-rows/rows.csv") as f:
        omit = {int(r["line"]) for r in csv.DictReader(f)}
    with open(E / "nose-axis/stays.csv") as f:
        stays = [(r["tag"][5:], float(r["from_s"]), float(r["to_s"]))
                 for r in csv.DictReader(f) if r["tag"].startswith("sw15_")]
    calls = parent.swing["markers"](root / "S19A")
    return calls, omit, stays


def sensor(root, b):
    path = parent.swing["checked"](root / "S06", f"S06/sw15_{b}prh10.mat")
    d = loadmat(path, variable_names=["A", "fs"])
    assert d["fs"].item() == 10 and d["A"].shape[1] == 3
    return d["A"]


def angle(x, y):
    return np.degrees(np.arccos(np.clip(x @ y, -1, 1)))


def trial(data, t):
    vectors = []
    for k in (t-50, t, t+50):
        x = data[k-9:k+1].mean(axis=0)
        if not np.linalg.norm(x):
            return
        vectors.append(x / np.linalg.norm(x))
    old, now, actual = vectors
    arc = angle(now, old)
    if arc == 180:
        return
    theta = np.radians(arc)

    def error(weight):
        pred = now if not theta else (np.sin((1-weight)*theta)*now +
                                      np.sin(weight*theta)*old)/np.sin(theta)
        return angle(pred, actual)

    return error(.2), error(.4), error(0), .2*arc


def select(root):
    calls, omit, stays = inputs(root)
    for x, y, lag in parent.PAIRS:
        links = parent.links(calls[x], calls[y], lag, .5)
        for b in (x, y):
            data = sensor(root, b)
            pool = []
            flow = Counter()
            for left, right in links:
                a, v = (right, left) if b == x else (left, right)
                if a.role != "A":
                    continue
                if {a.line, v.line} & omit:
                    flow["listed"] += 1
                    continue
                pool.append((floor(10*(v.end+1)), v.line, a, v.start))
            last = -1000
            kept = []
            for t, line, a, start in sorted(pool):
                if t-last < 50:
                    flow["spacing"] += 1
                    continue
                last = t
                lo, hi = t-209, t+50
                if lo < 0 or hi >= min(len(data), STOP.get(b, len(data))) or t-100 >= start*10:
                    flow["clock"] += 1
                    continue
                if not any(tag == b and l <= lo/10 and hi/10 < r for tag, l, r in stays):
                    flow["stay"] += 1
                    continue
                if not np.isfinite(data[lo:hi+1]).all():
                    flow["missing"] += 1
                    continue
                now, early = trial(data, t), trial(data, t-150)
                if now is None or early is None:
                    flow["undefined"] += 1
                    continue
                kept.append((a.line, line, a.gaps[1] > a.gaps[0], now, early))
            print("flow", b, dict(flow), "kept", len(kept))
            for j, (u, v, slow, now, early) in enumerate(kept):
                h, change, hold, bound = now
                pred = change if slow else h
                roll = change if kept[j-1][2] else h
                values = [h, pred, hold, change, roll, h-pred,
                          (early[0]-early[1])*slow, bound*slow]
                print("case", b, u, v, int(slow), *("%.6f" % z for z in values))
                yield b, int(slow), values


def show(name, values):
    print(name, *("%.6f" % z for z in values))


def main(root):
    rows = list(select(root))
    print("unit n slow history cue hold always rotated gain earlier ceiling")
    dates = {}
    for n in (4, 3):
        for key in sorted({tag[:n] for tag, _, _ in rows}):
            part = [(s, v) for tag, s, v in rows if tag.startswith(key)]
            avg = np.mean([v for _, v in part], axis=0)
            show(f"{key} {len(part)} {sum(s for s, _ in part)}", avg)
            if n == 3:
                dates[key] = avg
    show("equal", np.mean(list(dates.values()), axis=0))
    for day in dates:
        show("omit-"+day, np.mean([v for d, v in dates.items() if d != day], axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
