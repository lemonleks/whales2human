from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

path = Path(__file__).resolve().parents[1] / "rise-clock/results.txt"
data = path.read_bytes().replace(b"\r\n", b"\n")
if sha256(data).hexdigest() != "ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808":
    raise ValueError("Input changed")
tags = defaultdict(dict)
for line in data.decode().splitlines():
    if line.startswith("case sw"):
        _, tag, t, mark, side, _, _, b, c, l, _ = line.split()
        assert int(t) not in tags[tag]
        tags[tag][int(t)] = int(mark), int(side == "1"), F(b), F(c), F(l)

def terms(row, mode):
    mark, y, b, c, l = row
    d = {"C": c-b, "L": l-b, "marked": mark*(c-b), "unmarked": (1-mark)*(c-b)}[mode]
    return (b-y)**2, 2*(b-y)*d, d*d

def choose(rows, mode):
    ticks = sorted(rows)
    best = [(0, F(0), ()) for _ in range(len(ticks)+1)]
    for i in reversed(range(len(ticks))):
        t = ticks[i]
        n, slope, keys = best[bisect_left(ticks, t+3)]
        best[i] = min(best[i+1], (n-1, slope+terms(rows[t], mode)[1], (t,)+keys))
    return best[0][2]

def avg(rows):
    return tuple(map(mean, zip(*rows)))

def show(label, groups):
    base, slope, q = avg(avg(groups[k] for k in groups if k[:-1] == day)
                         for day in sorted({k[:-1] for k in groups}))
    w = min(F(1), -slope/(2*q)) if slope < 0 else F(0)
    print(label, *(f"{float(x):.9f}" for x in (base, slope, q, base+slope+q, w, w*(slope+w*q))))

same = (1, 1, F(".5"), F(".5"), F(".5"))
win = (1, 1, F(".5"), F(".8"), F(".5"))
assert choose({1:same, 2:win, 5:same}, "C") == (2, 5)
assert choose({1:same, 2:win, 5:same}, "L") == (1, 5)
assert choose({1:same, 2:win, 4:same}, "C") == (1, 4)
for mode in ("C", "L", "marked", "unmarked"):
    for spacing in ("all", "disjoint"):
        groups = {}
        print(mode, spacing, "tag n marks rises misses_B false_B misses_step false_step ticks_if_disjoint")
        for tag, rows in sorted(tags.items()):
            keys = sorted(rows) if spacing == "all" else choose(rows, mode)
            groups[tag] = avg(terms(rows[t], mode) for t in keys)
            counts = []
            for t in keys:
                m, y, b, c, l = rows[t]
                p = dict(C=c, L=l, marked=c if m else b, unmarked=b if m else c)[mode]
                counts.append((m, y, y*(b<.5), (1-y)*(b>=.5), y*(p<.5), (1-y)*(p>=.5)))
            print(tag, len(keys), *map(sum, zip(*counts)), *(keys if spacing == "disjoint" else []))
        print("group B slope quadratic step best_w best_minus_B")
        show("total", groups)
        for day in sorted({k[:-1] for k in groups}):
            show(day, {k:v for k,v in groups.items() if k[:-1] == day})
            show("-"+day, {k:v for k,v in groups.items() if k[:-1] != day})
