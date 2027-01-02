"""Recompute held losses independently using the #1112 selection."""
import hashlib
import math
import runpy
import sys
from pathlib import Path
from statistics import mean
from scipy.io import loadmat


def records(selector, csv, folder):
    digest = "fd7c131b8db9eef40b94351f3b587e2e763618162232e9cb3fd5afe60f191a4d"
    if hashlib.sha256(selector.read_bytes()).hexdigest() != digest:
        raise ValueError("Check #1112 selector")
    src = runpy.run_path(str(selector))
    depth = {}
    for day, left, right, t, u, i, j in src["select"](csv):
        series = []
        for tag, sec in ((left, t), (right, u)):
            if tag not in depth:
                path = folder / f"sw{day[2:4]}_{tag}prh10.mat"
                src["verify"](path, src["HASHES"][tag])
                mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
                assert mat["fs"] == 10
                depth[tag] = mat["p"]
            lo = math.ceil(sec*10)-160
            hi = lo+320
            if (lo < 0 or hi > min(len(depth[tag]), 10*src["STOP"].get(tag, 999999))-300
                    or lo <= 10*src["BREAK"].get(tag, -1) < hi
                    or not all(map(math.isfinite, depth[tag][lo:hi]))):
                print("excluded", i, j)
                break
            series.append([math.fsum(depth[tag][k:k+10]) for k in range(lo, hi, 10)])
        else:
            for offset in (-12, 0, 12):
                def state(k):
                    x = 16+offset+k
                    return tuple(s[x+1] > s[x] for s in series)
                yield day, offset == 0, state(-4), state(-2), state(2)


def compare(data, dates, pre):
    gains = []
    for d in dates:
        train = [r for r in data if r[0] in dates and r[0] != d]
        test = [r for r in data if r[0] == d]
        k = 2 if pre else 3

        def loss(r, cue):
            matched = [z[k+1] for z in train if z[k] == r[k] and (not cue or r[1] == z[1])]
            return -math.log2((2*matched.count(r[k+1])+1)/(2*len(matched)+4))

        def average(cue, flag):
            return mean(loss(z, cue) for z in test if z[1] == flag)

        rc, rr = average(False, True), average(False, False)
        cc, cr = average(True, True), average(True, False)
        gains.append((rc+rr-cc-cr)/2)
        print(d, len(test)//3, (rc+rr)/2, (cc+cr)/2, gains[-1], cc, cr)
    return mean(gains)


if __name__ == "__main__":
    data = list(records(*map(Path, sys.argv[1:])))
    dates = sorted({x[0] for x in data})
    assert len(dates) >= 3
    for omit in [None]+dates:
        for pre in (False, True):
            score = compare(data, [d for d in dates if d != omit], pre)
            print("omit, pre, gain", omit, pre, score)
