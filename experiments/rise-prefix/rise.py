"""Retained and prefix rises in the fixed #5159 windows."""
from collections import defaultdict
from hashlib import sha256
from math import ceil, floor
from pathlib import Path
import re
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "still-bouts"))
import score as parent


def inputs(root):
    manifest = (E / "still-bouts/result.txt").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(manifest).hexdigest() == "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa"
    cases = [s.split() for s in manifest.decode().splitlines() if s.startswith("case sw") and s.split()[3] == "0"]
    tags = {r[1] for r in cases}
    pins = (E / "still-listener-coda/plan.md").read_text(encoding="utf8")
    paths = {}
    for file, digest in re.findall(r"`((?:S06/)?[^\s`]+\.(?:csv|mat))` \| `([a-f0-9]{64})`", pins):
        if file.endswith(".csv"):
            tag, path = "calls", root / "S19A" / file
        else:
            path = root / file
            tag = "sw"+parent.s06.tag_of(path)[5:]
            if tag not in tags:
                continue
        assert sha256(path.read_bytes()).hexdigest() == digest
        paths[tag] = path
    calls = dict(enumerate(parent.table(paths.pop("calls")), 2))
    deployment = {r["tag"]: r for r in parent.table(E / "behaviour-labels/deployments.csv")}
    bad = {int(r["line"]) for r in parent.table(E / "s19a-rows/rows.csv")}
    assert set(paths) == tags and len(tags) == 10 and len(cases) == 38
    for tag, path in sorted(paths.items()):
        full = parent.s06.tag_of(path)
        tr = parent.Track(path, deployment[full])
        assert tr.fs == 10
        yield full, tag, tr, calls, bad, cases


def sample(root):
    for full, tag, tr, calls, bad, cases in inputs(root):
        for r in cases:
            if r[1] != tag:
                continue
            line = int(r[2])
            mark = calls[line]
            assert line not in bad and mark["Tag"] == tag and float(mark["Focal"]) == 0
            assert float(mark["nClicks"]) >= 3
            start = float(mark["TsTo"])
            end = start+float(mark["Duration"])
            assert tr.covered(end-30, end+30) and tr.history(end) == "still"
            assert abs(tr.at(end)-tr.at(end-30)-float(r[6])) < 1e-6
            assert abs(tr.at(end+30)-tr.at(end)-float(r[7])) < 1e-6
            i, j = floor(10*end), ceil(10*start)-1
            if j-200 < floor(10*(end-30)) or i+300 > floor(10*(end+30)):
                print("abstain", full, line)
                continue
            yield full, line, r[4] == "1", r[5] == "1", tr.z, i, j


def crossing(z, i):
    path = z[i+1:i+301]-z[i]
    w = np.lib.stride_tricks.sliding_window_view(path, 10)
    found = np.flatnonzero((w.min(1) >= 2) | (w.max(1) <= -2))
    if not len(found):
        return 0, None
    k = int(found[0])
    return int(np.sign(-path[k])), i+k+10


def prefix(z, j):
    return max(z[j-100:j+1])-z[j]


def retained(z, j, e):
    assert j <= e
    return max(z[j-100:j+1])-max(z[j:e+1])


def fmt(values):
    return " ".join(f"{x:.6f}" for x in values)


def report(name, rows):
    up = [r for r in rows if r[2] == 1]
    print(name, "cases, up, down", len(rows), len(up), sum(r[2] == -1 for r in rows))
    if up:
        v = np.array([r[-1] for r in up])
        for cut in (.25, .5, 1):
            print("retained", cut, *(v >= cut).sum(axis=0),
                  "dates", len({r[0][:-1] for r in up if r[-1][1] >= cut}))
    by_tag, by_day = defaultdict(list), defaultdict(list)
    for tag, line, side, predictions, _ in rows:
        by_tag[tag].append(np.array(predictions) == (side == 1))
    for tag, scores in by_tag.items():
        by_day[tag[:-1]].append(np.mean(scores, axis=0))
    print("accuracy", fmt(np.mean([np.mean(x, axis=0) for x in by_day.values()], axis=0)))
    if name == "all":
        for k in range(4):
            print("confusion", k, *[sum(r[3][k] == pred and (r[2] == 1) == truth for r in rows)
                                     for pred, truth in ((1, 1), (1, 0), (0, 1), (0, 0))])
        for day, values in sorted(by_day.items()):
            print("date", day, fmt(np.mean(values, axis=0)))


def main(root):
    sets = defaultdict(list)
    for tag, line, clear, still, z, i, j in sample(root):
        side, e = crossing(z, i)
        times = (j-100, j, i)
        pred = [int(prefix(z, k) >= .5) for k in times]+[0]
        kept = []
        if side == 1:
            kept = [retained(z, k, e) for k in times]
            kept.append(min(retained(z, k, e) for k in range(j-10, j+11)))
        print("case", tag, line, side, *pred[:3], fmt(kept) if kept else "-")
        row = tag, line, side, pred, kept
        sets["all"].append(row)
        if clear:
            sets["clear"].append(row)
        if still:
            sets["still"].append(row)
    for name, rows in sets.items():
        report(name, rows)
    for day in sorted({r[0][:-1] for r in sets["all"]}):
        report("omit "+day, [r for r in sets["all"] if r[0][:-1] != day])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
