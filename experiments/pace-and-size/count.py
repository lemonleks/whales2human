"""Does the pace of its clicks tell how large a sperm whale is? The count of plan.md

    python3 count.py ROWS.csv [strict] [RECORDER,RECORDER ...]        rows from rows.py, each further word is one place: recorders taken together

strict: only rows in which the upper hydrophone alone and the three level ones give the spacing as well, and no peak from 9 to 12.4 ms is higher"""

import csv
import datetime
import sys

import numpy as np

LARGE = 5.0  # ms between the pulses: 12.0 m by Growcott 2011, 12.1 m by Gordon 1991
FAST, SLOW = 0.6, 0.8  # s between clicks: the classes of Westell 2024
SOON, LATE, SIDE, SAME = 600, 3900, 8.0, 0.1  # read again after 10 to 65 minutes, within 8 degrees, within .1 ms
CLASS = ("social group", "midsize", "adult male")


def load(path, strict=False):
    keep = {}
    for r in csv.DictReader(open(path)):
        try:
            v = [float(r[k]) for k in ("bearing", "interval", "steady", "uneven", "pulses", "fit")]
        except ValueError:  # something could not be read
            continue
        if strict and not (r["upper"] and abs(float(r["upper"]) - v[4]) <= 0.12 and abs(float(r["level"]) - v[4]) <= 0.08 and float(r["beyond"]) < 1):
            continue
        if v[5] >= 70 and v[2] >= 60 and 0.5 <= v[3] < 10:
            t = datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
            keep.setdefault(r["recorder"], []).append((t, v[0], v[1], v[4]))
    return {k: np.array(sorted(v)) for k, v in keep.items()}


def links(a, first=SOON, last=LATE):
    """Pairs of rows from one side, so many seconds apart, and which of them agree in the spacing. 10 to 65 minutes apart these are one whale by the rule. 3 to 30 days apart they
    are not. A recorder, a floor or a layer below it that gave one spacing for one side would make them agree all the same"""
    t, b, _, p = a.T
    i, j = np.triu_indices(len(a), 1)
    m = (t[j] - t[i] >= first) & (t[j] - t[i] <= last) & (abs((b[i] - b[j] + 180) % 360 - 180) <= SIDE)
    return i[m], j[m], abs(p[i] - p[j])[m] <= SAME


def visits(a):
    """Rows that hang together are one visit of one whale: middle of its pace, of its spacing, and when it began"""
    root = np.arange(len(a))
    linked = np.zeros(len(a), bool)
    for i, j, same in zip(*links(a)):
        if not same:
            continue
        linked[[i, j]] = True
        x, y = root[i], root[j]
        root[root == max(x, y)] = min(x, y)
    return np.array([(a[g, 0].min(), np.median(a[g, 2]), np.median(a[g, 3]), len(g)) for r in np.unique(root[linked]) for g in [np.flatnonzero(root == r)]]).reshape(-1, 4)


def share(large, week, draws=10000):
    """Share of the large ones with its 95% interval, whole weeks drawn"""
    if not len(large):
        return "none"
    g, n = np.unique(week, return_inverse=True)
    a, b = np.bincount(n, large), np.bincount(n)
    k = np.random.default_rng(27).integers(len(g), size=(draws, len(g)))
    low, high = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
    return f"{large.mean():.0%} ({low:.0%} to {high:.0%}) of {len(large)} visits in {len(g)} weeks"


def place(name, data):
    rows, v, week, soon, later = 0, [], [], [], []
    for k, r in enumerate(name.split(",")):
        a = data.get(r, np.zeros((0, 4)))
        x = visits(a)
        rows += len(a)
        soon.append(links(a)[2])
        later.append(links(a, 3 * 86400, 30 * 86400)[2])
        v, week = [*v, *x], [*week, *(x[:, 0] // 604800 + 1e6 * k)]
    soon, later = np.concatenate(soon), np.concatenate(later)
    print(f"\n{name}: {rows} whales with a clear spacing. From one side 10 to 65 minutes apart {soon.sum()} of {len(soon)} pairs agree within {SAME} ms, 3 to 30 days apart {later.sum()} of {len(later)}")
    if len(v) < 5:
        return print("  fewer than five visits")
    v, week = np.array(v), np.array(week)
    kind, large = np.where(v[:, 1] <= FAST, 0, np.where(v[:, 1] < SLOW, 1, 2)), v[:, 2] >= LARGE
    for c in range(3):
        print(f"  '{CLASS[c]}' by the pace: 12 m or longer are {share(large[kind == c], week[kind == c])}")
    print(f"  the same with 0.65 s as the limit of a social group: {share(large[v[:, 1] <= 0.65], week[v[:, 1] <= 0.65])}")
    if large.sum():
        print(f"  the {large.sum()} large whales: " + ", ".join(f"{np.mean(kind[large] == c):.0%} '{CLASS[c]}'" for c in range(3)))
    q = np.percentile(v[:, 2], [10, 50, 90])
    print("  spacing, 10, 50 and 90%: " + ", ".join(f"{x:.2f}" for x in q) + " ms, length " + ", ".join(f"{1.257 * x + 5.736:.1f}" for x in q) + " m")


if __name__ == "__main__":
    strict = sys.argv[2:3] == ["strict"]
    data = load(sys.argv[1], strict)
    for name in sys.argv[2 + strict :] or sorted(data):
        place(name, data)
