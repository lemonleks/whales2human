"""Recount the exposed T-4413 review table. No post-call motion is scored."""
from collections import Counter, defaultdict
from math import ceil, isfinite
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

CUT = {"090a": 36851, "090b": 32480, "091a": 31520, "091b": 29540, "133b": 16260}
QUOTA = {"061": 3, "085": 1, "090": 8, "091": 3, "100": 2, "103": 2, "133": 2}


def seconds(folder, tag):
    if tag != "133b":
        p, rate = audit.depth(folder, "sw"+tag), 10
    else:
        f = audit.pinned(folder / "sw16_133bprh13.mat",
                         "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3")
        mat = loadmat(f, variable_names=["p", "fs"])
        rate = float(mat["fs"].item())
        assert rate == 12.5
        p = mat["p"].ravel().astype(float)
        # tools/s06.py initial and later pressure faults, one second of padding.
        ok = np.ones(len(p), bool)
        for a, b in [(0, 4.6), (70.5, 73.9), (8405, 8405), (20459.7, 20463.1)]:
            ok[max(0, round(a*rate)-round(rate)):round(b*rate)+round(rate)+1] = False
        p[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), p[ok])
    n = int((min(len(p), int(CUT[tag]*rate))-1)/rate)
    return p[np.rint(np.arange(n)*rate).astype(int)]


def covered(tag, start, end, bounds):
    on, off = bounds[tag]
    return on <= start and end < off and not (tag == "091a" and start <= 6432 <= end)


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    marks = audit.rows(table, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    links = audit.rows(audit.ROOT / "tools/coda-pairs.csv",
                       "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    wear = audit.rows(audit.ROOT / "experiments/behaviour-labels/deployments.csv",
                      "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    bounds = {r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in wear}
    tag, t, z, role = {}, {}, {}, {}
    lists = defaultdict(list)
    for i, row in enumerate(marks, 2):
        tag[i] = row["Tag"].strip()[2:]
        lists[tag[i]].append(i)
        t[i] = float(row["TsTo"])
        z[i] = t[i] + float(row["Duration"])
        role[i] = row["Focal"].strip()
    partner, copies, anchors = defaultdict(set), defaultdict(set), defaultdict(list)
    for row in links:
        if row["table"] != "S19A":
            continue
        x, y = int(row["line"]), int(row["other_line"])
        assert (tag[x], tag[y]) == (row["tag"][2:], row["other_tag"][2:])
        for i, j in [(x, y), (y, x)]:
            partner[tag[i]].add(tag[j])
            copies[i].add(j)
            anchors[tag[i]].append((t[i]-z[j], z[i]-t[j]))
    linked = {g[:3] for g in partner} & QUOTA.keys()
    assert linked == {"090", "091", "133"}
    assert {g for g in lists if g[:3] in {"090", "091"}} == set(CUT)-{"133b"}

    surface = {}
    for g in CUT:
        p = seconds(folder, g)
        last = 0.
        for i in sorted(lists[g], key=lambda k: (t[k], z[k], role[k] == "1.0", k)):
            if z[i] >= len(p):
                continue
            end = ceil(z[i])
            gap = t[i]-last
            last = max(last, z[i])
            if role[i] == "1.0" or gap < 1800 or end+1080 >= len(p):
                continue
            if g == "133b" and i not in (3753, 3827):
                continue
            if (p[:end+1] >= 200).any():
                assert isfinite(p[end])
                surface[i] = bool(p[end] <= 22.5)
    # A superset filling the published quota determines that day's membership.
    assert Counter(tag[i][:3] for i in surface) == {d: QUOTA[d] for d in linked}
    assert {i for i in surface if tag[i][:3] == "133"} == {3753, 3827}

    classes = defaultdict(list)
    full = []
    for i in surface:
        g = tag[i]
        h, = partner[g]
        pad = .4 + .000020*max(bounds[g][1], bounds[h][1]) + (11.23 if g[:3] == "091" else 0)
        low = min(a for a, _ in anchors[g])-pad
        high = max(b for _, b in anchors[g])+pad
        left, right = t[i]-360, ceil(z[i])+360
        near = {j for j in lists[h] if t[j]+low <= right and z[j]+high >= left}
        if copies[i]:
            j, = copies[i]
            assert j in near and copies[j] == {i} and role[i] == "0.0" and role[j] in {"0.0", "1.0"}
            classes["credited" if role[j] == "1.0" else "both other"].append(i)
        else:
            assert not near, "Unlinked entry has a nearby mark under an allowed clock shift"
            classes["no nearby mark"].append(i)
            full.append(covered(g, left, right, bounds) and covered(h, left-high, right-low, bounds))
    print("entries / at surface")
    for label in ["credited", "both other", "no nearby mark"]:
        ids = classes[label]
        print(label, len(ids), sum(surface[i] for i in ids))
    print("no linked tag that day", sum(QUOTA.values())-len(surface), 9-sum(surface.values()))
    same = classes["both other"]
    print("both other dates", len({tag[i][:3] for i in same}))
    print("both other distinct linked pairs / among surface entries",
          len({min(i, *copies[i]) for i in same}),
          len({min(i, *copies[i]) for i in same if surface[i]}))
    print("no nearby mark, both wear windows covered without known skip", sum(full), "of", len(full))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
