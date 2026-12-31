"""T-1828 with references of similar and of equal size. Reads the saved output of experiments/personal-cycle/run.py.

    python3 -I matched.py OUTPUT

For each of the 26 cells every reference (own at the other depth, other whales at the same depth,
other whales at the other depth) is cut to at most the number of own cells, or all three to the smallest of the three pools,
averaged over all such cuts.
"""
import sys
from collections import defaultdict
from datetime import date
from itertools import combinations
from statistics import fmean, median

cells = defaultdict(list)
for line in open(sys.argv[1]):
    f = line.split()
    if f[0] == "source":  # row, next row, day, whale, type, log interval, deep, active, fast
        cells[f[3], f[4], f[5], f[7]].append(float(f[6]))
cells = {k: median(v) for k, v in cells.items()}
apart = lambda a, b: abs((date.fromisoformat(a) - date.fromisoformat(b)).days) > 1


def cut(pool, n, y):
    return fmean(abs(median(c) - y) for c in combinations(pool, n))


for rule in ("all cells", "at most as many as own", "all three equal"):
    loss, sizes = defaultdict(lambda: defaultdict(list)), []
    for (day, whale, kind, deep), y in cells.items():
        ref = [(w, z, v) for (d, w, k, z), v in cells.items() if k == kind and apart(d, day)]
        pools = ([v for w, z, v in ref if w != whale and z == deep],
                 [v for w, z, v in ref if w != whale and z != deep],
                 [v for w, z, v in ref if w == whale and z != deep])
        if not all(pools):
            continue
        own = len(pools[2]) if rule == "at most as many as own" else min(map(len, pools))
        n = [len(p) if rule == "all cells" else min(own, len(p)) for p in pools]
        loss[whale][day].append([cut(p, m, y) for p, m in zip(pools, n)])
        sizes.append([len(p) for p in pools])
    ids = {w: [fmean(fmean(r[i] for r in rows) for rows in days.values()) for i in range(3)]
           for w, days in loss.items()}
    total = [fmean(v[i] for v in ids.values()) for i in range(3)]
    print(f"{rule}: {len(sizes)} cells, {len(ids)} whales. Others same depth %.5f, others other "
          "depth %.5f, own other depth %.5f." % tuple(total),
          "Own better than others same / other depth:", sum(v[2] < v[0] for v in ids.values()),
          sum(v[2] < v[1] for v in ids.values()))
for rule in ("all cells", "as many as own same depth"):
    loss = defaultdict(lambda: defaultdict(list))
    for (day, whale, kind, deep), y in cells.items():
        own = [(z, v) for (d, w, k, z), v in cells.items()
               if w == whale and k == kind and apart(d, day)]
        same, other = ([v for z, v in own if (z == deep) == s] for s in (True, False))
        if same and other:
            every = [v for _, v in own]
            loss[whale][day].append([cut(same, len(same), y), cut(
                every, len(every) if rule == "all cells" else len(same), y)])
    total = [fmean(fmean(fmean(r[i] for r in rows) for rows in days.values())
                   for days in loss.values()) for i in range(2)]
    print(f"own history, {rule}: same depth %.5f, both depths together %.5f" % tuple(total))
print("cells in which a pool of others is smaller than the own pool:",
      sum(min(s[:2]) < s[2] for s in sizes))
print("reference cells, median:", *(median(s[i] for s in sizes) for i in range(3)),
      "own from one cell:", sum(s[2] == 1 for s in sizes))
