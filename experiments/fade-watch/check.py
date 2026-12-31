"""Recount issues second by second, reading the two sources again."""

import csv
import sys
from itertools import permutations
from math import asin, ceil, degrees, floor, isfinite
from pathlib import Path
from statistics import median

from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import watch

# Bounds and offsets transcribed from plan, independently of watch.VIEWS.
days = [
    ("14_119", [(697, 33363, 0), (0, 31572, 1870.16075)]),
    ("15_078", [(0, 35538, 0), (642, 18930, 1224.2239), (0, 16346, 2466.8383)]),
    ("15_090", [(0, 36851, 0), (0, 32423, 1449.715)]),
    ("15_091", [(6433, 31504, 0), (5373, 29500, 2000.202)]),
    ("16_133", [(0, 22222, 0), (2343, 16260, 109.238)]),
]
faults = {
    "119a": [(0, 2)],
    "119b": [(0, 2), (1021, 1022), (2819, 2820)],
    "078a": [(0, 2), (3999, 4000)],
    "078b": [(3523, 3528)],
    "090b": [(0, 2)],
    "091b": [(0, 2)],
    "133a": [(0, 2)],
    "133b": [(8404, 8406)],
}


def outcome(key, time):
    p, fs, acc = sensors[key]
    if time + 330 >= len(p) or any(not isfinite(x) for x in p[time : time + 331]):
        return "-"
    for c in range(time + 1, time + 301):
        if p[c] < 10:
            continue
        if not all(x >= 10 for x in p[c : c + 31]) or not any(x >= 30 for x in p[c : c + 31]):
            return "x"
        for row in axes:
            if row[0][-4:] == key and float(row[1]) <= c - 3 and float(row[2]) >= c:
                f = list(map(float, row[6:9]))
                pitch = [[], [], []]
                for i in range(floor(fs * (c - 3)), ceil(fs * c)):
                    if i / fs < c - 3:
                        continue
                    v = acc[i].tolist()
                    norm = sum(x * x for x in v) ** 0.5
                    if not norm or not isfinite(norm):
                        return "?"
                    dot = sum(x * y for x, y in zip(f, v)) / norm
                    pitch[floor(i / fs) - c].append(degrees(asin(max(-1, min(dot, 1)))))
                return "n" if any(median(x) > -5 for x in pitch) else "+"
        return "?"
    return "."


def scan(B, R, delta, local):
    p, q = sensors[B][0], sensors[R][0]
    off = 0 if local else delta
    stream = sorted(
        (end + off, start + off, count)
        for start, end, own, count in lists[B if local else R]
        if own == int(not local)
    )
    history = []
    b = None
    used = False
    for t in range(1, len(p)):
        if not p[t] < 10:
            b = None
        elif p[t - 1] >= 10:
            b, used = t, False
        j = floor(t - delta)
        if b is None or t - b < 300 or p[t] - p[t - 30] >= 3 or j < 300 or j >= len(q):
            continue
        if not all(map(isfinite, q[j - 300 : j + 1])):
            continue
        state = (q[j] < 2, q[j] < 10, sum(x >= 2 for x in p[t - 299 : t + 1]) >= 150)
        history.append((t, b, state))
        if used:
            continue
        fired = False
        for e, s, n in reversed(stream):
            if e > t:
                continue
            if e > t - 300 or e < b or e <= t - 301:
                break
            if local or not any(abs(u - s) <= 1 and f == 1 and k == n and v <= t for u, v, f, k in lists[B]):
                fired = True
                break
        if not fired:
            continue
        used = True
        nr = sum(t - 300 < v + delta <= t for u, v, f, k in lists[R])
        nb = sum(t - 300 < v <= t for u, v, f, k in lists[B])
        best = (float("inf"), None)
        for w, a, st in history:
            if w > t - 330 or a == b or st != state:
                continue
            age = abs(t - b - w + a)
            depth = abs(p[w] - p[t])
            rate = abs((p[w] - p[w - 30]) - (p[t] - p[t - 30]))
            if age <= 60 and depth <= 2 and rate <= 2:
                best = min(best, (age / 60 + depth / 2 + rate / 2, w))
        w = best[1]
        yield (
            B,
            R,
            b,
            t,
            nr,
            nb,
            outcome(B, t),
            w,
            outcome(B, w) if w else "-",
            outcome(R, j) if q[j] < 10 else "deep",
        )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = watch.read(root)  # pin check and comparison only
    with open(root / "S19A.csv", encoding="latin1") as source:
        table = list(csv.DictReader(source))
    with open("experiments/nose-axis/stays.csv") as f:
        axes = list(csv.reader(f))[1:]
    for local in (False, True):
        recount = []
        for date, views in days:
            sensors, lists, lag = {}, {}, {}
            for letter, (a, b, offset) in zip("abc", views):
                tag = "sw" + date + letter
                key = tag[-4:]
                lag[key] = offset
                mat = loadmat(
                    next((root / "S06").glob(tag + "prh*.mat")),
                    squeeze_me=True,
                    variable_names=["p", "A", "fs"],
                )
                fs = mat["fs"]
                p = [float("nan")] * a + [float(mat["p"][int(i * fs)]) for i in range(a, b)]
                for left, right in faults.get(key, []):
                    for i in range(left, right + 1):
                        p[i] = float("nan")
                sensors[key] = p, fs, mat["A"]
                lists[key] = []
                for m in table:
                    if m["Tag"][-4:] == key:
                        s = float(m["TsTo"])
                        e = s + float(m["Duration"])
                        if a <= s <= e < b:
                            lists[key].append((s, e, float(m["Focal"] or -1), int(float(m["nClicks"]))))
            for B, R in permutations(sensors, 2):
                recount.extend(scan(B, R, lag[R] - lag[B], local))
        result = watch.replay(data, local)
        main = [(r.B, r.R, r.b, r.t, r.r, r.l, r.y, r.w, r.control, r.partner) for r in result]
        assert sorted(recount) == sorted(main)
        assert len(main) == (21 if local else 10)
        print("Rebuilt", len(main), "issues, mark counts, first outcomes and controls.")
