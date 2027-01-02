"""W02 order audit. No response, duration or maximum-depth labels."""
import ast
from collections import Counter, defaultdict
import csv
import hashlib
import math
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import sys

import numpy as np
from scipy.io import loadmat

DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
EVENTS = "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
PINS = "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
STAYS = "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"
READER = "7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139"


def checked(path, sha, text=False):
    path = as_published(path, sha)
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if text:
        source = path.read_text(encoding="utf8")
        digest = hashlib.sha256(source.encode()).hexdigest()
    if digest != sha:
        raise ValueError(path.name)
    if text:
        return source


def read(path,sha):
    return list(csv.DictReader(checked(path,sha,True).splitlines()))


def pressure(p):
    depth = np.full_like(p,np.nan)
    depth[4:] = np.median(np.lib.stride_tricks.sliding_window_view(p,5),axis=1)
    return depth


def motion(path, tag, pins, wear, stays, faults):
    checked(path, pins[path.name])
    d = loadmat(path,variable_names=["A","p","pitch","fs"],squeeze_me=True)
    if d["fs"] != 10:
        raise ValueError("rate")
    p = np.asarray(d["p"],float)
    t = np.arange(len(p))/10
    published = np.rad2deg(np.asarray(d["pitch"],float))
    revised = published.copy()
    parts = np.zeros(len(p),int)
    for mark,row in enumerate(stays,1):
        if row["tag"] != tag or not (row["drifts"] == "1" or float(row["off"]) >= 20):
            continue
        valid = (float(row["from_s"]) <= t) & (t < float(row["to_s"]))
        turn = np.array([[float(row[k+"_"+j]) for j in "xyz"] for k in ("forward","right","up")])
        a = np.asarray(d["A"][valid],float) @ turn.T
        unit = a[:,0]/np.linalg.norm(a,axis=1)
        revised[valid] = np.rad2deg(np.arcsin(np.clip(unit,-1,1)))
        parts[valid] = mark
    on,off = wear[tag]
    p[(t < on+30) | (t > off-30)] = np.nan
    for a,b in faults.get(tag,[]):
        p[(a-1 <= t) & (t <= b+1)] = np.nan
    if tag == "sw15_078c":
        p[163460] = np.nan
    return p, pressure(p), revised, parts, published


def detect(d, r, end, pose=None, parts=None):
    idx = np.arange(r+30,end+1)
    good = d[idx]-d[idx-30] >= 1.5
    for offset in (0,10,20):
        good &= d[idx-offset]-d[idx-offset-10] >= .2
    for i in idx[good]:
        if pose is None:
            return i
        if parts is not None and np.any(parts[i-19:i+1] != parts[i]):
            continue
        y = pose[i-19:i+1]
        if np.isfinite(y).all() and np.median(y) <= -5:
            return i
    return None


def reference(d,j,end):
    start = j-1200
    if start < 0 or end >= len(d) or not np.isfinite(d[start:end+1]).all():
        return None,"gap"
    low = d[start:j+1] <= 5
    ok = np.flatnonzero(np.lib.stride_tricks.sliding_window_view(low,50).all(axis=1))
    return (start+ok[-1]+49,"ok") if len(ok) else (None,"no-reference")


def order(i,t,tag,pad=1):
    if i is None:
        return "?"
    extra = 17 if tag == "sw15_078c" and t > 16346 else 0
    if i/10 < t-pad-extra:
        return "E"
    if (i-34)/10 > t+pad:
        return "L"
    return "?"


def assess(tag, rec, call):
    p,d,pose,parts,old = rec
    t = float(call["TsTo"])
    fifth = t + sum(float(call[f"ICI{k}"]) for k in range(1,5))
    j, last = math.floor(t*10), math.floor(10*fifth)
    end = last+300
    r, state = reference(d,j,end)
    v = (d[round(10*(t-1))] - d[round(10*(t-6))])/5
    speed = str(int(v >= .9)) if np.isfinite(v) else "?"
    erased = p.copy()
    erased[j-19:j+1] = np.nan
    if reference(pressure(erased),j,end)[0] is not None:
        raise ValueError("pressure hole missed")
    if r is None:
        return ["?"]*6,["NA","NA",speed,state]
    i = detect(d,r,end,pose,parts)
    raw = detect(d,r,end,old)
    depth = detect(d,r,end)
    crossed = np.flatnonzero(d[r+1:end+1]>10)
    cross = r+1+crossed[0] if len(crossed) else None
    if i is None:
        state = "no-detection"
    elif detect(pressure(p[:i+1]),r,i,pose[:i+1],parts[:i+1]) != i:
        raise ValueError("used future pressure or pose")
    def lead(x):
        return "NA" if x is None else f"{t-x/10:.2f}"
    scores = [order(i,t,tag),order(i,fifth,tag),order(i,t,tag,5),order(i,fifth,tag,5),
              order(raw,t,tag),order(depth,t,tag)]
    return scores,[lead(i),lead(cross),speed,state]


def counts(a):
    return "/".join(str(a.count(k)) for k in ("E","L","?"))


def main(dialogues, data, root):
    e = root/"experiments"
    b = e/"behaviour-labels"
    pins = {s.split()[-1]:s.split()[0] for s in checked(b/"inputs.sha256",PINS,True).splitlines()}
    wear = {r["tag"]:(float(r["on_whale_s"]),float(r["off_whale_s"]))
            for r in read(b/"deployments.csv",WEAR)}
    stays = read(e/"nose-axis/stays.csv",STAYS)
    module = ast.parse(checked(root/"tools/s06.py",READER,True))
    faults, = [ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign)
               and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="FAULTS"]
    checked(dialogues,DIALOGUES)
    with dialogues.open(encoding="utf-8-sig",newline="") as f:
        calls = dict(enumerate(csv.DictReader(f),2))
    groups = defaultdict(list)
    for row in read(e/"dive-events.csv",EVENTS):
        code = row["tag"]
        n = int(row["dialogue_row"])
        c = calls[n]
        if c["REC"][:6] != code or c["Whale"] != "1" or int(c["nClicks"]) < 5:
            raise ValueError(n)
        groups["sw"+row["date"][2:4]+"_"+code[2:]].append((row["date"],n,c))
    print("date row first fifth first5s fifth5s published pressure lead_s crossing_lead_s speed>=0.9 status")
    out = []
    for tag,events in groups.items():
        rec = motion(data/(tag+"prh10.mat"),tag,pins,wear,stays,faults)
        for date,n,c in events:
            scores,meta = assess(tag,rec,c)
            print(date,n,*scores,*meta)
            out.append((date,n,scores,meta))
    print("E/L/? in column order")
    dates = sorted({x[0] for x in out})
    for key in dates+["all","omit disputed"]:
        if key == "all":
            sub = out
        elif key == "omit disputed":
            sub = [x for x in out if x[1] not in (2100,2152)]
        else:
            sub = [x for x in out if x[0]==key]
        columns = list(zip(*(x[2] for x in sub)))
        changes = [sum(a != b for a,b in zip(columns[i],columns[j]))
                   for i,j in ((0,2),(1,3),(0,4),(0,5))]
        print(key,len(sub),*(counts(c) for c in columns),"changes",*changes)
    rates = []
    for key in dates:
        s = [x[2][0] for x in out if x[0] != key]
        rates.append(s.count("E")/len(s))
    print("omit date range",f"{min(rates):.5f}",f"{max(rates):.5f}")
    for speed in ("0","1","?"):
        print("speed flag",speed,counts([x[2][0] for x in out if x[3][2] == speed]))
    print("tags",len(groups),"status",dict(Counter(x[3][-1] for x in out)))
    print("control hole unclear",len(out),"prefix verified",sum(x[3][-1]=="ok" for x in out))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
