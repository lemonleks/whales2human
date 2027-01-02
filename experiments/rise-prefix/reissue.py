"""Reissue at the last pre-start tick. Check primary results by direct scans."""
from collections import Counter
from math import ceil, floor
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rise


def first(z, i):
    n, prev = 0, 0
    for k in range(i+1, i+301):
        d = z[i]-z[k]
        side = int(d >= 2)-int(d <= -2)
        n = n+1 if side == prev else 1
        if side and n >= 10:
            return side, k
        prev = side
    return 0, None


def flag(z, j):
    return any(z[k]-z[j] >= .5 for k in range(j-100, j+1))


def verify(z, i, j):
    side, e = first(z, i)
    assert (side, e) == rise.crossing(z, i)
    for k in (j-100, j, i):
        value = rise.prefix(z[:k+1], k)
        assert value == rise.prefix(z, k)
        assert (value >= .5) == flag(z[:k+1], k)
    if side == 1:
        for k in (j-100, i, *range(j-10, j+11)):
            diffs = z[k-100:k+1,None]-z[None,k:e+1]
            lower = diffs.min(axis=1).max()
            assert lower == rise.retained(z, k, e)
            for cut in (.25, .5, 1):
                assert (lower >= cut) == np.any(np.all(diffs >= cut, axis=1))
    return side


def metric(rows):
    tags = Counter(r[0] for r in rows)
    dates = Counter(t[:-1] for t in tags)
    result = np.zeros(len(rows[0][2]))
    for tag, side, labels in rows:
        weight = 1/(len(dates)*dates[tag[:-1]]*tags[tag])
        result += weight*(np.array(labels) == (side == 1))
    return rise.fmt(result)


def detail(name, rows):
    print(name, "n, up, down", len(rows), sum(r[1] == 1 for r in rows),
          sum(r[1] == -1 for r in rows), "accuracy", metric(rows))


def main(root):
    z = np.zeros(450)
    z[150] = .5
    z[311:321] = -2
    assert verify(z, 300, 220) == 1 and rise.retained(z, 220, 320) == .5
    z[250] = .5
    assert verify(z, 300, 220) == 1 and rise.retained(z, 220, 320) == 0
    primary, new, common_i, common_j = [], [], [], []
    for full, tag, tr, calls, bad, cases in rise.inputs(root):
        z = tr.z
        old = {}
        for r in cases:
            if r[1] != tag:
                continue
            line = int(r[2])
            mark = calls[line]
            a = float(mark["TsTo"])
            j = ceil(a*10)-1
            i = floor((a+float(mark["Duration"]))*10)
            side = verify(z, i, j)
            old[line] = i, side
            primary.append((full, side, (flag(z, j-100), flag(z, j), flag(z, i), False)))
        slots = sorted((ceil(float(m["TsTo"])*10)-1, line) for line, m in calls.items()
                       if m["Tag"] == tag and m["Focal"] and float(m["Focal"]) == 0
                       and float(m["nClicks"]) >= 3)
        last = -600
        flow = Counter()
        for j, line in slots:
            if line in bad:
                flow["suspect"] += 1
                continue
            if not tr.covered((j-300)/10, j/10):
                flow["history"] += 1
                continue
            past = z[j-300:j+1:10]
            if min(past) < 10 or max(past) > 400 or np.ptp(past) > 2:
                flow["moving-or-band"] += 1
                continue
            if j-last < 600:
                flow["spacing"] += 1
                continue
            last = j
            if not tr.covered(j/10, (j+300)/10):
                flow["follow"] += 1
                continue
            side, e = first(z, j)
            assert (side, e) == rise.crossing(z, j)
            p = (flag(z, j-100), flag(z, j), False)
            new.append((full, side, p))
            flow["kept"] += 1
            print("start", full, line, int(line in old), side, *map(int, p[:2]))
            if line in old:
                i, later = old[line]
                two = (p[1], flag(z, i))
                common_j.append((full, side, two))
                common_i.append((full, later, two))
                if side != later:
                    print("changed side", line, side, later)
        assert sum(flow.values()) == len(slots)
        print("flow", full, len(slots), dict(flow))
    detail("original", primary)
    detail("reissued", new)
    for day in sorted({t[:-1] for t, _, _ in new}):
        detail("omit "+day, [r for r in new if r[0][:-1] != day])
    detail("shared outcome j", common_j)
    detail("shared outcome i", common_i)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
