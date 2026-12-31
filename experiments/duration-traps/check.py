"""Evaluate S07 duration candidates and calibrate on the joined March 2 recordings."""
from decimal import Decimal as D
from pathlib import Path
import csv
import hashlib
import math
import sys
from collections import defaultdict

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt
import soundfile as sf

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
CAND = {1495: ("25520bbbbcbf96e922bb94a8370e7fd1d6fc2facc797ccd9c3be5d92893438aa",2486),
        246: ("43d5bdbbecbc78fff8cfa397b63d16c151d25f921401acb2ae3dbda791ffd907",2200)}


def verify(p,digest):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError("different release "+p.name)
    return p


def table(p):
    with p.open(encoding="utf8") as f:
        return dict(enumerate(csv.DictReader(f),2))


def gaps(r):
    return [D(r["ICI"+str(j)]) for j in range(1,int(r["nClicks"]))]


def cue(g, duration=None):
    t = D("0")
    end = sum(g)
    if duration is None:
        duration = end
    pos = [24000]
    for q in g:
        t += q
        pos.append(round((D("0.5")+t*duration/end)*48000))
    return np.array(pos,dtype=int)


def rank_trace(path):
    a,fs = sf.read(path,always_2d=True)
    factor = math.gcd(fs,48000)
    u = resample_poly(a,48000//factor,fs//factor,axis=0)
    filt = butter(3,[3000,18000],btype="bandpass",fs=48000,output="sos")
    b = sosfiltfilt(filt,u,axis=0)
    c = np.vstack((np.zeros((1,a.shape[1])),np.cumsum(b*b,axis=0)))
    power = c[192:]-c[:-192]
    ranks = np.zeros_like(power,dtype=int)
    for sign in (-1,1):
        for ms in range(6,26):
            near = np.roll(power, sign*ms*48, axis=0)
            ranks += 2*(power>near)+(power==near)
    result = np.pad(ranks.astype(float)/80,((96,95),(0,0)),constant_values=np.nan)
    result[:1296] = np.nan
    result[-1296:] = np.nan
    return result


def score(a):
    assert np.isfinite(a).all()
    return np.rint(a[1:-1]*80).astype(int).sum(axis=0)/(80*(len(a)-2))


def candidate(path,n,rows):
    sha,i = CAND[n]
    y = rank_trace(verify(path,sha))
    g = gaps(rows[i])
    assert len(g)==14
    pos = cue(g)
    x = y[pos]
    primary = score(x)
    counts = (x>=0.95).sum(axis=0)
    rev = score(y[cue(g[::-1])])
    controls=[]
    for j,r in rows.items():
        if int(r["nClicks"])!=15 or j==i:
            continue
        alt = gaps(r)
        if min(alt)<D(".03") or not D(".7") <= sum(alt) <= D("2.0"):
            continue
        cp = cue(alt,sum(g))
        if max(abs(cp-pos)) > 48:
            controls.append(score(y[cp]))
    jitter = np.array([score(y[pos+m*48]) for m in range(-40,41) if m])
    rng=np.random.default_rng(5223)
    perm = np.array([score(y[cue(list(rng.permutation(g)))]) for _ in range(2048)])
    print(n,"row",i,"n",len(pos),"controls",len(controls))
    for ch in range(y.shape[1]):
        print(" channel",ch+1,"mean interior, n95, endpoints, reverse",
              f"{primary[ch]:.6f}", counts[ch], x[0,ch], x[-1,ch],f"{rev[ch]:.6f}")
        print("  at least as good: real, shifted, permuted",
              *(int(np.sum(np.array(a)[:,ch]>=primary[ch])) for a in (controls,jitter,perm)),
              "permutation max",f"{perm[:,ch].max():.6f}")
        print("  ranks in order",*(f"{p:.4f}" for p in x[:,ch]))
    print("rule", "abstain" if len(controls)<100 else
          bool(np.all((primary>=.85)&(counts>=12)&(primary>rev)&
                       (np.mean(controls>=primary,axis=0)<=.01))))


def calibration(s19,repairs,manifest,wav):
    data=table(verify(s19,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    rules=table(verify(repairs,"cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"))
    verify(manifest,"1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383")
    bad={int(r["line"]) for r in rules.values()}
    paths={}
    for line in manifest.read_text().splitlines():
        h,f=line.split()
        if f.startswith("S07/"):
            paths[int(Path(f).stem)]=verify(wav/Path(f).name,h)
    assert len(paths)==219
    first={}
    for i in range(2,220):
        first.setdefault(data[i]["REC"],i)
    order=sorted(range(2,220),key=lambda i:(first[data[i]["REC"]],int(data[i]["Whale"]),i))
    summary=defaultdict(list)
    for i,n in zip(order,sorted(set(paths)-{1390}),strict=True):
        info=sf.info(paths[n])
        assert info.samplerate==120000 and abs(info.frames-(D(data[i]["Duration"])+1)*120000)<=2
        g=gaps(data[i])
        if i in bad or len(g)<4 or min(g)<D(".03"):
            continue
        a=rank_trace(paths[n])
        for lag in [0,30]:
            x=a[cue(g)+lag*48]
            reverse=a[cue(g[::-1])+lag*48]
            passed=bool(np.all((score(x)>=.85)&(np.mean(x>=.95,axis=0)>=.8)&(score(x)>score(reverse))))
            summary[int(D(data[i]["Focal"])),lag].append(passed)
    for (f,lag),v in sorted(summary.items()):
        print("focal",f,"offset",lag,"pass",sum(v),"of",len(v))


if __name__=="__main__":
    folder,source,*args=map(Path,sys.argv[1:])
    rows=table(verify(source,S01))
    for n in CAND:
        candidate(folder/(str(n)+".wav"),n,rows)
    calibration(*args)
